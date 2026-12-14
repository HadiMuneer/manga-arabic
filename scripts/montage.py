"""Side-by-side review sheet of rendered pages: montage.py v01 page005 page006 page007"""
import os
import sys
from pathlib import Path
import cv2, numpy as np
R = Path(os.environ.get("MANGA_PROJECT", os.getcwd()))
SKILL = Path(__file__).resolve().parent.parent
ims = []
for st in sys.argv[2:]:
    im = cv2.imdecode(np.fromfile(str(R / "output" / sys.argv[1] / f"{st}.png"), np.uint8), 1)
    ims.append(cv2.resize(im, (660, int(im.shape[0] * 660 / im.shape[1])), interpolation=cv2.INTER_AREA))
h = max(i.shape[0] for i in ims)
ims = [cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, 6, cv2.BORDER_CONSTANT, value=(128, 128, 128)) for i in ims]
cv2.imwrite(str(R / "work" / "review.jpg"), np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88])
