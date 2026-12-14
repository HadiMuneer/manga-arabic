"""Clean and typeset one page from a JSON script.

Script coords are in the 1333x2000 preview space (scale 1.12 for v01).
Block: {"box":[x0,y0,x1,y1], "ar":"...", "style":"speech|narration|shout|sfx",
        "rotate":0|90, "size":int, "grow":int, "skip_clean":bool}
Page key "inpaint": list of {"rect":[...], "mode":"bright"|"all", "min_area":int}.
usage: typeset.py v01 page033 [--scale 1.12]
"""
import os
import json
import re
import sys
from pathlib import Path

import cv2
import freetype
import numpy as np
import torch
import uharfbuzz as hb

ROOT = Path(os.environ.get("MANGA_PROJECT", os.getcwd()))
SKILL = Path(__file__).resolve().parent.parent
FONTS = {"speech": "Almarai-Bold.ttf", "narration": "ScheherazadeNew-Bold.ttf",
         "shout": "Lalezar-Regular.ttf", "sfx": "Lalezar-Regular.ttf"}
MAX_SIZE = {"speech": 34, "narration": 42, "shout": 120, "sfx": 150}
MIN_SIZE = 20
LINE = {"speech": 1.32, "narration": 1.2, "shout": 1.3, "sfx": 1.1}
_hb, _ft = {}, {}
PREVIEW_W = 1333  # script coordinates are measured on a 1333-px-wide preview
LTR_RUN = re.compile(r"([0-9A-Za-z][0-9A-Za-z.,'-]*)")


def shape(text, style, size):
    name = FONTS[style]
    if name not in _hb:
        path = str(SKILL / "fonts" / name)
        _hb[name] = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        _ft[name] = freetype.Face(path)
    font, face = _hb[name], _ft[name]
    font.scale = (size * 64, size * 64)
    infos, positions = [], []
    # base direction is RTL: runs go right to left, digits and Latin keep their own LTR order
    for run in reversed([r for r in LTR_RUN.split(text) if r]):
        ltr = bool(LTR_RUN.fullmatch(run))
        buf = hb.Buffer()
        buf.add_str(run)
        buf.direction, buf.script, buf.language = ("ltr", "Latn", "en") if ltr else ("rtl", "Arab", "ar")
        hb.shape(font, buf, {"kern": True, "liga": True})
        infos += buf.glyph_infos
        positions += buf.glyph_positions
    face.set_pixel_sizes(0, size)
    return infos, positions, face


def line_width(text, style, size):
    _, pos, _ = shape(text, style, size)
    return sum(p.x_advance for p in pos) / 64


def draw_line(canvas, text, style, size, x, base):
    """Blit shaped glyphs into a float coverage canvas with x as the left edge."""
    infos, pos, face = shape(text, style, size)
    pen = float(x)
    for info, p in zip(infos, pos):
        face.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_NORMAL)
        g = face.glyph
        bm = g.bitmap
        if bm.width and bm.rows:
            arr = np.array(bm.buffer, np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width] / 255.0
            gx = int(round(pen + p.x_offset / 64 + g.bitmap_left))
            gy = int(round(base - p.y_offset / 64 - g.bitmap_top))
            y0, y1 = max(gy, 0), min(gy + bm.rows, canvas.shape[0])
            x0, x1 = max(gx, 0), min(gx + bm.width, canvas.shape[1])
            if y0 < y1 and x0 < x1:
                part = arr[y0 - gy:y1 - gy, x0 - gx:x1 - gx]
                canvas[y0:y1, x0:x1] = np.maximum(canvas[y0:y1, x0:x1], part)
        pen += p.x_advance / 64


