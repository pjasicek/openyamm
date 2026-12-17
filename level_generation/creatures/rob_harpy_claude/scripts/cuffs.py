"""Restore tier C leather and skin where the yellow wing edges projected onto the arms.
Apply after grading and before the body mask is generated.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / "rise_of_baa/scripts"))
from l6_head_split import dump_pieces

work = project / "work"
dump = np.load(work / "lod0_before.npz", allow_pickle=True)
raster = np.load(work / "raster2048.npz")
tri, bary = raster["tri_id"], raster["bary"]
pieces = dump_pieces(dump)
b = np.array(Image.open(project / "textures/rob_b_raw_graded.png").convert("RGB"))
target = project / "textures/rob_c_raw_graded.png"
c = np.array(Image.open(target).convert("RGB"))
rows, cols = np.nonzero((tri >= 0) & np.isin(pieces[tri], [19, 23, 81]))
faces = dump["tri"][tri[rows, cols]]
weights = bary[rows, cols]
xyz = np.einsum("ni,nij->nj", weights, dump["pos"][faces])
x, y, z = xyz.T
arm_joints = [i for i, name in enumerate(dump["joint_names"])
              if any(key in name for key in ("Clavicle", "UpperArm", "Forearm", "Hand"))]
arm = (np.isin(dump["joints"], arm_joints) * dump["weights"]).sum(axis=1)
active = np.einsum("ni,ni->n", weights, arm[faces]) > 0.3
cuff = np.isin(pieces[tri[rows, cols]], [19, 81])
r, g, blue = c[rows, cols].astype(float).T
leak = (g > 1.24 * blue) & (g > 0.745 * r) & (g > 35)
mask = np.zeros(tri.shape, bool)
mask[rows, cols] = leak & (cuff | active)
edge = ndimage.gaussian_filter(ndimage.maximum_filter(mask, 5).astype(float), 1.2)
blend = np.maximum(edge[rows, cols], mask[rows, cols]) * (cuff | active)

# The cuff is a distinct shell. Keep B's engraved detail, using the median brown of C's clean leather.
detail = b[rows, cols].astype(float)
luma = detail @ [0.2126, 0.7152, 0.0722]
old = c[rows, cols].astype(float)
new = old.copy()
sample = cuff & ~leak & (r < 90)
tint = np.median(old[sample], axis=0)
gain = (luma / np.median(luma[sample])).clip(0.35, 2.7)
new[cuff] = gain[cuff, None] * tint
# Sample nearby skin on the same arm in three dimensions. Longitudinal shading comes from the same
# texels in B where they are also skin.
skin = active & ~cuff & (blend < 0.02) & (r > 140) & (g < r * 0.76) & (blue > 47)
fix = (blend > 0.02) & ~cuff
distance, idx = cKDTree(xyz[skin]).query(xyz[fix], k=18)
local = np.median(old[skin][idx], axis=1)
reference = detail[fix] * [1.01, 0.92, 0.81]
good = (reference[:, 0] > 137) & (reference[:, 1] < reference[:, 0] * 0.78)
local[good] = 0.5 * (local[good] + reference[good])
new[fix] = local
out = old + blend[:, None] * (new - old)
c[rows, cols] = np.rint(out).clip(0, 255).astype(np.uint8)
Image.fromarray(c).save(target)
print("Cuff leather", tint, "changed", (blend > 0.5).sum(), "pixels, including", (fix & leak).sum(), "skin")
