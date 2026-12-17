"""Trim the outermost 18 mm of the Djinn's red halter projection beyond the right shoulder.
Run on the GLB with the prepared head alpha in its region mask, before LOD repair.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

from glb import Glb, png

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rise_of_baa/scripts"))
from l6_headlib import Head

head = Head("djinn")
g = Glb(sys.argv[1])
r = np.load(head.P / 'work/raster2048.npz')
tri, bary = r["tri_id"], r["bary"]
p = head.body['xyz']
mats = {m['name']: m for m in g.doc['materials']}
body = mats["Genie_A"]
source = g.doc["textures"][body["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]
rgb = np.asarray(g.image(source).convert('RGB')).astype(float)
sel = (tri >= 0) & (~head.head_mask[tri]) & (p[tri, 0, 0] < -0.07) & (p[tri, 0, 1] > 1.65)
rows, cols = np.nonzero(sel)
pts = np.einsum("ni,nij->nj", bary[sel], p[tri[sel]])
x, y, z = pts.T
red, green, blue = rgb[sel].T
skin = (x < -0.11) & (blue > red * 1.17) & (blue > 70)
tree = cKDTree(pts[skin])
adjacent = rgb[rows[skin], cols[skin]]

for name, layout, data in [("Genie_A", head.body, (tri, bary)), ("GenieHead_A", head.layout, head.raster(1024))]:
    mat = mats[name]
    idx = g.doc["textures"][mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]
    img = np.array(g.image(idx).convert("RGB"))
    ti, ba = data
    valid = ti >= 0
    picks = valid & (layout['xyz'][ti, 0, 0] < -0.07) & (layout['xyz'][ti, 0, 1] > 1.65)
    a, b = np.nonzero(picks)
    xyz = np.einsum("ni,nij->nj", ba[picks], layout['xyz'][ti[picks]])
    cx, cy, cz = xyz.T
    mask = (cx < -0.108) & (cy > 1.719) & (cy < 1.775) & (cz > -0.065) & (cz < 0.025)
    fix = mask & (img[a,b,0] > img[a,b,2] * 0.8)
    d, near = tree.query(xyz[fix], k=14)
    img[a[fix], b[fix]] = np.rint(np.median(adjacent[near], axis=1))
    print(name, "trimmed", fix.sum(), "texels")
    outside = ~valid
    iy, ix = ndimage.distance_transform_edt(outside, return_indices=True, return_distances=False)
    touched = np.zeros_like(valid)
    touched[a[fix], b[fix]] = True
    gutter = outside & touched[iy, ix]
    img[gutter] = img[iy[gutter], ix[gutter]]
    g.set_image(idx, png(Image.fromarray(img)))
    if name == "Genie_A":
        mi = g.doc["textures"][mat["extras"]["openyamm_region_mask"]["index"]]["source"]
        m = np.array(g.image(mi).convert("RGBA"))
        cut = Image.fromarray((touched | gutter).astype(np.uint8) * 255)
        cut = cut.resize((m.shape[1], m.shape[0]), Image.Resampling.BOX)
        m[np.asarray(cut) >= 48, 0] = 0
        g.set_image(mi, png(Image.fromarray(m)))

g.save(sys.argv[2])
