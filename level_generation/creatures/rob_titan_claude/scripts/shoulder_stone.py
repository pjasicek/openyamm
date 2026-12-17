"""Match the exposed right arm patch to the bare stone shell on A/C, leaving geometry untouched.
Run after t2r_body_touch.py titan c and before t2r_b1_build.sh. The T mesh has the same overlap.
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
model = Model(Glb(work / "before_texpass/mm7_m414.glb"))
skin = model.world(model.sample("Standing", 0))[model.joints] @ model.inverse_binds
matrices = np.einsum("vk,vkij->vij", dump["weights"], skin[dump["joints"].astype(int)])
pos = np.einsum("vij,vj->vi", matrices, np.c_[dump["pos"], np.ones(len(matrices))])[:, :3]
raster = np.load(work / "raster2048.npz")
tri, bary = raster["tri_id"], raster["bary"]
pieces = dump_pieces(dump)


def texels(piece):
    rows, cols = np.nonzero((tri >= 0) & (pieces[tri] == piece))
    corners = pos[dump["tri"][tri[rows, cols]]]
    xyz = np.einsum("tij,ti->tj", corners, bary[rows, cols])
    x, y, z = xyz.T
    chosen = (abs(x + 0.172) < 0.055) & (abs(y - 1.388) < 0.05) & (z > 0.02)
    return rows[chosen], cols[chosen], xyz[chosen]


sy, sx, shell = texels(2)
ay, ax, arm = texels(0)
distance, near = cKDTree(shell).query(arm, k=6)
# The island that shows through is about 32 x 21 mm. Fade into the hidden margin inside the arm.
offset = np.linalg.norm((arm[:, :2] - [-0.172, 1.388]) / [0.029, 0.022], axis=1)
blend = np.clip((1.45 - offset) / 0.45, 0, 1) * np.clip((0.021 - distance[:, 0]) / 0.01, 0, 1)
assert (blend > 0.95).sum() > 100
for tier in "ac":
    path = project / f"textures/rob_{tier}_raw_graded.png"
    img = np.array(Image.open(path).convert("RGB"))
    weights = 1 / np.maximum(distance, 0.0001)
    stone = np.einsum("nki,nk->ni", img[sy, sx][near], weights / weights.sum(1, keepdims=True))
    img[ay, ax] = np.rint(img[ay, ax] * (1 - blend[:, None]) + stone * blend[:, None])
    Image.fromarray(img).save(path)
    print("Shoulder", tier, (blend > 0.95).sum(), "matched texels")
