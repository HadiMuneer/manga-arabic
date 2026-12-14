"""Import a volume (CBZ/ZIP/folder of images) into source/<vol> and build contact sheets.

usage: python import_volume.py v01 "path/to/Volume 1.cbz"   (run from the project root)
Writes source/<vol>/ (images, names kept) and work/sheets/<vol>_NN.jpg (50 thumbnails per sheet).
Archive entries are written by basename only, so paths inside the archive can't escape.
"""
import os
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(os.environ.get("MANGA_PROJECT", os.getcwd()))
IMG = {".jpg", ".jpeg", ".png", ".webp"}
COLS, ROWS, TW, TH = 10, 5, 170, 245

vol, src = sys.argv[1], Path(sys.argv[2])
out = ROOT / "source" / vol
out.mkdir(parents=True, exist_ok=True)
if src.is_dir():
    for p in src.iterdir():
        if p.suffix.lower() in IMG and not (out / p.name).exists():
            (out / p.name).write_bytes(p.read_bytes())
else:
    with zipfile.ZipFile(src) as z:
        for info in z.infolist():
            name = os.path.basename(info.filename)
            if info.is_dir() or Path(name).suffix.lower() not in IMG:
                continue
            if not (out / name).exists():
                (out / name).write_bytes(z.read(info))

pages = sorted(p for p in out.iterdir() if p.suffix.lower() in IMG)
sizes = {}
for p in pages:
    with Image.open(p) as im:
        sizes[im.size] = sizes.get(im.size, 0) + 1
print(vol, len(pages), "pages; sizes:", sorted(sizes.items(), key=lambda x: -x[1])[:3])
sheets = ROOT / "work" / "sheets"
sheets.mkdir(parents=True, exist_ok=True)
for s in range(0, len(pages), COLS * ROWS):
    sheet = Image.new("RGB", (COLS * TW, ROWS * TH), "white")
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(pages[s:s + COLS * ROWS]):
        with Image.open(p) as im:
            im = im.convert("RGB")
            im.thumbnail((TW - 4, TH - 18))
            x, y = (i % COLS) * TW, (i // COLS) * TH
            sheet.paste(im, (x + 2, y + 16))
            d.text((x + 3, y + 2), p.stem, fill="red")
    sheet.save(sheets / f"{vol}_{s // (COLS * ROWS):02d}.jpg", quality=80)
print("contact sheets in", sheets)
