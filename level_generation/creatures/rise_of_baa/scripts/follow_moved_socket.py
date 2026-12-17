#!/usr/bin/env python3
"""Keep a free node (an arrow keyed in rig space) on a socket that fist_solve_rob.py --place moved in the hand.

For every translation key of <follower> in the given clips: add the socket's world displacement (new body vs old body
at that time), taken into the follower's parent space, weighted by how attached the follower is: 1 while it lies on
the socket's local --axis (lateral distance <= 1 cm: a nocked arrow on the bow), falling linearly to 0 at
--blend m off the axis (an arrow on its way from the quiver, or flying). Rotation and scale keys are not touched,
unless --rigid: then the follower also turns with the socket (its world transform carried by the socket's change).
A clip where the follower is off the socket at every key is left alone.
Writes <out glb> and prints the largest shift per clip.

Usage: follow_moved_socket.py <old body> <new body> <out glb> --socket Bow --follower Arrow [--clips Attack]
       [--axis x] [--blend 0.15]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as Rot

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('old')
ap.add_argument('new')
ap.add_argument('out')
ap.add_argument('--socket', required=True)
ap.add_argument('--follower', required=True)
ap.add_argument('--clips')
ap.add_argument('--axis', default='x', choices=['x', 'y', 'z'])
ap.add_argument('--blend', type=float, default=0.15)
ap.add_argument('--rigid', action='store_true', help='also turn the follower with the socket (rotation keys too): '
                'for a socket that was turned, not only moved (lane F1 2026-12-12: the gorgon bow canted about its '
                'riser, the nocked arrow carried with it)')
args = ap.parse_args()

mo = Model(Glb(args.old))
g = Glb(args.new)
mn = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
s, f = names.index(args.socket), names.index(args.follower)
clips = args.clips.split(',') if args.clips else [a['name'] for a in doc['animations']]
for an in doc['animations']:
    if an['name'] not in clips:
        continue
    for ch in an['channels']:
        if ch['target']['node'] != f or ch['target']['path'] != 'translation':
            continue
        smp = an['samplers'][ch['sampler']]
        ts = g.accessor(smp['input']).astype(float).ravel()
        vals = g.accessor(smp['output']).astype(float)
        shifts = []
        ax = 'xyz'.index(args.axis)
        rch = None
        if args.rigid:
            rch = next((c for c in an['channels'] if c['target']['node'] == f and c['target']['path'] == 'rotation'),
                       None)
            if rch is None or an['samplers'][rch['sampler']]['input'] != smp['input']:
                raise SystemExit(f'{an["name"]}: --rigid needs rotation keys at the translation key times')
            rsmp = an['samplers'][rch['sampler']]
            rvals = g.accessor(rsmp['output']).astype(float).reshape(-1, 4)
        weights = []
        for k, t in enumerate(ts):
            Wo, Wn = mo.world(mo.sample(an['name'], float(t))), mn.world(mn.sample(an['name'], float(t)))
            loc = np.linalg.solve(Wo[s][:3, :3], Wo[f][:3, 3] - Wo[s][:3, 3])
            lateral = float(np.linalg.norm(np.delete(loc, ax)))
            w = float(np.clip(1.0 - (lateral - 0.01) / (args.blend - 0.01), 0.0, 1.0))
            weights.append(w)
            par = mn.parent[f]
            M = Wn[par][:3, :3] if par >= 0 else np.eye(3)
            scaled = min(abs(np.linalg.det(Wo[s][:3, :3])), abs(np.linalg.det(Wo[f][:3, :3]))) > 1e-12
            if args.rigid and scaled:  # follower turns and moves with the socket: world (Wn_s Wo_s^-1) Wo_f, blended by w
                D = Wn[s] @ np.linalg.inv(Wo[s])
                full = D @ Wo[f]
                d = w * (full[:3, 3] - Wo[f][:3, 3])
                Ro = Wo[f][:3, :3] / np.linalg.norm(Wo[f][:3, :3], axis=0)
                Rf = full[:3, :3] / np.linalg.norm(full[:3, :3], axis=0)
                Rw = Rot.from_matrix(Ro) * Rot.from_rotvec(w * (Rot.from_matrix(Ro).inv() * Rot.from_matrix(Rf))
                                                           .as_rotvec())
                Mp = M / np.linalg.norm(M, axis=0)
                ql = (Rot.from_matrix(Mp).inv() * Rw).as_quat()  # x, y, z, w as glTF
                if ql @ rvals[k] < 0:
                    ql = -ql
                rvals[k] = ql
            else:
                d = w * (Wn[s][:3, 3] - Wo[s][:3, 3])
            vals[k] += np.linalg.solve(M, d)
            shifts.append(float(np.linalg.norm(d)))
        if max(weights) == 0.0:
            print(f'{an["name"]}: follower off the socket at every key, unchanged')
            continue
        if args.rigid:
            racc = doc['accessors'][rsmp['output']]
            rview = doc['bufferViews'][racc['bufferView']]
            rusers = sum(1 for a in doc['animations'] for c in a['channels']
                         if a['samplers'][c['sampler']]['output'] == rsmp['output'])
            if rusers != 1 or racc['componentType'] != 5126 or rview.get('byteStride', 0) not in (0, 16):
                raise SystemExit(f'{an["name"]}: follower rotation accessor is shared or not packed float32')
            rstart = rview.get('byteOffset', 0) + racc.get('byteOffset', 0)
            rdata = np.ascontiguousarray(rvals, np.float32).tobytes()
            g.bin[rstart:rstart + len(rdata)] = rdata
            racc['min'] = rvals.min(0).tolist()
            racc['max'] = rvals.max(0).tolist()
        acc = doc['accessors'][smp['output']]
        view = doc['bufferViews'][acc['bufferView']]
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        users = sum(1 for a in doc['animations'] for c in a['channels']
                    if a['samplers'][c['sampler']]['output'] == smp['output'])
        if users != 1 or acc['componentType'] != 5126 or view.get('byteStride', 0) not in (0, 12):
            raise SystemExit(f'{an["name"]}: follower translation accessor is shared or not packed float32')
        data = np.ascontiguousarray(vals, np.float32).tobytes()
        g.bin[start:start + len(data)] = data
        acc['min'] = vals.min(0).tolist()
        acc['max'] = vals.max(0).tolist()
        print(f'{an["name"]}: {len(ts)} keys, shift cm per key', ' '.join(f'{x * 100:.2f}' for x in shifts))
g.write(args.out)
print('WROTE', args.out)
