"""Expand a compact batch file into page scripts, render them, build a review sheet.

Batch: {"page010": [["s",x0,y0,x1,y1,"text",{opts}], ...],
        "page011": {"inpaint":[...],"keep":[...],"whiten":[...],"blocks":[...]}}
Kinds: s speech, n narration, x shout / sound effect (Lalezar), f sfx.
Coordinates are on the 1333-px-wide grid preview (grid.py); scale to the source is automatic.
usage: python <skill>/scripts/batch.py v01 script/batches/v01_010.json   (from the project root)
Output: output/<vol>/<page>.png, one status line per page, work/review.jpg.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("MANGA_PROJECT", os.getcwd()))
HERE = Path(__file__).resolve().parent
KIND = {"s": "speech", "n": "narration", "x": "shout", "f": "sfx"}


def block(b):
    if isinstance(b, dict):
        return b
    out = {"box": b[1:5], "ar": b[5], "style": KIND[b[0]]}
    if len(b) > 6:
        out.update(b[6])
    return out


vol, path = sys.argv[1], Path(sys.argv[2])
data = json.loads(path.read_text(encoding="utf-8"))
sys.stdout.reconfigure(encoding="utf-8")
(ROOT / "script" / vol).mkdir(parents=True, exist_ok=True)
for page, spec in data.items():
    page_spec = {"blocks": spec} if isinstance(spec, list) else spec
    page_spec["blocks"] = [block(b) for b in page_spec["blocks"]]
    (ROOT / "script" / vol / f"{page}.json").write_text(
        json.dumps(page_spec, ensure_ascii=False, indent=0), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(HERE / "typeset.py"), vol, page],
                       capture_output=True, encoding="utf-8", errors="replace", cwd=ROOT)
    print((r.stdout + r.stderr).strip().splitlines()[-1])
subprocess.run([sys.executable, "-I", str(HERE / "montage.py"), vol, *data], cwd=ROOT)
