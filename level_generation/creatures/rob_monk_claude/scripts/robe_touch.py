"""Repair cloth colour behind the crossed cuffs and on the inside of the Flagellant's cowl.
Run once after body grading and before t2r_b1_build.sh. The masks use the original layout
and the Standing pose of the staged source. All sleeve donors are on the same robe.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / "claude_shared/floor"))
sys.path.insert(0, str(project.parent / "rise_of_baa/scripts"))
from glb_pose import Model, Glb
from l6_head_split import dump_pieces

work = project / "work"
dump = np.load(work / "lod0_before.npz", allow_pickle=True)
model = Model(Glb(work / "before_texpass/mm6_mnk1.glb"))
skin = model.world(model.sample("Standing", 0))[model.joints] @ model.inverse_binds
matrices = np.einsum("vk,vkij->vij", dump["weights"], skin[dump["joints"].astype(int)])
pos = np.einsum("vij,vj->vi", matrices, np.c_[dump["pos"], np.ones(len(matrices))])[:, :3]
raster = np.load(work / "raster2048.npz")
tri, bary = raster["tri_id"], raster["bary"]
pieces = dump_pieces(dump)

ys, xs = np.nonzero((tri >= 0) & (pieces[tri] == 1))
corners = pos[dump["tri"][tri[ys, xs]]]
xyz = np.einsum("tij,ti->tj", corners, bary[ys, xs])
front = xyz[:, 2] > 0.18
ys, xs, xyz = ys[front], xs[front], xyz[front]
# Restrict donors to the exposed surface of the sleeves.
cell = np.rint(xyz[:, :2] * 1000).astype(int)
cell -= cell.min(0)
depth = np.full(cell.max(0) + 1, -np.inf)
np.maximum.at(depth, tuple(cell.T), xyz[:, 2])
visible = np.flatnonzero(depth[tuple(cell.T)] == xyz[:, 2])
tree = cKDTree(xyz[visible, :2])

# Centres, radii and lateral offsets in mm. At the overlap the hidden part of each cuff
# becomes visible, exposing pieces of the belt and cowl that were projected onto it.
patches = []
for cx, cy, rx, ry, shift in [(32, 1260, 18, 40, -55), (85, 1263, 12, 39, 38), (-177, 1230, 10, 26, 34)]:
    distance = np.linalg.norm((xyz[:, :2] * 1000 - [cx, cy]) / [rx, ry], axis=1)
    chosen = distance < 1.24
    points = xyz[chosen] + [shift / 1000, 0, 0]
    # The fronts are curved. Prefer the corresponding location on the adjacent strip.
    _, source = tree.query(points[:, :2])
    source = visible[source]
    blend = np.clip((1.24 - distance[chosen]) / 0.35, 0, 1)
    patches.append((chosen, source, blend[:, None]))

# The four inward-facing triangles are the interior, distinct from the gold piping.
inside = np.isin(tri, [5263, 5265, 5478, 5453])
assert np.all(pieces[tri[inside]] == 5)
for tier in "abc":
    path = project / f"textures/rob_{tier}_raw_graded.png"
    img = np.array(Image.open(path).convert("RGB"))
    original = img[ys, xs].astype(float)
    for chosen, source, weight in patches:
        img[ys[chosen], xs[chosen]] = np.rint(original[chosen] * (1 - weight) + original[source] * weight)
    if tier == "c":
        cloth = img[inside]
        gold = cloth[:, 1] > 45
        cloth[gold] = [58, 4, 9]
        img[inside] = cloth
    Image.fromarray(img).save(path)
    print(tier, "patched sleeve texels", [int(m.sum()) for m, _, _ in patches])
