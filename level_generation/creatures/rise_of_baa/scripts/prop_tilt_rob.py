#!/usr/bin/env python3
"""Tilt a held prop about its grip centre so it stays out of the body in every clip (no Blender).

A prop moved into the palm channel can swing into the thigh where it used to clear it. This turns the socket node
(rest and every clip's keys) by one constant rotation about the grip centre, about the two axes across the handle,
chosen on a grid (--max deg, --step deg) to minimise the summed depth of prop points (farther than --grip-excl m
from B_R_Hand) inside the body (all skinned vertices but the right forearm, hand and fingers; the test of
prop_body_rob.py) over all clips at --fps, plus a small cost per degree of tilt. The handle keeps passing through the
same grip centre, so re-solve the fingers afterwards (fist_solve_rob.py without --place).

Usage: prop_tilt_rob.py <body glb> <prop glb> <out glb> --socket Sword --grip -0.03,0.10 [--max 20 --step 2.5
       --fps 24 --near 0.12 --grip-excl 0.09]
Writes <out glb> and <out glb>.tilt.json."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--socket', required=True)
ap.add_argument('--grip', required=True)
ap.add_argument('--max', type=float, default=20.0)
ap.add_argument('--step', type=float, default=2.5)
ap.add_argument('--fps', type=float, default=24.0)
ap.add_argument('--near', type=float, default=0.12)
ap.add_argument('--grip-excl', type=float, default=0.09)
ap.add_argument('--per-degree', type=float, default=0.05, help='cost (cm of summed depth) per degree of tilt')
args = ap.parse_args()
s0, s1 = (float(x) for x in args.grip.split(','))

g = Glb(args.body)
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
sock = ni[args.socket]
pk = Glb(args.prop)
pp = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
near = pp[np.linalg.norm(pp, axis=1) < args.near]
c_loc = near.mean(0)
u = np.linalg.eigh(np.cov((near - c_loc).T))[1][:, -1]
if u[1] < 0:
    u = -u
pivot = c_loc + u * 0.5 * (s0 + s1)
e1 = np.cross(u, [1.0, 0.0, 0.0] if abs(u[0]) < 0.9 else [0.0, 1.0, 0.0])
e1 /= np.linalg.norm(e1)
e2 = np.cross(u, e1)

skinned = [k for k, p in enumerate(m.primitives) if p['skinned']]
dom = np.concatenate([m.primitives[k]['joints'][np.arange(len(m.primitives[k]['joints'])),
                                                  np.argmax(m.primitives[k]['weights'], 1)] for k in skinned])
domn = np.array([jn[d] for d in dom])
keep = ~np.array([n.startswith('B_R_') and any(a in n for a in ('Forearm', 'Hand', 'Finger')) for n in domn])


def rot(axis, ang):
    a = axis / np.linalg.norm(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


frames = []
for clip in m.clips:
    dur = m.clip_times(clip)[-1]
    for t in np.arange(0, dur + 1e-9, 1 / args.fps):
        W = m.world(m.sample(clip, float(t)))
        sk = m.skinned_positions(W)
        sk = [sk[k] for k in skinned]
        pts = np.concatenate([p for p, _ in sk])
        nrm = np.zeros_like(pts)
        off = 0
        for p, tri in sk:
            fn = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
            for k in range(3):
                np.add.at(nrm, tri[:, k] + off, fn)
            off += len(p)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        frames.append((clip, float(t), W[sock].copy(), W[ni['B_R_Hand']][:3, 3].copy(), cKDTree(pts[keep]), pts[keep],
                       nrm[keep]))
print('frames', len(frames), flush=True)


def depths(Rt):
    q_loc = pivot + (pp - pivot) @ Rt.T
    out = []
    for clip, t, S, hand, tree, pts, nrm in frames:
        q = q_loc @ S[:3, :3].T + S[:3, 3]
        q = q[np.linalg.norm(q - hand, axis=1) > args.grip_excl]
        d, i = tree.query(q)
        sd = np.einsum('ij,ij->i', q - pts[i], nrm[i])
        ins = (sd < 0) & (d < 0.06)
        out.append(float((-sd[ins]).max()) * 100 if ins.any() else 0.0)
    return np.array(out)


base = depths(np.eye(3))
grid = np.arange(-args.max, args.max + 1e-9, args.step)
best = None
for a in grid:
    for b in grid:
        Rt = rot(e1, np.radians(a)) @ rot(e2, np.radians(b))
        dp = depths(Rt)
        c = float(dp.sum()) + args.per_degree * float(np.hypot(a, b))
        if best is None or c < best[0]:
            best = (c, a, b, dp)
c, a, b, dp = best
Rt = rot(e1, np.radians(a)) @ rot(e2, np.radians(b))
per_clip = {}
for (clip, t, *_), d0, d1 in zip(frames, base, dp):
    r = per_clip.setdefault(clip, {'before_cm': 0.0, 'after_cm': 0.0})
    r['before_cm'] = round(max(r['before_cm'], d0), 2)
    r['after_cm'] = round(max(r['after_cm'], d1), 2)
print('tilt deg', a, b, 'summed depth', round(float(base.sum()), 1), '->', round(float(dp.sum()), 1), flush=True)
for k, v in per_clip.items():
    print(f'{k:10s} {v}', flush=True)

# write: socket local' = socket local . T, T = [Rt, pivot - Rt pivot]
qt = matrix_quaternion(Rt)
tt = pivot - Rt @ pivot


def compose(tr, q, sc):
    Rq = quaternion_matrix(q) * np.asarray(sc)[None, :]
    return tr + Rq @ tt, matrix_quaternion(quaternion_matrix(q) @ Rt)


node = doc['nodes'][sock]
tr0 = np.array(node.get('translation', [0.0, 0.0, 0.0]))
q0 = np.array(node.get('rotation', [0.0, 0.0, 0.0, 1.0]))
sc0 = np.array(node.get('scale', [1.0, 1.0, 1.0]))
t_new, q_new = compose(tr0, q0, sc0)
node['translation'], node['rotation'] = t_new.tolist(), [float(x) for x in q_new]


def overwrite(acc_index, values):
    acc = doc['accessors'][acc_index]
    view = doc['bufferViews'][acc['bufferView']]
    if acc['componentType'] != 5126 or view.get('byteStride', 0) not in (0, 4 * values.shape[1]):
        raise SystemExit(f'accessor {acc_index} is not tightly packed float32')
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    data = np.ascontiguousarray(values, np.float32).tobytes()
    g.bin[start:start + len(data)] = data
    acc['min'] = values.min(0).astype(float).tolist()
    acc['max'] = values.max(0).astype(float).tolist()


uses = {}
for an in doc['animations']:
    for ch in an['channels']:
        o = an['samplers'][ch['sampler']]['output']
        uses[o] = uses.get(o, 0) + 1
changed = 0
for an in doc['animations']:
    chans = {ch['target']['path']: ch for ch in an['channels'] if ch['target']['node'] == sock}
    if not chans:
        continue
    times = None
    vals = {}
    for path, ch in chans.items():
        smp = an['samplers'][ch['sampler']]
        vals[path] = g.accessor(smp['output']).astype(float)
        if times is None:
            times = g.accessor(smp['input'])
    n = max(len(v) for v in vals.values())
    tr = vals.get('translation', np.tile(tr0, (n, 1)))
    rq = vals.get('rotation', np.tile(q0, (n, 1)))
    sc = vals.get('scale', np.tile(sc0, (n, 1)))
    if not (len(tr) == len(rq) == len(sc)):  # keys on different times: rotation and translation must share them
        if len(np.unique(np.round(rq, 6), axis=0)) == 1 and len(np.unique(np.round(sc, 6), axis=0)) == 1:
            rq = np.tile(rq[0], (len(tr), 1))
            sc = np.tile(sc[0], (len(tr), 1))
        else:
            raise SystemExit(f'{an.get("name")}: socket keys on different times')
    out_t, out_q = zip(*[compose(a_, b_, c_) for a_, b_, c_ in zip(tr, rq, sc)])
    new = {'translation': np.array(out_t), 'rotation': np.array(out_q)}
    for path in ('translation', 'rotation'):
        if path not in chans:
            continue
        ch = chans[path]
        smp = an['samplers'][ch['sampler']]
        v = new[path][:len(vals[path])] if len(vals[path]) == len(new[path]) else new[path][:1].repeat(len(vals[path]), 0)
        if uses[smp['output']] == 1:
            overwrite(smp['output'], v)
        else:
            an['samplers'].append({'input': smp['input'], 'output': g.append_accessor(v, 'VEC4' if path == 'rotation'
                                   else 'VEC3'), 'interpolation': smp.get('interpolation', 'LINEAR')})
            ch['sampler'] = len(an['samplers']) - 1
        changed += 1
g.write(args.out)
Path(args.out + '.tilt.json').write_text(json.dumps({'body': args.body, 'prop': args.prop, 'socket': args.socket,
                                                     'tilt_deg': [float(a), float(b)], 'pivot_prop_local': pivot.tolist(),
                                                     'fps': args.fps, 'per_clip_max_depth_cm': per_clip,
                                                     'channels_written': changed}, indent=1))
print('WROTE', args.out, changed, 'channels', flush=True)