def wrap(words, style, size, width):
    lines, cur = [], ""
    for w in words:
        t = f"{cur} {w}".strip()
        if cur and line_width(t, style, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


# particles that must not end a line
BIND = {"لا", "لم", "لن", "ما", "في", "من", "عن", "على", "إلى", "يا", "أن", "إن", "قد", "و", "ثم", "أو", "هل", "كل"}


def tokens(text):
    out, carry = [], ""
    for w in text.split():
        cur = f"{carry} {w}".strip()
        if w in BIND:
            carry = cur
        else:
            out.append(cur)
            carry = ""
    if carry:
        out.append(carry)
    return out


def fit(text, style, free, forced=None):
    """Largest size and wrap whose line rectangles all lie inside the free mask."""
    words = tokens(text)
    ys, xs = np.nonzero(free)
    if not len(xs):
        return None
    cx0, cy0 = int(np.median(xs)), int(np.median(ys))
    span = xs.max() - xs.min()
    sizes = [forced] if forced else range(MAX_SIZE[style], MIN_SIZE - 1, -2)
    for size in sizes:
        lh = int(size * LINE[style])
        best = None
        for frac in np.linspace(0.3, 1.0, 12):
            lines = text.split("|") if "|" in text else wrap(words, style, size, span * frac)
            lines = [l.strip() for l in lines]
            widths = [line_width(l, style, size) for l in lines]
            total = lh * len(lines)
            for dy in range(-48, 49, 8):
                for dx in range(-48, 49, 8):
                    cx, cy = cx0 + dx, cy0 + dy
                    ok = True
                    for i, w in enumerate(widths):
                        top = cy - total // 2 + i * lh
                        x0, x1 = int(cx - w / 2), int(cx + w / 2)
                        if top < 0 or x0 < 0 or x1 >= free.shape[1] or top + lh >= free.shape[0] \
                                or not free[top:top + lh, x0:x1].all():
                            ok = False
                            break
                    if ok:
                        cost = abs(dx) + abs(dy) + (max(widths) - min(widths)) * 0.15 + len(lines) * 4
                        if best is None or cost < best[0]:
                            best = (cost, lines, widths, cx, cy)
        if best:
            return size, lh, *best[1:]
    return None


def clean(bgr, box, pad=170, maxdim=64):
    x0, y0, x1, y1 = box
    h, w = bgr.shape[:2]
    X0, Y0, X1, Y1 = max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, w), min(y1 + pad, h)
    roi = bgr[Y0:Y1, X0:X1]
    grey = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    bg = int(np.percentile(grey, 85))
    dark = (grey < bg - 45).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark, connectivity=8)
    keep = np.zeros_like(dark)
    # seed with letters inside the box, then grow to letters within GAP px of the cluster
    GAP = 26
    cand = [i for i in range(1, n)
            if st[i][0] > 0 and st[i][1] > 0 and st[i][0] + st[i][2] < dark.shape[1]
            and st[i][1] + st[i][3] < dark.shape[0] and max(st[i][2], st[i][3]) <= maxdim]
    bx0, by0, bx1, by1 = x0 - X0, y0 - Y0, x1 - X0, y1 - Y0
    # a letter is surrounded by the bubble's own paper; textured art beside the bubble is not
    bn, blab = cv2.connectedComponents(1 - dark, connectivity=4)
    inside = blab[max(by0, 0):by1 + 1, max(bx0, 0):bx1 + 1]
    inside = inside[inside > 0]
    paper = blab == np.bincount(inside).argmax() if len(inside) else None
    if paper is not None:
        ring_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

        def on_paper(i):
            cx, cy, cw, ch, _ = st[i]
            ya, yb, xa, xb = max(cy - 3, 0), cy + ch + 3, max(cx - 3, 0), cx + cw + 3
            comp = (lab[ya:yb, xa:xb] == i).astype(np.uint8)
            ring = cv2.dilate(comp, ring_k) & (1 - dark[ya:yb, xa:xb])
            return ring.sum() == 0 or paper[ya:yb, xa:xb][ring > 0].mean() > 0.55

        cand = [i for i in cand if on_paper(i)]
    chosen = set()
    changed = True
    while changed:
        changed = False
        for i in cand:
            if i in chosen:
                continue
            cx, cy, cw, ch, _ = st[i]
            margin = GAP if chosen else 16
            if cx <= bx1 + margin and cx + cw >= bx0 - margin and cy <= by1 + margin and cy + ch >= by0 - margin:
                chosen.add(i)
                bx0, by0 = min(bx0, cx), min(by0, cy)
                bx1, by1 = max(bx1, cx + cw), max(by1, cy + ch)
                changed = True
    for i in chosen:
        keep[lab == i] = 1
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    if keep.any():
        bgr[Y0:Y1, X0:X1] = cv2.inpaint(roi, keep, 5, cv2.INPAINT_TELEA)
    return bg


def free_mask(bgr, box, bg, grow, erode=11):
    h, w = bgr.shape[:2]
    x0, y0, x1, y1 = box
    grey = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    bright = (grey > bg - 28).astype(np.uint8)
    n, lab = cv2.connectedComponents(bright, connectivity=4)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    window = lab[max(cy - 12, 0):cy + 12, max(cx - 12, 0):cx + 12]
    ids = window[window > 0]
    if not len(ids):
        return None
    region = (lab == np.bincount(ids).argmax()).astype(np.uint8)
    limit = np.zeros_like(region)
    limit[max(y0 - grow, 0):min(y1 + grow, h), max(x0 - grow, 0):min(x1 + grow, w)] = 1
    region &= limit
    return cv2.erode(region, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (erode * 2 + 1,) * 2))


