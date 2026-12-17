#!/usr/bin/env python3
"""Held prop against the floor and the body, every clip at 48 fps (gltf venv). The prop GLB's LOD0 (vertices and
triangle centres) on its socket node; the body's LOD0 skinned.
  floor  lowest prop point per frame (m); frames more than 1 cm under y = 0.
  body   deepest prop point inside the body's outer surface (outer_surface.py faces; the holding hand, its fingers and
         forearm left out), signed against the nearest face within 12 cm, as arm_clear_ad.py measures hands.
Usage: prop_check_ex.py <body glb> <prop glb> <socket> [--side R] [--clips A,B] [--json out]"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb, Model, trs_matrix  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402
from outer_surface import outer_faces  # noqa: E402
from glb_mesh import read_mesh  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument('body'); ap.add_argument('prop'); ap.add_argument('socket')
ap.add_argument('--side', default='R'); ap.add_argument('--clips', default=''); ap.add_argument('--json')
o = ap.parse_args()
m = Model(Glb(o.body)); doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]; jn = [names[j] for j in m.joints]
P = m.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
tris, dom, off = [], [], 0
for k in USE:
    pr = P[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
    dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
tris = np.concatenate(tris); dom = np.concatenate(dom)
tok = f' {o.side} '
HOLD = ('Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Forearm')
held = np.array([tok in d and any(k in d for k in HOLD) for d in dom])
rest = np.concatenate([m.skinned_positions(m.world({}))[k][0] for k in USE])
body = np.where(~held[tris].any(1))[0]; body = body[outer_faces(rest, tris, body)]
PP, _, _, PT = read_mesh(o.prop)
pts0 = np.r_[PP, PP[PT].mean(1)]
si = names.index(o.socket); nd = doc['nodes'][si]
Ls = trs_matrix(nd.get('translation', [0, 0, 0]), nd.get('rotation', [0, 0, 0, 1]), nd.get('scale', [1, 1, 1]))
par = next(i for i, n in enumerate(doc['nodes']) if si in n.get('children', []))


def depth(pts, X):
    T = X[tris[body]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    dd, near = cKDTree((a + b + c) / 3).query(pts, k=12, distance_upper_bound=0.3)
    ok = np.isfinite(dd[:, 0]); res = np.zeros(len(pts))
    if not ok.any(): return res
    pts = pts[ok]; near = near[ok]; near = np.where(near >= len(T), near[:, :1], near)
    rp = np.repeat(pts, near.shape[1], 0)
    q, _ = closest_on_triangles(rp, a[near.ravel()], b[near.ravel()], c[near.ravel()])
    d = np.linalg.norm(rp - q, axis=1).reshape(near.shape); best = d.argmin(1); rows = np.arange(len(pts))
    cp = q.reshape(*near.shape, 3)[rows, best]; nn = n[near[rows, best]]
    side = np.einsum('ij,ij->i', pts - cp, nn)
    dd = d[rows, best]               # inside: behind the face within a 45 deg cone (the arm-hand gate's test), <= 12 cm
    res[ok] = np.where((side < 0) & (-side >= 0.7071 * dd) & (dd <= 0.12), -side, 0.0)
    return res


clips = o.clips.split(',') if o.clips else [a.get('name') for a in doc.get('animations', [])]
rep = {}
for clip in clips:
    ts = m.clip_times(clip); dur = ts[-1]
    lows, deps = [], []
    for t in np.arange(0, dur + 1e-6, 1 / 48):
        W = m.world(m.sample(clip, float(t)))
        sp = m.skinned_positions(W); X = np.concatenate([sp[k][0] for k in USE])
        M = W[si]; Q = pts0 @ M[:3, :3].T + M[:3, 3]          # the socket's own keys (the fall in Death) count
        lows.append(float(Q[:, 1].min())); dp = depth(Q, X); deps.append(float(dp.max()))
    lows = np.array(lows); deps = np.array(deps)
    rep[clip] = {'floor_min_cm': round(float(lows.min()) * 100, 1), 'floor_frames_under_1cm': int((lows < -0.01).sum()),
                 'body_max_cm': round(float(deps.max()) * 100, 1), 'body_frame48': int(deps.argmax()),
                 'body_frames_over_1cm': int((deps > 0.01).sum()), 'frames': int(len(lows))}
    r = rep[clip]
    print(f"{clip:13s} floor min {r['floor_min_cm']:6.1f} cm ({r['floor_frames_under_1cm']}f < -1cm) | body {r['body_max_cm']:5.1f} cm "
          f"@{r['body_frame48']} ({r['body_frames_over_1cm']}f > 1cm) of {r['frames']}", flush=True)
if o.json:
    json.dump(rep, open(o.json, 'w'), indent=1)
