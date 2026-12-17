#!/usr/bin/env python3
"""Arm-torso clearance (gltf venv; coordinator's note for the heavier Executioner): per clip at 48 fps and per side,
the deepest upper-arm or forearm skin vertex inside the torso's outer surface (faces whose vertices are mostly on the
pelvis, spine, neck and clavicle bones; outer_surface.py), signed against the nearest face, inside when behind it within a 45 deg cone and at most 6 cm deep (the arm-hand
gate's test; a plain sign test read points off a face's edge as up to 12 cm deep); the armpit ring (vertices within ARMPIT of the shoulder joint) is left out, it is
where the arm meets the torso. Prints per clip L/R max cm, the frame, frames over 1 cm. Optional second GLB: the
same numbers for a reference body (the Archdevil) side by side.
Usage: arm_torso_ex.py <glb> [reference glb] [--json out] [--clips A,B] [--frames (every third 48 fps frame printed;
every frame with env ALL=1, each with the deepest vertex's bone, u upper arm or f forearm)]"""
import json, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE.parent / 'claude_shared'))
from glb_pose import Glb, Model  # noqa: E402
from detached_parts_audit import closest_on_triangles  # noqa: E402
from outer_surface import outer_faces  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith('--')]
out_json = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
if out_json in args: args.remove(out_json)
ONLY = sys.argv[sys.argv.index('--clips') + 1].split(',') if '--clips' in sys.argv else None
if ONLY: args.remove(','.join(ONLY))
FRAMES = '--frames' in sys.argv
ARMPIT = 0.16
TORSO = ('Pelvis', 'Spine', 'Neck')


def measure(path):
    m = Model(Glb(path)); doc = m.glb.json
    names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}; jn = [names[j] for j in m.joints]
    P = m.primitives; USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
    tris, dom, off = [], [], 0
    for k in USE:
        pr = P[k]; tris.append(pr['triangles'] + off); off += len(pr['positions'])
        dom.append(np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))]))
    tris = np.concatenate(tris); dom = np.concatenate(dom)
    rest = np.concatenate([m.skinned_positions(m.world({}))[k][0] for k in USE])
    torso_v = np.array([any(t in d for t in TORSO) and 'Thigh' not in d for d in dom])
    tf = np.where(torso_v[tris].sum(1) >= 2)[0]; tf = tf[outer_faces(rest, tris, tf)]
    arm = {s: np.where(np.array([f' {s} ' in d and ('UpperArm' in d or 'Forearm' in d) for d in dom]))[0] for s in 'LR'}
    res = {}
    for clip in [a.get('name') for a in doc.get('animations', []) if not ONLY or a.get('name') in ONLY]:
        dur = m.clip_times(clip)[-1]; per = {s: [] for s in 'LR'}; part = {s: [] for s in 'LR'}
        for t in np.arange(0, dur + 1e-6, 1 / 48):
            W = m.world(m.sample(clip, float(t)))
            sp = m.skinned_positions(W); X = np.concatenate([sp[k][0] for k in USE])
            T = X[tris[tf]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]
            n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            tree = cKDTree((a + b + c) / 3)
            for s in 'LR':
                sh = W[ix[f'Bip01 {s} UpperArm']][:3, 3]
                v = arm[s][np.linalg.norm(X[arm[s]] - sh, axis=1) > ARMPIT]; p = X[v]
                _, near = tree.query(p, k=10)
                rp = np.repeat(p, near.shape[1], 0)
                q, _ = closest_on_triangles(rp, a[near.ravel()], b[near.ravel()], c[near.ravel()])
                d = np.linalg.norm(rp - q, axis=1).reshape(near.shape); best = d.argmin(1); rows = np.arange(len(p))
                cp = q.reshape(*near.shape, 3)[rows, best]; nn = n[near[rows, best]]
                side = np.einsum('ij,ij->i', p - cp, nn)
                dd = d[rows, best]        # the arm-hand gate's inside test: behind the face within a 45 deg cone, <= 6 cm
                dep = np.where((side < 0) & (-side >= 0.7071 * dd) & (dd <= 0.06), -side, 0.0)
                per[s].append(float(dep.max())); part[s].append('u' if 'UpperArm' in dom[v[int(dep.argmax())]] else 'f')
        if FRAMES:
            st = 1 if os.environ.get('ALL') else 3
            print(Path(path).name, clip, {s: [f'{x * 100:.1f}{part[s][i]}' for i, x in list(enumerate(per[s]))[::st]] for s in 'LR'},
                  flush=True)
        res[clip] = {s: {'max_cm': round(max(per[s]) * 100, 1), 'frame48': int(np.argmax(per[s])),
                         'frames_over_1cm': int((np.array(per[s]) > 0.01).sum())} for s in 'LR'}
    return res


main = measure(args[0]); ref = measure(args[1]) if len(args) > 1 else None
for clip, r in main.items():
    line = f"{clip:13s} L {r['L']['max_cm']:5.1f} cm ({r['L']['frames_over_1cm']}f>1) R {r['R']['max_cm']:5.1f} cm ({r['R']['frames_over_1cm']}f>1)"
    if ref and clip in ref:
        q = ref[clip]; line += f"   | ref L {q['L']['max_cm']:5.1f} ({q['L']['frames_over_1cm']}f) R {q['R']['max_cm']:5.1f} ({q['R']['frames_over_1cm']}f)"
    print(line, flush=True)
if out_json:
    json.dump({'glb': args[0], 'clips': main, 'reference': ref}, open(out_json, 'w'), indent=1)
