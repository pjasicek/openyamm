"""Big-abdomen variant (Dread Spider, Black Widow): search the abdomen transform against every clip of a GLB.
The transform (Blender axes, about the pedicel = the Abdomen bone head): scale side sx, length sy, height sz, then
pitch the rear up by `pitch` degrees, then lift by dz. For each candidate: per clip, frames where a leg segment
(femur past its first 25 %, tibia, tarsus; radius 1.2 cm) enters the transformed abdomen's convex hull, and the
abdomen's lowest point. Args: <glb> [sx,sy,sz,pitch,dz[,cap] ...] (no transforms = grid search; ",cap": about the
abdomen's front cap, as abd_variant.py)"""
import itertools
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

m = Model(Glb(sys.argv[1]))
names = [n.get('name') for n in m.glb.json['nodes']]
prim = m.primitives[0]
jn = np.array([names[j] for j in m.joints])
J = prim['joints']; Wt = prim['weights']
ai = list(jn).index('Abdomen')
wA = np.where(J == ai, Wt, 0).sum(1)
W0 = m.world({})
bind = m.skinned_positions(W0)[0][0]
abd_node = names.index('Abdomen')
P = W0[abd_node][:3, 3]
G2B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])    # glTF -> Blender
B2G = G2B.T
LEGS = [f'{s}{i}' for s in 'LR' for i in range(1, 5)]
dom = jn[J[np.arange(len(J)), Wt.argmax(1)]]
tarsus_verts = {l: np.where(dom == f'Tarsus_{l}')[0] for l in LEGS}
R_LEG = 0.012


rigid_bind = bind[wA >= 0.99]
front_g = rigid_bind[:, 2].max()                              # glTF +z is Blender -y: the abdomen's front
CAP = rigid_bind[rigid_bind[:, 2] > front_g - 0.02].mean(0)   # the ",cap" pivot (abd_variant.py)


def transform(v, sx, sy, sz, pitch, dz, mode='pedicel'):
    pv = CAP if mode == 'cap' else P
    d = (v - pv) @ G2B.T
    d = d * np.array([sx, sy, sz])
    a = np.radians(pitch)                               # rear (+y) up (+z): rotate about +x by +a
    c, s = np.cos(a), np.sin(a)
    d = d @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]]).T
    d = d + np.array([0, 0, dz])
    return pv + d @ B2G.T


inv_bind_A = np.linalg.inv(W0[abd_node])
CLIPS = {}
for clip in m.clips:
    T = m.clip_times(clip)[-1]
    frames = []
    for t in np.arange(0, T + 1e-6, 1 / 24):
        W = m.world(m.sample(clip, float(t)))
        pts = m.skinned_positions(W)[0][0]
        segs = []
        for l in LEGS:
            fe, ti, ta = (W[names.index(f'{b}_{l}')][:3, 3] for b in ('Femur', 'Tibia', 'Tarsus'))
            v = pts[tarsus_verts[l]]
            tip = v[np.argmax(np.linalg.norm(v - ta, axis=1))]
            for a, b, start in ((fe, ti, 0.25), (ti, ta, 0.0), (ta, tip, 0.0)):
                u = np.linspace(start, 1, 10)[:, None]
                segs.append(a + (b - a) * u)
        segs = np.concatenate(segs)
        MA = W[abd_node] @ inv_bind_A                      # bind -> posed for Abdomen-rigid points
        local = (np.linalg.inv(MA) @ np.c_[segs, np.ones(len(segs))].T).T[:, :3]
        frames.append((MA, local))
    CLIPS[clip] = frames
# the narrow pedicel neck (first 3 cm) is left out: a convex hull would fill it and catch the rear hips
core = bind[(wA > 0.98) & (np.linalg.norm(bind - P, axis=1) > 0.03)]


def evaluate(params, verbose=False):
    tv = transform(core, *params)
    hull = ConvexHull(tv)
    eq = hull.equations
    total, worst_floor, report = 0, 9.0, []
    for clip, frames in CLIPS.items():
        bad, low, depth, who = 0, 9.0, 0.0, ""
        for MA, local in frames:
            s = local @ eq[:, :3].T + eq[:, 3]              # signed distance to each face plane (inside < 0)
            inside = (s.max(1) < R_LEG)
            if inside.any():
                bad += 1
                k = np.where(inside)[0][np.argmin(s[inside].max(1))]
                dd = float(-s[k].max()) + R_LEG
                if dd > depth:
                    depth, who = dd, f"{LEGS[k // 30]}.{'FTt'[(k % 30) // 10]}"
            posed = (MA @ np.c_[tv, np.ones(len(tv))].T).T[:, 1]
            low = min(low, float(posed.min()))
        total += bad
        worst_floor = min(worst_floor, low)
        report.append(f'{clip}: legs inside {bad}/{len(frames)} (depth {depth * 100:.1f} cm {who}), abdomen lowest {low:.3f}')
    size = (tv.max(0) - tv.min(0)) @ np.abs(G2B.T)
    top = float(tv[:, 1].max())
    if verbose:
        print('PARAMS', params, 'size (side, length, height)', np.round(size, 3), 'top', round(top, 3))
        print('\n'.join('  ' + r for r in report))
    return total, worst_floor, size, top


if len(sys.argv) > 2:
    for spec in sys.argv[2:]:
        parts = spec.split(',')
        evaluate(tuple(float(x) for x in parts[:5]) + tuple(parts[5:]), verbose=True)
    sys.exit()
rows = []
for sx, sy, sz, pitch, dz in itertools.product([1.2, 1.35, 1.5], [1.6, 1.75, 1.9], [1.5, 1.7, 1.9], [0, 10, 20],
                                               [0.0, 0.02, 0.04]):
    total, low, size, top = evaluate((sx, sy, sz, pitch, dz))
    rows.append((total, -sx, (sx, sy, sz, pitch, dz), round(low, 3), np.round(size, 3).tolist(), round(top, 3)))
rows.sort(key=lambda r: (r[0], r[1]))
for r in rows[:25]:
    print('GRID bad frames', r[0], 'params', r[2], 'abdomen lowest', r[3], 'size', r[4], 'top', r[5])