def lama(bgr, mask):
    """Rebuild masked art with big-LaMa on a crop around the mask."""
    ys, xs = np.nonzero(mask)
    m = 96
    x0, x1 = max(xs.min() - m, 0), min(xs.max() + m, bgr.shape[1])
    y0, y1 = max(ys.min() - m, 0), min(ys.max() + m, bgr.shape[0])
    crop, cm = bgr[y0:y1, x0:x1], mask[y0:y1, x0:x1]
    h, w = crop.shape[:2]
    H, W = (h + 7) // 8 * 8, (w + 7) // 8 * 8
    img = cv2.copyMakeBorder(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), 0, H - h, 0, W - w, cv2.BORDER_REFLECT)
    msk = cv2.copyMakeBorder(cm, 0, H - h, 0, W - w, cv2.BORDER_CONSTANT, value=0)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = torch.jit.load(str(os.environ.get("LAMA_MODEL", Path.home() / ".cache" / "manga-arabic" / "big-lama.pt")), map_location=dev).eval()
    with torch.inference_mode():
        ti = torch.from_numpy(img).permute(2, 0, 1)[None].float().to(dev) / 255
        tm = torch.from_numpy((msk > 0).astype(np.float32))[None, None].to(dev)
        out = model(ti, tm)[0].permute(1, 2, 0).cpu().numpy()
    out = cv2.cvtColor(np.clip(out * 255, 0, 255).astype(np.uint8)[:h, :w], cv2.COLOR_RGB2BGR)
    crop[cm > 0] = out[cm > 0]


def inpaint_mask(bgr, spec, scale):
    mask = np.zeros(bgr.shape[:2], np.uint8)
    grey = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    for s in spec:
        x0, y0, x1, y1 = [int(v * scale) for v in s["rect"]]
        if s.get("mode", "all") == "all":
            mask[y0:y1, x0:x1] = 255
            continue
        if s["mode"] == "red":
            c = bgr[y0:y1, x0:x1].astype(np.int16)
            mask[y0:y1, x0:x1][(c[..., 2] - c[..., 1] > 70) & (c[..., 2] - c[..., 0] > 70)] = 255
            continue
        roi = (grey[y0:y1, x0:x1] > 225).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(roi, connectivity=4)
        for i in range(1, n):
            if st[i][4] >= s.get("min_area", 1500):
                mask[y0:y1, x0:x1][lab == i] = 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))
    return cv2.dilate(mask, k)


def protect(mask, spec, scale):
    for s in spec.get("keep", []):
        x0, y0, x1, y1 = [int(v * scale) for v in s]
        mask[y0:y1, x0:x1] = 0


def composite(bgr, cover, color=(0, 0, 0)):
    a = cover[..., None]
    bgr[:] = (bgr * (1 - a) + np.array(color, np.float32) * a).astype(np.uint8)


