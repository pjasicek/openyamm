"""Shirt shell (brief point 4) on work/body_c_v1.npz with work/shirt_faces.npz -> work/body_c_v2.npz.
The shirt faces get their own copies of their vertices, pushed out along the bind-pose vertex normals: OFF (5 mm) on
the body, flaring to FLARE (16 mm) at the sleeve ends and the hem (falloff over 7 cm from those edges; the collar edge
1 mm extra). The edges are torn: on the sleeve and hem edges every other edge vertex is pulled out along the surface
by 6-16 mm (seeded), the collar edge by 0-4 mm. A short inward lip joins every shell edge back to the body surface
(quads between the shell edge and the original edge, which the skin faces still use), so the torso under the shirt is
not kept (nothing can poke through) and the gap is closed. The shell keeps the body's UVs (its new shirt paint) and the
copied vertices keep the body's weights; the lip takes one dark texel patch of the paint (the V opening lined dark).
Parts: 6 shirt shell, 7 lip. Usage: python3 build_shell.py"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

C = Path(__file__).resolve().parents[1]
OFF, FLARE, FALL, NECK_EXTRA = 0.005, 0.016, 0.07, 0.001
b = dict(np.load(C / 'work' / 'body_c_v1.npz'))
S = np.load(C / 'work' / 'shirt_faces.npz')['shirt'].copy()
tri, uv, part, vpos, w = b['tri'].copy(), b['uv'].copy(), b['part'].copy(), b['vpos'].copy(), b['w'].copy()
# close single-face notches: a non-shirt face with two shirt edge neighbours joins
edges = {}
for f, t in enumerate(tri):
    for k in range(3):
        edges.setdefault(tuple(sorted((t[k], t[(k + 1) % 3]))), []).append(f)
for _ in range(2):
    for f in np.nonzero(~S & (part == 0))[0]:
        t = tri[f]
        n = sum(any(S[g] for g in edges[tuple(sorted((t[k], t[(k + 1) % 3])))] if g != f) for k in range(3))
        if n >= 2 and vpos[t].mean(0)[1] > 0.93:
            S[f] = True
# vertex normals (area weighted, welded mesh)
fn = np.cross(vpos[tri[:, 1]] - vpos[tri[:, 0]], vpos[tri[:, 2]] - vpos[tri[:, 0]])
vn = np.zeros_like(vpos)
for k in range(3):
    np.add.at(vn, tri[:, k], fn)
vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
# boundary edges of the shirt region (directed as in the shirt face, so the lip winds outward)
bedges = []
for f in np.nonzero(S)[0]:
    t = tri[f]
    for k in range(3):
        a, c = t[k], t[(k + 1) % 3]
        others = [g for g in edges[tuple(sorted((a, c)))] if g != f]
        if not any(S[g] for g in others):
            bedges.append((a, c, f, k))
bverts = sorted({e[0] for e in bedges} | {e[1] for e in bedges})
# loops
adj = {}
for a, c, _, _ in bedges:
    adj.setdefault(a, []).append(c)
    adj.setdefault(c, []).append(a)
loop_of, loops = {}, []
for s in bverts:
    if s in loop_of:
        continue
    st, comp = [s], []
    while st:
        x = st.pop()
        if x in loop_of:
            continue
        loop_of[x] = len(loops)
        comp.append(x)
        st.extend(adj[x])
    loops.append(comp)
centres = [vpos[lp].mean(0) for lp in loops]
neck = int(np.argmax([c[1] for c in centres]))
kind = {i: ('neck' if i == neck else 'edge') for i in range(len(loops))}
edge_pts = vpos[[v for i, lp in enumerate(loops) if kind[i] == 'edge' for v in lp]]
sv = np.unique(tri[S])
new_index = {int(v): len(vpos) + k for k, v in enumerate(sv)}
d_edge = np.linalg.norm(vpos[sv][:, None, :] - edge_pts[None], axis=2).min(1)
off = OFF + FLARE * np.clip(1 - d_edge / FALL, 0, 1) ** 1.5
rng = np.random.default_rng(7741)
newpos = vpos[sv] + vn[sv] * off[:, None]
# torn edges: pull every other edge vertex out along the surface (away from the shirt's interior)
shirt_c = vpos[np.unique(tri[S])]
for i, lp in enumerate(loops):
    order = lp
    for k, v in enumerate(order):
        j = int(np.nonzero(sv == v)[0][0])
        if kind[i] == 'neck':
            newpos[j] += vn[v] * NECK_EXTRA
            amt = rng.uniform(0.0, 0.004)
        else:
            amt = rng.uniform(0.006, 0.016) if k % 2 == 0 else rng.uniform(0.0, 0.004)
        # outward tangent: from the mean of the vertex's shirt-face neighbours to the vertex, on the tangent plane
        nbf = [f for f in np.nonzero((tri == v).any(1))[0] if S[f]]
        inner = vpos[tri[nbf]].reshape(-1, 3).mean(0)
        tdir = vpos[v] - inner
        tdir -= (tdir @ vn[v]) * vn[v]
        tdir /= max(np.linalg.norm(tdir), 1e-9)
        newpos[j] += tdir * amt
# dark texel patch for the lip: deepest point of the largest dark cloth area
cls = np.load(C / 'work' / 'body_classes_2k.npz')['cls']
dist = ndimage.distance_transform_edt(cls == 4)
y, x = np.unravel_index(np.argmax(dist), dist.shape)
dark_uv = np.array([(x + 0.5) / 2048, (y + 0.5) / 2048])
# assemble
vpos2 = np.concatenate([vpos, newpos])
w2 = np.concatenate([w, w[sv]])
tri2 = tri.copy()
for f in np.nonzero(S)[0]:
    tri2[f] = [new_index[int(v)] for v in tri[f]]
part2 = part.copy()
part2[S] = 6
lip_tri, lip_uv = [], []
for a, c, f, k in bedges:
    A, Cn = new_index[int(a)], new_index[int(c)]
    # shell face winds a -> c; the lip continues the surface outward-down: (c, a, a') and (c, a', c') reversed
    lip_tri += [[c, a, A], [c, A, Cn]]
    lip_uv += [[dark_uv] * 3, [dark_uv] * 3]
lip_tri = np.array(lip_tri)
tri3 = np.concatenate([tri2, lip_tri])
uv3 = np.concatenate([uv, np.array(lip_uv)])
part3 = np.concatenate([part2, np.full(len(lip_tri), 7)])
out = dict(b)
out.update(vpos=vpos2, w=w2, tri=tri3, uv=uv3, part=part3, pos=vpos2[tri3])
np.savez_compressed(C / 'work' / 'body_c_v2.npz', **out)
rep = {'shirt_faces': int(S.sum()), 'shell_verts': len(sv), 'loops': [(kind[i], len(lp)) for i, lp in enumerate(loops)],
       'lip_tris': len(lip_tri), 'faces': len(tri3), 'dark_uv': dark_uv.tolist(), 'dark_patch_radius_px': float(dist.max()),
       'offset_mm': [round(float(off.min()) * 1000, 1), round(float(off.max()) * 1000, 1)]}
json.dump(rep, open(C / 'work' / 'body_c_v2.json', 'w'), indent=1)
print('SHELL', json.dumps(rep))
