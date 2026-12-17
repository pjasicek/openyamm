#!/usr/bin/env python3
"""Lane L1 helper: crops of alpha-hole maps side by side (holes outlined green over magenta).

    python3 l1_hole_crops.py <out.png> <x0> <y0> <x1> <y1> <png> [<png> ...]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

out, box, files = sys.argv[1], tuple(int(v) for v in sys.argv[2:6]), sys.argv[6:]
here = Path(__file__).resolve().parent
tiles = []
for i, f in enumerate(files):
    tmp = Path(out).with_name(f"_holes_{i}.png")
    subprocess.run([sys.executable, str(here / "alpha_holes.py"), f, "--show", str(tmp)], check=True,
                   capture_output=True)
    tiles.append(Image.open(tmp).crop(box))
    tmp.unlink()
w = sum(t.width for t in tiles)
sheet = Image.new("RGB", (w, tiles[0].height))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width
sheet = sheet.resize((sheet.width * 2, sheet.height * 2))
sheet.save(out)
print(out, sheet.size)
