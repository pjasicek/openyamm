"""Audit the A chin mask against every source head triangle, and optionally correct LOD1 UVs.
Call with an input GLB and output GLB before b2_lod1.py. Call with only the final GLB to verify.
"""
from pathlib import Path
import sys

import numpy as np

from glb import Glb
from apply import project_uvs, split_vertices, TQ
from texlib import bilinear

project = Path(__file__).resolve().parents[1]
source = Glb(project / "work/source_mm6_djn.glb")
meta = np.load(project / "review/chin_t2r/split_report_meta.npz")
model = Glb(sys.argv[1])


def mesh(g, level):
    meshes = g.doc["meshes"]
    return meshes[0 if level == 0 else meshes[0]["extras"]["openyamm_lods"][0]]


def geometry(g, prim):
    return (g.accessor(prim["attributes"]["POSITION"]).astype(float),
            g.accessor(prim["indices"]).reshape(-1, 3))


def uv(prim):
    return model.accessor(prim["attributes"]["TEXCOORD_0"])[geometry(model, prim)[1]].copy()


def regions(level, points):
    """Match the remapped head triangles by position, using the accepted split as the authority."""
    def key(tri):
        return tuple(sorted(tuple(v) for v in tri))

    pos, tri = geometry(source, mesh(source, level)["primitives"][0])
    face_id = {key(t): i for i, t in enumerate(pos[tri])}
    ids = np.array([face_id[key(t)] for t in points])
    beard = meta[f"lod{level}_G"]
    cap = int(meta[f"lod{level}_cap_face_start"])
    kinds = np.where(np.isin(ids, beard), 1, np.where(ids >= cap, 2, 0))
    assert np.count_nonzero(kinds == 1) == len(beard)
    assert np.count_nonzero(kinds == 2) == len(tri) - cap
    return kinds


def errors(head, kinds):
    mat = model.doc["materials"][head["material"]]
    assert mat["name"] == "GenieHead_A" and mat["alphaMode"] == "MASK"
    tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    img = np.asarray(model.image(model.doc["textures"][tex]["source"]))
    n = 12
    grid = np.array([(a, b, n-a-b) for a in range(n+1) for b in range(n+1-a)]) / n
    samples = bilinear(img, (grid @ uv(head)).reshape(-1, 2))
    hidden = samples[:, 3].reshape(-1, len(grid)) < 128
    return (hidden != (kinds == 1)[:, None]).any(axis=1)


def remap(prim, corners):
    src, coords, idx = split_vertices(geometry(model, prim)[1], corners)
    for name, acc in prim["attributes"].items():
        model.set_accessor(acc, coords if name == "TEXCOORD_0" else model.accessor(acc)[src])
    model.set_accessor(prim["indices"], idx.ravel())


_, head0 = mesh(model, 0)["primitives"]
body, head1 = mesh(model, 1)["primitives"]
p0, f0 = geometry(model, head0)
p1, f1 = geometry(model, head1)
kind0 = regions(0, p0[f0])
kind1 = regions(1, p1[f1])
assert not errors(head0, kind0).any()
bad = errors(head1, kind1)
print("goatee triangles LOD0 / LOD1", sum(kind0 == 1), sum(kind1 == 1))
print("wrong mask LOD0 / LOD1", 0, sum(bad))
if len(sys.argv) == 2:
    assert not bad.any()
else:
    # The longest coarse triangles reach over the recessed chin or into its beard.
    # Restrict their hosts to the actual surface before the normal chart fit.
    revised = uv(head1)
    for kind in np.unique(kind1[bad]):
        src = kind0 == kind
        dst = bad & (kind1 == kind)
        coords = uv(head0)[src]
        charts = TQ.islands(coords, p0[f0[src]])
        revised[dst], _ = project_uvs(p0, f0[src], coords, charts, p1, f1[dst])
    remap(head1, revised)
    meshes = model.doc["meshes"]
    shadow = meshes[meshes[0]["extras"]["openyamm_shadow_lods"][1]]
    assert len(shadow["primitives"]) == 1
    remap(shadow["primitives"][0], np.concatenate([uv(body), revised]))
    model.save(sys.argv[2])
