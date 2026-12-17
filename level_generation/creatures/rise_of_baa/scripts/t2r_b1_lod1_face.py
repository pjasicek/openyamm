"""Restore Ghoul and Harpy head assignment on LOD1 before running b2_lod1.py.
The welded body's head area is under 10%, so the default whole-component rule assigned face triangles
to the body material. Use the same nearest LOD0 assignment without that rule. Preserve
index triples as groups, and apply the same face order and UVs to the single shadow primitive.
Run with python3 t2r_b1_lod1_face.py <family> <after_far_repair.glb> <output.glb>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

family, source, output = sys.argv[1:]
expected = {"ghoul": (970, 0), "harpy": (133, 2)}
assert family in expected
project = Path(__file__).resolve().parents[2] / f"rob_{family}_claude"
sys.path.insert(0, str(project / "scripts"))
from glb import Glb
from apply import project_uvs, TT, TQ, split_vertices

model = Glb(source)
meshes = model.doc['meshes']
base = meshes[0]
lod1 = meshes[base['extras']['openyamm_lods'][0]]
shadow = meshes[base['extras']['openyamm_shadow_lods'][1]]


def merged(mesh):
    prims = mesh['primitives']
    names = list(prims[0]['attributes'])
    assert all(set(p['attributes']) == set(names) for p in prims)
    attrs = {k: np.concatenate([model.accessor(p['attributes'][k]) for p in prims]) for k in names}
    tris = []
    offset = 0
    for p in prims:
        idx = model.accessor(p['indices']).reshape(-1, 3).astype(np.int64)
        tris.append(idx + offset)
        offset += len(model.accessor(p['attributes']['POSITION']))
    return attrs, np.concatenate(tris), len(tris[0])


def normals(triangles):
    n = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


a0, f0, count0 = merged(base)
a1, f1, count1 = merged(lod1)
sh, fs, _ = merged(shadow)
p0 = a0['POSITION'].astype(float)
p1 = a1['POSITION'].astype(float)
centres = p1[f1].mean(1)
cand = cKDTree(p0[f0].mean(1)).query(centres, k=24)[1]
dist, _ = TT.closest_on_triangles(centres, p0[f0[cand, 0]], p0[f0[cand, 1]], p0[f0[cand, 2]])
opposite = (normals(p0[f0])[cand] * normals(p1[f1])[:, None]).sum(-1) < 0
host = cand[np.arange(len(f1)), np.argmin(dist + 1000 * opposite, 1)]
new = host >= count0
orig = np.arange(len(f1)) >= count1
assert (np.sum(new & ~orig), np.sum(orig & ~new)) == expected[family]
assert len(shadow["primitives"]) == 1
assert np.max(abs(sh["POSITION"][fs] - p1[f1])) < 0.02


def rebuild(primitive, attributes, faces, corners):
    src, uv, indices = split_vertices(faces, corners)
    for name, acc in primitive["attributes"].items():
        model.set_accessor(acc, uv if name == "TEXCOORD_0" else attributes[name][src])
    model.set_accessor(primitive["indices"], indices.ravel())


order = []
projected = []
for k, prim in enumerate(lod1["primitives"]):
    ii = np.flatnonzero(new == k)
    ids = np.flatnonzero((np.arange(len(f0)) >= count0) == k)
    uv = a0["TEXCOORD_0"][f0[ids]]
    charts = TQ.islands(uv, p0[f0[ids]])
    values, worst = project_uvs(p0, f0[ids], uv, charts, p1, f1[ii])
    print("Primitive", k, len(ii), "faces, worst distance", round(worst * 1000, 3), "mm")
    rebuild(prim, a1, f1[ii], values)
    projected.append(values)
    order.append(ii)

rebuild(shadow["primitives"][0], sh, fs[np.concatenate(order)], np.concatenate(projected))
model.save(output)
