"""Find text bubbles on a page and write an annotated preview plus candidates JSON.

A bubble is a bright connected region whose enclosed holes look like lettering.
usage: detect.py v01 page033 [page084 ...]
"""
import os
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(os.environ.get("MANGA_PROJECT", os.getcwd()))
SKILL = Path(__file__).resolve().parent.parent


def find_page(vol, stem):
    for p in (ROOT / "source" / vol).iterdir():
        if p.stem == stem:
            return p
    raise FileNotFoundError(stem)


def read(path):
    return cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)


def bubbles(bgr):
    grey = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, w = grey.shape
    page_area = h * w
    white = (grey > 205).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(white, connectivity=4)
    found = []
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if area < 900 or area > page_area * 0.12:
            continue
        if x == 0 or y == 0 or x + bw >= w or y + bh >= h:
            continue
        comp = (labels[y:y + bh, x:x + bw] == i).astype(np.uint8)
        padded = cv2.copyMakeBorder(comp, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
        outer, _ = cv2.findContours(padded, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        filled = np.zeros_like(padded)
        cv2.drawContours(filled, outer, -1, 1, -1)
        filled = filled[1:-1, 1:-1]
        holes = filled & (1 - comp)
        hole_area = int(holes.sum())
        if hole_area < 40 or hole_area / filled.sum() > 0.45:
            continue
        hn, _, hs, _ = cv2.connectedComponentsWithStats(holes, connectivity=8)
        if hn < 4:
            continue
        # lettering: many small pieces, none of them large relative to the bubble
        biggest = max(max(hs[k][2], hs[k][3]) for k in range(1, hn))
        if biggest > max(90, 0.6 * min(bw, bh)):
            continue
        found.append({"x": int(x), "y": int(y), "w": int(bw), "h": int(bh),
                      "area": int(filled.sum()), "pieces": int(hn - 1)})
    # manga order: top to bottom, right to left, bucketed by row
    found.sort(key=lambda b: (b["y"] // 300, -b["x"]))
    for k, b in enumerate(found):
        b["id"] = k
    return found


def main():
    vol = sys.argv[1]
    out = ROOT / "work" / "detect"
    out.mkdir(parents=True, exist_ok=True)
    for stem in sys.argv[2:]:
        bgr = read(find_page(vol, stem))
        found = bubbles(bgr)
        (out / f"{vol}_{stem}.json").write_text(json.dumps(found, indent=1), encoding="utf-8")
        view = bgr.copy()
        for b in found:
            cv2.rectangle(view, (b["x"], b["y"]), (b["x"] + b["w"], b["y"] + b["h"]), (0, 0, 255), 3)
            cv2.putText(view, str(b["id"]), (b["x"] + 2, b["y"] + 34),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 0, 0), 3, cv2.LINE_AA)
        cv2.imwrite(str(out / f"{vol}_{stem}.jpg"), view, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(stem, bgr.shape[:2], len(found), "bubbles")


if __name__ == "__main__":
    main()
