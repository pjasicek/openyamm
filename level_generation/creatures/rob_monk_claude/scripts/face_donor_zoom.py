"""T2R face graft: the donor's whole LOD0 (all triangles, its own texture) zoomed on the eyes, front and 20 degrees,
plus the skin piece's boundary edges near the eyes drawn in red (holes).
Usage: face_donor_zoom.py <donor glb> <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import softrender as sr  # noqa: E402
from face_donor_np import load_lod0  # noqa: E402

V, T, UV, hw, img = load_lod0(sys.argv[1])
c = np.array([-0.005, 1.585, 0.08])
span = 0.09
tiles = []
for yaw in (0, 20):
    im, _ = sr.render(V, T, yaw, c, span, 500, uv=UV, image=img, bg=(255, 0, 255))
    tile = Image.fromarray(sr.to_u8(im))
    tiles.append(tile)
sheet = Image.new('RGB', (1000, 500))
for k, t in enumerate(tiles):
    sheet.paste(t, (k * 500, 0))
sheet.save(sys.argv[2])
print('wrote', sys.argv[2])