def place(bgr, b, scale, report):
    style = b.get("style", "speech")
    box = [int(v * scale) for v in b["box"]]
    color = tuple(b.get("color", (0, 0, 0)))
    if b.get("fill"):
        x0, y0, x1, y1 = box
        ring = np.concatenate([bgr[y0 - 8:y0 - 2, x0:x1].reshape(-1, 3), bgr[y1 + 2:y1 + 8, x0:x1].reshape(-1, 3)])
        bgr[y0:y1, x0:x1] = b.get("fillcolor") or np.median(ring, axis=0)
    if b.get("ellipse"):
        cx, cy, rx, ry, ang = b["ellipse"]
        cv2.ellipse(bgr, (int(cx * scale), int(cy * scale)), (int(rx * scale), int(ry * scale)),
                    ang, 0, 360, tuple(b.get("fillcolor", (255, 255, 255))), -1, cv2.LINE_AA)
        bg = 240
    elif "_bg" in b:
        bg = b["_bg"]
    else:
        bg = 240
    h, w = bgr.shape[:2]
    cover = np.zeros((h, w), np.float32)
    rot = b.get("rotate", 0)
    if (rot or b.get("size") and style in ("sfx", "shout")) and "|" not in b["ar"]:
        size = b.get("size") or 40
        lw = int(line_width(b["ar"], style, size))
        tw = th = lw + int(size * 2)  # square canvas so tilted text is never clipped
        tmp = np.zeros((th, tw), np.float32)
        draw_line(tmp, b["ar"], style, size, (tw - lw) // 2, th // 2 + int(size * 0.3))
        if b.get("tilt"):
            M = cv2.getRotationMatrix2D((tw / 2, th / 2), b["tilt"], 1)
            tmp = cv2.warpAffine(tmp, M, (tw, th))
        if rot:
            tmp = cv2.rotate(tmp, cv2.ROTATE_90_COUNTERCLOCKWISE)
        th, tw = tmp.shape
        cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
        oy, ox = cy - th // 2, cx - tw // 2
        y0, x0 = max(oy, 0), max(ox, 0)
        part = tmp[y0 - oy:y0 - oy + h - y0, x0 - ox:x0 - ox + w - x0]
        cover[y0:y0 + part.shape[0], x0:x0 + part.shape[1]] = part
        if b.get("stroke"):
            halo = cv2.dilate(cover, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (b["stroke"] * 2 + 1,) * 2))
            composite(bgr, cv2.GaussianBlur(halo, (3, 3), 0), tuple(b.get("strokecolor", (255, 255, 255))))
        composite(bgr, cover, color)
        return
    if b.get("fill"):
        x0, y0, x1, y1 = box
        free = np.zeros(bgr.shape[:2], np.uint8)
        free[y0:y1, x0:x1] = 1  # a filled caption owns its whole box
    else:
        free = free_mask(bgr, box, bg, b.get("grow", 45), b.get("erode", 11))
    result = fit(b["ar"], style, free, b.get("size")) if free is not None else None
    if not result:
        report.append("NO FIT: " + b["ar"])
        return
    size, lh, lines, widths, cx, cy = result
    if size < 24:
        report.append(f"small({size}): {b['ar']}")
    top = cy - lh * len(lines) // 2
    for i, (l, lw) in enumerate(zip(lines, widths)):
        draw_line(cover, l, style, size, cx - lw / 2, top + i * lh + int(size * 1.02))
    composite(bgr, cover, color)


def residue(bgr, blocks, scale):
    """Count cleaned bubbles that still enclose letter-sized dark marks."""
    grey = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    found = 0
    for b in blocks:
        if "_bg" not in b:
            continue
        x0, y0, x1, y1 = [int(v * scale) for v in b["box"]]
        free = free_mask(bgr, [x0, y0, x1, y1], b["_bg"], 200, 0)
        if free is None:
            continue
        pts = cv2.findContours(free, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
        if not pts:
            continue
        filled = np.zeros_like(free)
        cv2.drawContours(filled, pts, -1, 1, -1)
        holes = filled & (1 - free) & (grey < b["_bg"] - 60).astype(np.uint8)
        n, _, st, _ = cv2.connectedComponentsWithStats(holes, connectivity=8)
        if sum(1 for i in range(1, n) if 6 <= max(st[i][2], st[i][3]) <= 60 and st[i][4] >= 20) >= 2:
            found += 1
    return found


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    vol, stem = sys.argv[1], sys.argv[2]
    script = json.loads((ROOT / "script" / vol / f"{stem}.json").read_text(encoding="utf-8"))
    src = next(p for p in (ROOT / "source" / vol).iterdir() if p.stem == stem)
    bgr = cv2.imdecode(np.fromfile(str(src), np.uint8), cv2.IMREAD_COLOR)
    scale = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else bgr.shape[1] / PREVIEW_W
    grey_page = np.ptp(bgr.astype(np.int16), axis=2).max() < 12
    if script.get("inpaint"):
        mask = inpaint_mask(bgr, script["inpaint"], scale)
        protect(mask, script, scale)
        lama(bgr, mask)
    for r in script.get("whiten", []):
        x0, y0, x1, y1 = [int(v * scale) for v in r]
        bgr[y0:y1, x0:x1] = 255
    if grey_page:
        bgr[:] = cv2.cvtColor(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    report = []
    # clean everything first: in joined bubbles a later clean would erase earlier lettering
    for b in script["blocks"]:
        if not (b.get("skip_clean") or b.get("fill") or b.get("ellipse")):
            style = b.get("style", "speech")
            b["_bg"] = clean(bgr, [int(v * scale) for v in b["box"]], b.get("pad", 170),
                             b.get("maxdim", {"speech": 90, "narration": 220}.get(style, 260)))
    leftovers = residue(bgr, script["blocks"], scale)
    if leftovers:
        report.append(f"LEFTOVER marks in {leftovers} bubble(s)")
    for b in script["blocks"]:
        place(bgr, b, scale, report)
    out = ROOT / "output" / vol
    out.mkdir(parents=True, exist_ok=True)
    cv2.imencode(".png", bgr)[1].tofile(str(out / f"{stem}.png"))
    print(stem, "done", report or "all fit")


if __name__ == "__main__":
    main()
