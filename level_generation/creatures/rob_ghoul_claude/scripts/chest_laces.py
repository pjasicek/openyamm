"""On the Plague Ghoul only, colour the five raised chest laces as the surrounding bare skin.
Run after t2r_b1_paint.sh ghoul a. The other tiers keep their laced shirts.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / "rise_of_baa/scripts"))
from l6_head_split import dump_pieces

work = project / "work"
pieces = dump_pieces(np.load(work / "lod0_before.npz", allow_pickle=True))
raster = np.load(work / "raster2048.npz")
tri, bary = raster["tri_id"], raster["bary"]
xyz = np.load(work / "uv_rob1.npz")["xyz"]
path = project / "textures/rob_a_raw_graded.png"
img = np.array(Image.open(path).convert("RGB"))

# Sample each row beside the laces. Keep tonal detail but lift the shadow painted on the laces
# and on the torso directly beneath them. The real raised geometry still shades normally.
candidate = np.nonzero((tri >= 0) & (pieces[tri] == 0))
x, y, z = np.einsum("tij,ti->tj", xyz[tri[candidate]], bary[candidate]).T
for part in range(20, 25):
    corners = xyz[pieces == part].reshape(-1, 3)
    level = corners[:, 1].mean()
    assert 1.09 < level < 1.35
    band = (abs(y - level) < 0.020) & (z > 0.09)
    donor = band & (abs(x) > 0.055) & (abs(x) < 0.085)
    skin = np.median(img[candidate][donor], axis=0)
    lace = (tri >= 0) & (pieces[tri] == part)
    detail = img[lace].mean(axis=1)
    img[lace] = np.rint(skin + 0.16 * (detail - np.median(detail))[:, None])
    rows, cols = (index[band & (abs(x) <= 0.065)] for index in candidate)
    pixels = img[rows, cols]
    amount = np.clip((skin.mean() - pixels.mean(axis=1) - 12) / 75, 0, 0.86)[:, None]
    img[rows, cols] = np.rint(pixels * (1 - amount) + skin * amount)
    print("Chest", part, "sample", skin, "texels", lace.sum())
Image.fromarray(img).save(path)
