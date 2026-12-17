#!/usr/bin/env python3
"""Lift a held prop out of the floor where a clip lays it down (no Blender).

For each named clip, the prop's lowest point (its LOD0 mesh on the socket node) is measured at 96 fps; where it is
below the floor (glTF y < 0) the socket is corrected, solved on the 96 fps grid, carried to the keys of the clip's
B_R_Hand rotation channel (a key takes the largest correction within its two intervals), spread (max over +-2 keys,
then a Gaussian of 1.5 keys, never below the solve) and written as the socket's channels in that clip (added when the
clip has none). Two modes:
- --mode rotate (default): turn the prop about its grip (the point of the handle axis nearest the right MCP
  centroid), about the horizontal axis across the handle, by the smallest angle (0.25 deg steps, up to --max-deg)
  that lifts its lowest point to the floor plus --margin cm; the grip stays in the fist. Falls back to a lift for
  frames the turn cannot clear.
- --mode lift: move the socket straight up by the depth plus --margin cm (the prop slides in the hand by that much).

Usage: prop_floor_rob.py <body glb> <prop glb> <out glb> --socket Sword_R --clips Death,Rise,Dead [--mode rotate]
       [--max-deg 10] [--margin 0.05] [--near 0.12]
Writes <out glb> and <out glb>.floor.json."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--socket', required=True)
ap.add_argument('--clips', required=True)
ap.add_argument('--mode', choices=('rotate', 'lift'), default='rotate')
ap.add_argument('--max-deg', type=float, default=10.0)
ap.add_argument('--margin', type=float, default=0.05)
ap.add_argument('--near', type=float, default=0.12)
args = ap.parse_args()
MARGIN = args.margin / 100.0

g = Glb(args.body)
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
sock = ni[args.socket]
pk = Glb(args.prop)
pp = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
near = pp[np.linalg.norm(pp, axis=1) < args.near]
c_loc = near.mean(0)
u_loc = np.linalg.eigh(np.cov((near - c_loc).T))[1][:, -1]
MCP = ['B_R_Finger1', 'B_R_Finger2', 'B_R_Finger3', 'B_R_Finger4']
rep = {'body': args.body, 'prop': args.prop, 'socket': args.socket, 'mode': args.mode, 'clips': {}}


def rot(axis, ang):
    a = axis / np.linalg.norm(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def frame(clip, t):
    W = m.world(m.sample(clip, float(t)))
    S = W[sock].copy()
    q = pp @ S[:3, :3].T + S[:3, 3]
    C = S[:3, :3] @ c_loc + S[:3, 3]
    u = S[:3, :3] @ u_loc
    u /= np.linalg.norm(u)
    kn = np.mean([W[ni[n]][:3, 3] for n in MCP], 0)
    pivot = C + u * ((kn - C) @ u)
    axis = np.cross(u, [0.0, 1.0, 0.0])
    return W, S, q, pivot, axis


def correction(clip, t):
    """(angle rad, lift m) that put the prop's lowest point at margin above the floor."""
    W, S, q, pivot, axis = frame(clip, t)
    if q[:, 1].min() >= 0:
        return 0.0, 0.0
    if args.mode == 'rotate' and np.linalg.norm(axis) > 1e-6:
        for step in np.arange(0.25, args.max_deg + 1e-9, 0.25):
            for sgn in (1, -1):
                Rw = rot(axis, np.radians(step * sgn))
                if ((q - pivot) @ Rw.T + pivot)[:, 1].min() >= MARGIN:
                    return np.radians(step * sgn), 0.0
    return 0.0, -q[:, 1].min() + MARGIN


for an in doc['animations']:
    clip = an.get('name')
    if clip not in args.clips.split(','):
        continue
    ref = next(ch for ch in an['channels'] if ch['target']['node'] == ni['B_R_Hand'] and ch['target']['path'] == 'rotation')
    in_acc = an['samplers'][ref['sampler']]['input']
    times = g.accessor(in_acc)[:, 0].astype(float)
    dense = np.union1d(times, np.arange(0.0, times[-1] + 1e-9, 1 / 96.0))
    sol = np.array([correction(clip, t) for t in dense])
    depth_before = max(max(0.0, -frame(clip, t)[2][:, 1].min()) for t in dense)
    if not np.abs(sol).any():
        rep['clips'][clip] = {'below_floor_cm': 0.0}
        continue
    keyed = []
    for col in range(2):
        v = sol[:, col]
        sign = np.sign(v[np.argmax(np.abs(v))])
        a = np.abs(v)
        kk = np.array([a[(dense >= times[max(k - 1, 0)] - 1e-9) & (dense <= times[min(k + 1, len(times) - 1)] + 1e-9)]
                       .max() for k in range(len(times))])
        sm = np.maximum(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(kk, 5, mode='nearest'), 1.5, mode='nearest'),
                        kk)
        keyed.append(sm * sign)
    ang_k, lift_k = keyed
    trs, rqs = [], []
    for k, t in enumerate(times):
        W, S, q, pivot, axis = frame(clip, t)
        Rw = rot(axis, ang_k[k]) if np.linalg.norm(axis) > 1e-6 else np.eye(3)
        Sw = np.eye(4)
        Sw[:3, :3] = Rw @ S[:3, :3]
        Sw[:3, 3] = Rw @ (S[:3, 3] - pivot) + pivot + np.array([0.0, lift_k[k], 0.0])
        L = np.linalg.inv(W[m.parent[sock]]) @ Sw          # the socket's new local matrix
        sc = np.linalg.norm(L[:3, :3], axis=0)
        trs.append(L[:3, 3])
        qn = matrix_quaternion(L[:3, :3] / sc[None, :])
        if rqs and np.dot(qn, rqs[-1]) < 0:
            qn = -qn
        rqs.append(qn)
    for path, vals, typ in (('translation', np.array(trs), 'VEC3'), ('rotation', np.array(rqs), 'VEC4')):
        an['samplers'].append({'input': in_acc, 'output': g.append_accessor(vals.astype(np.float32), typ),
                               'interpolation': 'LINEAR'})
        chan = next((ch for ch in an['channels'] if ch['target']['node'] == sock and ch['target']['path'] == path),
                    None)
        if chan is None:
            an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': sock, 'path': path}})
        else:
            chan['sampler'] = len(an['samplers']) - 1
    m = Model(g)
    after = max(max(0.0, -frame(clip, t)[2][:, 1].min()) for t in dense)
    rep['clips'][clip] = {'below_floor_cm_before': round(depth_before * 100, 2),
                          'max_turn_deg': round(float(np.degrees(np.abs(ang_k).max())), 2),
                          'max_lift_cm': round(float(np.abs(lift_k).max()) * 100, 2),
                          'keys_changed': int(((np.abs(ang_k) > 1e-9) | (np.abs(lift_k) > 1e-9)).sum()),
                          'keys': len(times), 'below_floor_cm_after': round(after * 100, 2)}
    print(clip, rep['clips'][clip], flush=True)
g.write(args.out)
Path(args.out + '.floor.json').write_text(json.dumps(rep, indent=1))
print('WROTE', args.out, flush=True)
