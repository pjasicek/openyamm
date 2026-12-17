"""Extract a GLB's images (or the listed indices) as PNGs into a folder: <dir>/<index>_<name>.png.
Usage: glb_images.py <glb> <dir> [index ...]"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
os.makedirs(sys.argv[2], exist_ok=True)
want = {int(i) for i in sys.argv[3:]}
for i, im in enumerate(G.doc.get('images', [])):
    if want and i not in want:
        continue
    out = f'{sys.argv[2]}/{i}_{im.get("name", "img")}.png'
    G.image(i).save(out)
    print('IMAGE', i, out, G.image(i).size, G.image(i).mode)
