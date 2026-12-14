"""Pack a volume's rendered pages into a CBZ in reading order.

usage: python <skill>/scripts/pack.py v01 "Title"   (from the project root)
Writes output/<Title> <vol> (Arabic).cbz. Covers (names starting with cover/0000) go first.
"""
import glob
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(os.environ.get("MANGA_PROJECT", os.getcwd()))
vol = sys.argv[1]
title = sys.argv[2] if len(sys.argv) > 2 else ROOT.name
out = ROOT / "output" / f"{title} {vol} (Arabic).cbz"
pages = sorted(glob.glob(str(ROOT / "output" / vol / "*.png")),
               key=lambda p: (not os.path.basename(p).startswith(("cover", "0000")), os.path.basename(p)))
src = len(list((ROOT / "source" / vol).iterdir()))
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    for i, p in enumerate(pages):
        z.write(p, f"{i:03d}_{os.path.basename(p)}")
print(out, len(pages), "of", src, "pages", round(out.stat().st_size / 1e6), "MB")
if len(pages) != src:
    print("WARNING: page count differs from source; render every page (empty list for wordless pages) before packing")
