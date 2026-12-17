#!/usr/bin/env python3
"""Held prop against the body and the floor, every clip at --fps (default 96 = half frames of the 48 fps viewer).

The prop GLB's LOD0 mesh rides on the body's socket node. Prop vertices farther than --grip-excl m from the hand
(--hand, default B_R_Hand) are tested against every skinned body vertex except that forearm, hand and fingers: inside
= behind the nearest posed vertex's normal (area-weighted face normals), within 6 cm (the test of
rob_zombie_claude/tier_c/scripts/gates_c.py). Also the prop's lowest point below the floor (glTF y < 0), and the body joint of the deepest contact.
Usage: prop_body_rob.py <body glb> <prop glb> <out json> --socket Sword [--hand B_R_Hand] [--fps 96] [--grip-excl 0.09]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('out')
ap.add_argument('--socket', required=True)
ap.add_argument('--fps', type=float, default=96.0)
ap.add_argument('--grip-excl', type=float, default=0.09)
ap.add_argument('--hand', default='B_R_Hand', help='the holding hand joint (its forearm, hand and finger skin is not tested)')
args = ap.parse_args()

g = Glb(args.body)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pk = Glb(args.prop)
pp = pk.accessor(pk.json['meshes'][pk.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
skinned = [k for k, p in enumerate(m.primitives) if p['skinned']]
dom = np.concatenate([m.primitives[k]['joints'][np.arange(len(m.primitives[k]['joints'])),
                                                  np.argmax(m.primitives[k]['weights'], 1)] for k in skinned])
domn = np.array([jn[d] for d in dom])
def _below(node):
    out, stack = [], [node]
    while stack:
        x = stack.pop()
        out.append(x)
        stack.extend(g.json['nodes'][x].get('children', []))
    return out


_forearm = m.parent[ni[args.hand]]
_arm = {names[x] for x in _below(ni[args.hand])} | {names[_forearm]} | {
    names[x] for x in g.json['nodes'][_forearm].get('children', []) if 'twist' in names[x].lower()}
low_r = np.isin(domn, list(_arm))  # the holding forearm (and its twist), hand and fingers


def posed(W):
    sk = m.skinned_positions(W)
    sk = [sk[k] for k in skinned]
    pts = np.concatenate([p for p, _ in sk])
    nrm = np.zeros_like(pts)
    off = 0
    for p, t in sk:
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        for k in range(3):
            np.add.at(nrm, t[:, k] + off, fn)
        off += len(p)
    return pts, nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)


rep = {'body': args.body, 'prop': args.prop, 'socket': args.socket, 'fps': args.fps, 'clips': {}}
for clip in m.clips:
    dur = m.clip_times(clip)[-1]
    r = {'prop_body_cm': 0.0, 'prop_body_t': 0.0, 'frames_over_1cm': 0, 'prop_floor_cm': 0.0, 'body_part': None}
    for t in np.arange(0, dur + 1e-9, 1 / args.fps):
        W = m.world(m.sample(clip, float(t)))
        pts, nrm = posed(W)
        S = W[ni[args.socket]]
        q = pp @ S[:3, :3].T + S[:3, 3]
        q_far = q[np.linalg.norm(q - W[ni[args.hand]][:3, 3], axis=1) > args.grip_excl]
        tree = cKDTree(pts[~low_r])
        d, i = tree.query(q_far)
        sd = np.einsum('ij,ij->i', q_far - pts[~low_r][i], nrm[~low_r][i])
        ins = (sd < 0) & (d < 0.06)
        depth = float((-sd[ins]).max()) * 100 if ins.any() else 0.0
        if depth > r['prop_body_cm']:
            r['prop_body_cm'], r['prop_body_t'] = round(depth, 2), round(float(t), 3)
            k = np.flatnonzero(ins)[np.argmin(sd[ins])]
            r['body_part'] = str(domn[~low_r][i[k]])
        r['frames_over_1cm'] += int(depth > 1.0)
        r['prop_floor_cm'] = max(r['prop_floor_cm'], round(max(0.0, -float(q[:, 1].min())) * 100, 2))
    rep['clips'][clip] = r
    print(f"{clip:10s} prop in body {r['prop_body_cm']:5.2f} cm at {r['prop_body_t']:.3f} s "
          f"({r['frames_over_1cm']} frames > 1 cm, {r['body_part']}), below floor {r['prop_floor_cm']:.2f} cm", flush=True)
Path(args.out).write_text(json.dumps(rep, indent=1))
