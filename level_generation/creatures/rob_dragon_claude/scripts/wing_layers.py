"""rob_dragon T2R (lane B3, orchestrator 2026-12-12): are the wing membranes one layer (one UV for both sides, drawn
double-sided) or two (front and back faces with their own UVs)? Per wing piece of the wings dump: the share of area
whose normal agrees with the piece's main normal direction (one layer: nearly all one way; two layers: about half each
way), open boundary edges (a closed shell has none), and a ray test: rays along the main normal through triangle
centres, counting how many other faces of the same piece lie within 2 cm along the ray. Writes work/wings_layer.npz
(upper per wings triangle: normal on the dorsal side of the piece's main axis, +y in bind pose), so the wings
material's mask can split the membrane into upper (Ashen black) and underside (Ashen white) channels.
Usage: wing_layers.py"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
d = np.load(HERE / 'work' / 'wings_before.npz', allow_pickle=True)
s = np.load(HERE / 'work' / 'wings_side.npz')
tri, pos, weld = d['tri'], d['pos'], d['weld']
xyz = pos[tri]
n = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
area = np.linalg.norm(n, axis=1) / 2
nu = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
out = {}
upper = np.zeros(len(tri), bool)
for p in np.unique(s['piece']):
    sel = np.nonzero(s['piece'] == p)[0]
    # main direction: principal axis of the normals (sign-free), via the area-weighted scatter matrix
    m = (nu[sel, :, None] * nu[sel, None, :] * area[sel, None, None]).sum(0)
    w, v = np.linalg.eigh(m)
    axis = v[:, -1]
    dots = nu[sel] @ axis
    pos_share = float(area[sel][dots > 0].sum() / area[sel].sum())
    wt = weld[tri[sel]]
    e = np.sort(np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]]), 1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    # ray test: from each centre along +axis and -axis, nearest other face hit within 2 cm
    c = xyz[sel].mean(1)
    hits = 0
    A, B, C = xyz[sel, 0], xyz[sel, 1], xyz[sel, 2]
    for i in range(len(sel)):
        for sgn in (1.0, -1.0):
            o, dirv = c[i], sgn * axis
            e1, e2 = B - A, C - A
            h = np.cross(dirv, e2)
            a = (e1 * h).sum(1)
            ok = np.abs(a) > 1e-12
            f = np.where(ok, 1.0 / np.where(ok, a, 1), 0)
            sv = o - A
            u = f * (sv * h).sum(1)
            q = np.cross(sv, e1)
            vv = f * (q @ dirv)
            t = f * (e2 * q).sum(1)
            hit = ok & (u >= 0) & (vv >= 0) & (u + vv <= 1) & (t > 1e-5) & (t < 0.02)
            hit[i] = False
            if hit.any():
                hits += 1
                break
    up_axis = axis if axis[1] >= 0 else -axis          # the dorsal side faces up (+y) in bind pose
    upper[sel] = (nu[sel] @ up_axis) > 0
    out[int(p)] = {'up_axis': up_axis.round(3).tolist(),
                   'upper_area_share': round(float(area[sel][upper[sel]].sum() / area[sel].sum()), 3),
                   'tris': int(len(sel)), 'area_share_facing_main_axis': round(pos_share, 3),
                   'open_boundary_edges': int((cnt == 1).sum()), 'edges': int(len(cnt)),
                   'tris_with_another_layer_within_2cm': int(hits)}
np.savez(HERE / 'work' / 'wings_layer.npz', upper=upper)
print(json.dumps(out, indent=1))
