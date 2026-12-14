"""Check dependencies and fetch the inpainting model.

usage: python setup.py            (from anywhere)
Fonts ship with the skill. The big-LaMa model (~196 MB, Apache-2.0) goes to
~/.cache/manga-arabic/big-lama.pt, or to $LAMA_MODEL if set.
"""
import importlib
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

PIP = {"cv2": "opencv-python", "numpy": "numpy", "uharfbuzz": "uharfbuzz", "freetype": "freetype-py", "PIL": "pillow"}
MODEL_URL = "https://github.com/enesmsahin/simple-lama-inpainting/releases/download/v0.1.0/big-lama.pt"

missing = []
for mod, pkg in PIP.items():
    try:
        importlib.import_module(mod)
    except ImportError:
        missing.append(pkg)
if missing:
    print("installing:", " ".join(missing))
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", *missing], check=True)

try:
    import torch
    print("torch", torch.__version__, "cuda" if torch.cuda.is_available() else "cpu only (LaMa will be slow)")
except ImportError:
    print("torch missing: install it (https://pytorch.org) to use LaMa inpainting; speech-bubble cleaning works without it")

model = Path(os.environ.get("LAMA_MODEL", Path.home() / ".cache" / "manga-arabic" / "big-lama.pt"))
if model.exists():
    print("model ok:", model)
else:
    model.parent.mkdir(parents=True, exist_ok=True)
    print("downloading big-lama.pt ->", model)
    urllib.request.urlretrieve(MODEL_URL, model)
    print("model ok:", model, round(model.stat().st_size / 1e6), "MB")
