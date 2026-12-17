"""Repaint two misclassified gold squares using adjacent upper arm skin on the same side."""

import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "claude_shared"))
from clone_fill import raster

p = Path(__file__).resolve().parents[1]
d = np.load(p / "work/f3/uv_v3.npz")
T = np.stack([d["start"], d["start"] + 1, d["start"] + 2], axis=1)
tri = d["total"] == 4
T = np.concatenate([T, T[tri] + [0, 1, 1]])
body = np.concatenate([d["f_head"], d["f_head"][tri]]) == 0
P = d["P"][d["loops"]]
uv = d["uv_UVMap"].copy()
uv[:, 1] = 1 - uv[:, 1]
H = d["H"]
names = list(d["bones"])
arm = H[names.index("Bip01 L UpperArm")]
elbow = H[names.index("Bip01 L Forearm")]
axis = elbow - arm


def coord(P):
    x = P.copy()
    x[:, 0] = np.abs(x[:, 0])
    x -= arm
    t = x @ axis / (axis @ axis)
    return t, np.linalg.norm(x - t[:, None] * axis, axis=1)


t, dist = coord(P)
selected = body & ((t > 0.05) & (t < 1.6) & (dist < 0.24))[T].any(1)

sys.path.insert(0, str(p.parent / "rob_outlaw_claude/scripts"))
from glb import Glb

src = p / "textures"
out = p / "work/f3/f5"
out.mkdir(exist_ok=True)
classes = np.array(Image.open(src / "hd_material_classes.png"))
mask = np.array(Image.open(src / "hd_region_mask.png"))
ids, xyz = raster(P, uv, T, 1024, 1024, selected)
v = ids >= 0
a, b = coord(xyz[v])
labels, count = nd.label(classes == 9)
groups = np.setdiff1d(np.unique(labels[v][(a > 0.96) & (a < 1.10) & (b < 0.14)]), [0])
print(groups, np.bincount(labels.ravel())[groups], mask.shape)
assert len(groups) == 2 and np.all(
    (np.bincount(labels.ravel())[groups] > 500) & (np.bincount(labels.ravel())[groups] < 1400)
)
patch = nd.binary_dilation(np.isin(labels, groups), iterations=3) & ((labels == 0) | np.isin(labels, groups))
classes[patch] = 1
mask[patch] = [0, 0, 255, 0]
Image.fromarray(classes).save(out / "hd_material_classes.png")
Image.fromarray(mask).save(out / "hd_region_mask.png")
g = Glb(sys.argv[1])
(idx,) = [i for i, img in enumerate(g.doc["images"]) if img.get("name") == "hd_basecolor"]
rgb = np.array(g.image(idx))
assert rgb.shape[:2] == (2048, 2048)
ids, xyz = raster(P, uv, T, 2048, 2048, selected)
v = ids >= 0
a, b = coord(xyz[v])
fill = patch.repeat(2, axis=0).repeat(2, axis=1)
donor = np.zeros_like(v)
donor[v] = (a > 0.57) & (a < 0.84) & (b < 0.15)
donor &= classes.repeat(2, axis=0).repeat(2, axis=1) == 1
assert donor.sum() > 1000
query = xyz[v & fill].copy()
delta = np.tile(axis, (len(query), 1))
delta[:, 0] *= np.sign(query[:, 0])
query -= 0.34 * delta
dist, near = cKDTree(xyz[donor]).query(query)
print(
    "target,donor", len(query), donor.sum(), np.median(rgb[donor][near], axis=0), np.quantile(dist, [0.5, 0.9, 1])
)
assert len(query) > 2000 and np.quantile(dist, 0.9) < 0.09
rgb[v & fill] = rgb[donor][near]
r, c = nd.distance_transform_edt(~(v & fill), return_distances=False, return_indices=True)
rgb[fill & ~v] = rgb[r[fill & ~v], c[fill & ~v]]
png = io.BytesIO()
Image.fromarray(rgb).save(png, format="PNG")
g.set_image(idx, png.getvalue())
g.save(str(out / "skin.glb"))
