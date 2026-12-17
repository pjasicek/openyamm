#!/usr/bin/env python3
"""Crossbowman (lane L6b): B's and C's bolt case (Maestro xm1005 / xm1006: a red cylindrical case at the right hip),
a rigid attachment on B_Pelvis authored in that joint's space.

A cylinder RADIUS round and LENGTH long hanging from the belt at the right hip, behind the side seam (the right hand
holds the crossbow's grip in front of the hip): its top at TOP (bind pose, metres), its axis running down, out and
back along DOWN. Red leather with three darker bands (top, middle, bottom) and a dark lid; a short loop over the belt.
With --gate <body glb>: every clip at 30 fps, the LOD0 body (pieces removed or hidden on B/C left out) taken into
B_Pelvis's bind space, the deepest vertex inside the cylinder (PASS: <= 0.3 cm); the result goes to
work/l6b/boltcase_gate.json.
Writes export/rob_crossbowman_boltcase.glb and review/boltcase/boltcase_basecolor.png.
Usage: xb_boltcase.py [--gate <body glb>]

NOT SHIPPED (2026-12-11, the coordinator's "only if cheap"): every place on the right hip tried fails the gate on an
arm, a case rigid on the pelvis cannot leave its lane: at the side seam the hanging right arm of Fidget and the
forearm of Death (3.9 cm), behind the hip the upper arm of Death as it swings back (3.2 cm, the values below), in
front and angled forward the thigh in every clip (3.7 cm). The export is removed after a gate run; a case would need a
strap and its own swing (or a death clip that keeps the arm forward)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE.parent / 'rise_of_baa' / 'scripts'))
import xb_mesh as xm  # noqa: E402
from glb_pose import Glb  # noqa: E402

RADIUS, LENGTH = 0.036, 0.25
TOP = np.array([-0.14, 1.02, -0.135])
DOWN = np.array([-0.06, -1.0, -0.36])
DOWN /= np.linalg.norm(DOWN)
LIMIT = 0.003
RED, BAND, LID = np.array([150, 34, 30]), np.array([88, 22, 20]), np.array([60, 40, 30])

# ---- geometry (bind pose): body tube with slightly swollen ends, a lid, a belt loop
k = 16
st = np.linspace(0, 1, 13)
path = TOP + DOWN * (st[:, None] * LENGTH)
sec = [xm.ellipse(k, RADIUS * (1.06 if s in (0.0, 1.0) or abs(s - 0.5) < 0.05 else 1.0),
                  RADIUS * (1.06 if s in (0.0, 1.0) or abs(s - 0.5) < 0.05 else 1.0)) for s in st]
parts = xm.sweep('case', path, sec, [0.0, 0.0, 1.0], 'red')
lid = TOP - DOWN * 0.012
parts += xm.sweep('lid', [lid, TOP + DOWN * 0.004], [xm.ellipse(k, RADIUS * 1.1, RADIUS * 1.1)] * 2, [0, 0, 1.0],
                  'lid')
out_dir = np.cross(DOWN, [0, 0, 1.0])
out_dir /= np.linalg.norm(out_dir)
loop_a = TOP + DOWN * 0.03 - out_dir * (RADIUS + 0.004)
loop = [loop_a, loop_a + np.array([0.02, 0.05, 0.0]), loop_a + np.array([0.035, 0.03, 0.0])]
parts += xm.sweep('loop', loop, [xm.ellipse(6, 0.012, 0.003)] * 3, [0, 0, 1.0], 'lid')

SIZE = 256
scale = xm.pack(parts, SIZE, 0.0015)
rng = np.random.default_rng(11)
fine = rng.normal(0, 1, (SIZE, SIZE)).astype(np.float32)
base = np.zeros((SIZE, SIZE, 3), np.float32)
rough = np.full((SIZE, SIZE), 0.6, np.float32)
for p in parts:
    ox, oy, w, h = p.box
    x0, y0, x1, y1 = int(ox) - 3, int(oy) - 3, int(np.ceil(ox + w)) + 3, int(np.ceil(oy + h)) + 3
    if p.group == 'red' and p.name == 'case':
        # u runs along the case (metres from the top, packed: rotated if the chart is tall)
        cols = np.repeat(RED[None, None, :].astype(np.float32), y1 - y0, 0).repeat(x1 - x0, 1)
        along_x = w >= h
        n = (x1 - x0) if along_x else (y1 - y0)
        f = (np.arange(n) - 3) / max(1.0, (w if along_x else h))
        band = (f < 0.06) | (np.abs(f - 0.5) < 0.04) | (f > 0.94)
        bm = band[None, :] if along_x else band[:, None]
        cols = np.where(bm[..., None], BAND[None, None, :], cols)
        base[y0:y1, x0:x1] = cols
    else:
        base[y0:y1, x0:x1] = (RED if p.group == 'red' else LID)[None, None, :]
base *= (1 + 0.06 * fine)[..., None]
img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB')
mr = Image.fromarray(np.stack([np.zeros_like(rough), rough * 255, np.zeros_like(rough)], -1).astype(np.uint8))

g = Glb(HERE / 'export' / 'rob_crossbowman.glb')
names = [nd.get('name') for nd in g.json['nodes']]
skin = g.json['skins'][0]
kj = [names[j] for j in skin['joints']].index('B_Pelvis')
ibm = np.asarray(g.accessor(skin['inverseBindMatrices']), np.float64).reshape(-1, 4, 4).transpose(0, 2, 1)[kj]
for p in parts:
    p.pos = (np.c_[p.pos, np.ones(len(p.pos))] @ ibm.T)[:, :3]
out = HERE / 'export' / 'rob_crossbowman_boltcase.glb'
ntri = xm.write_glb(out, 'BoltCase', parts, {'base': img, 'mr': mr}, 'BoltCase')
(HERE / 'review' / 'boltcase').mkdir(parents=True, exist_ok=True)
img.save(HERE / 'review' / 'boltcase' / 'boltcase_basecolor.png')
print('BOLTCASE', ntri, 'triangles ->', out)

if '--gate' in sys.argv:
    import xb_retarget as xr  # noqa: E402
    from l6_head_split import dump_pieces  # noqa: E402
    gp = xr.gp
    m = gp.Model(gp.Glb(sys.argv[sys.argv.index('--gate') + 1]))
    on = xr.names(m)
    d = dict(np.load(HERE / 'work' / 'lod0_before.npz'))
    pid = dump_pieces(d)
    vp = np.full(len(d['pos']), -1)
    for i, t in enumerate(d['tri']):
        vp[t] = pid[i]
    dtree = cKDTree(d['pos'])
    drop = {7, 5, 18, 14, 1, 6, 11, 16, 17, 19, 20, 21, 22, 23}
    lod0 = [i for i, pr in enumerate(m.primitives) if pr.get('mesh', 0) == 0 and pr['skinned']]
    keep = {}
    for i in lod0:
        pos = m.primitives[i]['positions'][:, :3]
        _, near = dtree.query(pos)
        keep[i] = ~np.isin(vp[near], list(drop))
    lead = np.concatenate([np.asarray(m.joints)[m.primitives[i]['joints'][np.arange(len(keep[i])),
                                                                        m.primitives[i]['weights'].argmax(1)]][keep[i]]
                           for i in lod0])
    j = on.index('B_Pelvis')
    bind = np.linalg.inv(m.inverse_binds[list(m.joints).index(j)])
    res, worst = {}, 0.0
    for clip in ['Standing', 'Walking', 'Running', 'Attack', 'Hit', 'Death', 'Dead', 'Fidget']:
        ts = m.clip_times(clip)
        best = (-1.0, None, None)
        for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
            w = m.world(m.sample(clip, t))
            S = m.skinned_positions(w)
            Q = np.vstack([S[i][0][keep[i]] for i in lod0])
            M = bind @ np.linalg.inv(w[j])
            Q = (np.c_[Q, np.ones(len(Q))] @ M.T)[:, :3] - TOP
            a = Q @ DOWN
            r = np.linalg.norm(Q - a[:, None] * DOWN, axis=1)
            inside = (a > -0.012) & (a < LENGTH)
            depth = np.where(inside, RADIUS * 1.06 - r, -1.0)
            kk = int(np.argmax(depth))
            if depth[kk] > best[0]:
                best = (float(depth[kk]), float(t), (Q[kk] + TOP).round(3).tolist(), on[lead[kk]])
        res[clip] = {'depth_cm': round(max(best[0], 0) * 100, 2), 't': best[1], 'at_xyz': best[2], 'joint': best[3]}
        worst = max(worst, max(best[0], 0))
        print('BOLTCASE GATE', clip, res[clip])
    res['pass'] = worst <= LIMIT
    json.dump(res, open(HERE / 'work' / 'l6b' / 'boltcase_gate.json', 'w'), indent=1)
    print('BOLTCASE GATE', 'PASS' if worst <= LIMIT else 'FAIL', 'worst', round(worst * 100, 2), 'cm')
