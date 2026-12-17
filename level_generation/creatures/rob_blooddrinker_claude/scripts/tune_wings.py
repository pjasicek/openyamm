"""Tries wing key candidates on the motion-test GLB without re-splicing: the clip's base pose is sampled, the wing joints'
rotations are replaced by wing_motion's keys for the candidate, and the wing gate rules are measured (wing triangles
crossing non-spine body triangles, lowest wing point). Prints the f values of hit frames.
Usage: tune_wings.py <motion test glb> <clip> <candidates json>   (json: {"name": {"ATTACK"|"DEATH": keys,
       "DEAD": [r, s, k, w]}})"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import extra_clip_gates as ecg  # noqa: E402
import wing_motion as wm  # noqa: E402

body = ecg.Body(sys.argv[1])
clip = sys.argv[2]
cands = json.load(open(sys.argv[3]))
m = body.model
gd = m.glb.json
nb = len(m.primitives[0]['positions'])
nw = len(m.primitives[1]['positions'])
T, tj, names = body.tris, body.tri_joint, body.names
WT = T[(T >= nb).all(1) & (T < nb + nw).all(1)]
BMASK = (T < nb).all(1) & np.array([not names[j].startswith("B_Spine") for j in tj])
BT, BJ = T[BMASK], tj[BMASK]
rest = wm.rest_world(gd)
wing_nodes = {f'Wing_{s}_{k}': names.index(f'Wing_{s}_{k}') for s in 'LR' for k in (1, 2, 3)}


def hits(V):
    cw, cb = V[WT].mean(1), V[BT].mean(1)
    rw = np.linalg.norm(V[WT] - cw[:, None], axis=2).max(1)
    rb = np.linalg.norm(V[BT] - cb[:, None], axis=2).max(1)
    lists = cKDTree(cb).query_ball_point(cw, float(rw.max() + rb.max()))
    i = np.repeat(np.arange(len(WT)), [len(x) for x in lists])
    if not len(i):
        return 0
    j = np.concatenate([np.array(x, int) for x in lists])
    ok = np.linalg.norm(cw[i] - cb[j], axis=1) <= rw[i] + rb[j]
    i, j = i[ok], j[ok]
    h = ecg.seg_tri(V, WT[i], BT[j]) | ecg.seg_tri(V, BT[j], WT[i])
    JOINTS.extend(names[x] for x in BJ[j[h]])
    return int(h.sum())


times = np.array(m.clip_times(clip))
step = max(1, len(times) // 40)
import os  # noqa: E402
TRACE = os.environ.get("TRACE")
WL = m.primitives[1]["positions"][:, 0] > 0   # left wing by rest position (+X is the figure's left)
for cname, cand in cands.items():
    for key, value in cand.items():
        setattr(wm, key, [tuple(v) for v in value] if key in ('ATTACK', 'DEATH') else value)
    keys = wm.clip_keys(clip, times, gd, None, rest)
    low, low_f, bad, JOINTS = 9.0, 0.0, [], []
    for idx in range(0, len(times), step):
        local = m.sample(clip, float(times[idx]))
        for name, node in wing_nodes.items():
            trs = local.setdefault(node, [p.copy() for p in m.rest[node]])
            trs[1] = keys[name][idx]
        posed = m.skinned_positions(m.world(local))
        V = np.concatenate([p for p, _ in posed])
        lw = float(V[nb:nb + nw, 1].min())
        if lw < low:
            low, low_f = lw, round(float((times[idx] - times[0]) / (times[-1] - times[0])), 2)
        n = hits(V)
        if TRACE:
            Wv = V[nb:nb + nw]
            print(f"  f {(times[idx] - times[0]) / (times[-1] - times[0]):.2f} body {V[:nb, 1].min():+.3f} wingL "
                  f"{Wv[WL, 1].min():+.3f} wingR {Wv[~WL, 1].min():+.3f} hits {n}")
        if n:
            bad.append(round(float((times[idx] - times[0]) / (times[-1] - times[0])), 2))
    print(f'{cname:12s} wing_low {low:+.3f} hit_frames {len(bad)} at f {bad} joints {sorted(set(JOINTS))} low_f {low_f}')
