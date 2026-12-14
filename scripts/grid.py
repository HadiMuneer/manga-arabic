"""Grid-overlaid previews for measuring box positions.

usage: python <skill>/scripts/grid.py v01 page010 page011   (from the project root)
Writes work/grid_<page>.jpg at 1333 px wide with a 100-px grid. Read box coordinates off
these previews; they are the coordinates batch.py expects.
"""
import glob
import os
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(os.environ.get("MANGA_PROJECT", os.getcwd()))
W = 1333
vol = sys.argv[1]
(ROOT / "work").mkdir(exist_ok=True)
for p in sys.argv[2:]:
    im = cv2.imdecode(np.fromfile(glob.glob(str(ROOT / "source" / vol / f"{p}.*"))[0], np.uint8), 1)
    h = round(im.shape[0] * W / im.shape[1])
    im = cv2.resize(im, (W, h), interpolation=cv2.INTER_AREA)
    for x in range(0, W, 100):
        cv2.line(im, (x, 0), (x, h), (0, 0, 255), 1)
        cv2.putText(im, str(x), (x + 2, 14), 0, .45, (0, 0, 255), 1)
    for y in range(0, h, 100):
        cv2.line(im, (0, y), (W, y), (255, 0, 0), 1)
        cv2.putText(im, str(y), (2, y - 2), 0, .45, (255, 0, 0), 1)
    cv2.imwrite(str(ROOT / "work" / f"grid_{p}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 80])
