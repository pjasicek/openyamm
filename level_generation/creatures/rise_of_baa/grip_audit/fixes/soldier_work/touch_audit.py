#!/usr/bin/env python3
"""Grip fixes, soldier: every frame (48 fps, the viewer's rate) of the given clips, how close the left hand's skin comes
to a prop outside the hand's lock windows (support.json), where nothing should touch it. Two measures per frame: the
nearest distance to the prop's surface (points 3 mm apart on its triangles) and the depth of skin inside the round
shaft (within 3 cm of its axis, by the shaft's radius in 2 cm steps along it). A free frame fails with skin over 0.8 cm deep
in the shaft (the gates' sink limit), or under --gap cm from the surface more than 0.05 s from a lock window.
Usage: touch_audit.py <body glb> <prop glb> <support.json> Clip[,Clip...] [--gap 0.3]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body, prop, support, clips = sys.argv[1:5]
gap = float(sys.argv[sys.argv.index('--gap') + 1]) if '--gap' in sys.argv else 0.3
m = Model(Glb(body))
pg = Glb(prop)
prim0 = pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]
P0 = pg.accessor(prim0['attributes']['POSITION']).astype(float)
pts = [P0]
for a, b, c_ in pg.accessor(prim0['indices']).astype(int).reshape(-1, 3):
    e1, e2 = P0[b] - P0[a], P0[c_] - P0[a]
    A, B = np.meshgrid(np.linspace(0, 1, int(np.ceil(np.linalg.norm(e1) / 0.003)) + 1),
                       np.linspace(0, 1, int(np.ceil(np.linalg.norm(e2) / 0.003)) + 1), indexing='ij')
    keep = A + B <= 1 + 1e-9
    pts.append(P0[a] + np.outer(A[keep], e1) + np.outer(B[keep], e2))
P = np.concatenate(pts)
tree = cKDTree(P)
c = P0.mean(0)
u = np.linalg.eigh(np.cov((P0 - c).T))[1][:, -1]
for _ in range(4):  # the shaft's own line, as support_hand_rob.py fits it
    v = P0 - c
    thin = np.linalg.norm(v - np.outer(v @ u, u), axis=1) < 0.03
    c = P0[thin].mean(0)
    u_new = np.linalg.eigh(np.cov((P0[thin] - c).T))[1][:, -1]
    u = u_new if u_new @ u >= 0 else -u_new
ps = (P - c) @ u
pr = np.linalg.norm((P - c) - np.outer(ps, u), axis=1)
core = pr < 0.03
edges = np.arange(ps.min(), ps.max() + 0.02, 0.02)
prof = np.zeros(len(edges))
np.maximum.at(prof, np.clip(((ps[core] - edges[0]) / 0.02).astype(int), 0, len(edges) - 1), pr[core])

names = [n.get('name') for n in m.glb.json['nodes']]
ni = {n: i for i, n in enumerate(names)}


def under(j, top):
    while j >= 0:
        if j == top:
            return True
        j = m.parent[j]
    return False


LH = [j for j in m.joints if under(j, ni['Bip01 L Hand'])]


def skin(Wf, nodes):
    pal = Wf[m.joints] @ m.inverse_binds
    out, leads = [], []
    for prim in m.primitives:
        if not prim['skinned']:
            continue
        J, Wt = prim['joints'], prim['weights']
        lead = np.asarray(m.joints)[J[np.arange(len(J)), Wt.argmax(1)]]
        sel = np.isin(lead, nodes)
        Ph = np.c_[prim['positions'][sel], np.ones(int(sel.sum()))]
        acc = np.zeros((len(Ph), 3))
        for i in range(J.shape[1]):
            acc += Wt[sel][:, i:i + 1] * np.einsum('nij,nj->ni', pal[J[sel][:, i]], Ph)[:, :3]
        out.append(acc)
        leads.append(lead[sel])
    return np.concatenate(out), np.concatenate(leads)


sup = json.loads(Path(support).read_text())['clips']
bad_all = 0
for clip in clips.split(','):
    wins = sup.get(clip, {}).get('windows_s', [])
    outs = sup.get(clip, {}).get('reach_out_s', [])
    dur = m.clip_times(clip)[-1]
    rows = []
    for k in range(int(dur * 48) + 1):
        t = k / 48.0
        locked = any(a <= t <= b for a, b in wins) and not any(a <= t <= b for a, b in outs)
        W = m.world(m.sample(clip, t))
        Si = np.linalg.inv(W[ni['Xbase']])
        hl, hlead = skin(W, LH)
        hl = hl @ Si[:3, :3].T + Si[:3, 3]
        d, _ = tree.query(hl)
        hs = (hl - c) @ u
        hr = np.linalg.norm((hl - c) - np.outer(hs, u), axis=1)
        on = (hs > edges[0]) & (hs < edges[-1])
        dep = np.where(on, prof[np.clip(((hs - edges[0]) / 0.02).astype(int), 0, len(edges) - 1)] - hr, -1.0)
        deep = int(np.argmax(dep))
        rows.append([t, locked, d.min() * 100, float(dep[deep]) * 100, False, names[hlead[deep]]])
    lock_t = [r[0] for r in rows if r[1]]
    for r in rows:  # touching is allowed next to a lock (the hand arriving or leaving), sinking nowhere
        near = any(abs(r[0] - t_) <= 0.05 for t_ in lock_t)
        r[4] = not r[1] and (r[3] > 0.8 or (r[2] < gap and not near))
    nb = sum(r[4] for r in rows)
    bad_all += nb
    free = [r for r in rows if not r[1]]
    worst = min(free, key=lambda r: r[2]) if free else None
    print(f'{clip:13s} frames {len(rows)} locked {sum(r[1] for r in rows)} | free frames touching {nb}'
          + (f' | nearest free {worst[2]:.2f} cm at {worst[0]:.3f} s (depth {worst[3]:+.2f})' if worst else ''))
    for r in rows:
        if r[4]:
            print(f'   {r[0]:.3f} s: surface {r[2]:.2f} cm, depth in shaft {r[3]:+.2f} cm ({r[5]})')
print(f'TOUCH {"PASS" if bad_all == 0 else "FAIL"} free frames touching {bad_all}')
