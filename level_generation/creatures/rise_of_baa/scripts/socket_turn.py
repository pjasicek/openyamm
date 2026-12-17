#!/usr/bin/env python3
"""Turn a socket node about one of its own axes by a fixed angle in every clip and at rest (audit lane F1, 2026-12-12:
the gorgon's bow canted about its riser so the string passes beside the heel of the bow hand instead of through it).
Every rotation key of the socket (each output accessor once) and its rest rotation become q * q_turn (a local turn: the
pivot is the socket's origin, its children follow). Translation keys are not touched. Pair with
follow_moved_socket.py --rigid for a free node that lies on the socket (a nocked arrow).
Usage: socket_turn.py <in glb> <out glb> --socket Bow --axis y --deg 8"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--socket', required=True)
ap.add_argument('--axis', default='y', choices=['x', 'y', 'z'])
ap.add_argument('--deg', type=float, required=True)
args = ap.parse_args()


def qmul(a, b):  # glTF order x, y, z, w
    ax, ay, az, aw = a.T
    bx, by, bz, bw = b.T
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


g = Glb(args.src)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
s = names.index(args.socket)
h = np.radians(args.deg) / 2
qt = np.zeros(4)
qt['xyz'.index(args.axis)] = np.sin(h)
qt[3] = np.cos(h)
node = doc['nodes'][s]
node['rotation'] = qmul(np.array([node.get('rotation', [0, 0, 0, 1])], float), qt[None])[0].tolist()
done = set()
for an in doc['animations']:
    for ch in an['channels']:
        if ch['target']['node'] != s or ch['target']['path'] != 'rotation':
            continue
        out = an['samplers'][ch['sampler']]['output']
        if out in done:
            continue
        done.add(out)
        acc = doc['accessors'][out]
        view = doc['bufferViews'][acc['bufferView']]
        if acc['componentType'] != 5126 or view.get('byteStride', 0) not in (0, 16):
            raise SystemExit(f'{an["name"]}: socket rotation accessor is not packed float32')
        users = {c['target']['node'] for a in doc['animations'] for c in a['channels']
                 if a['samplers'][c['sampler']]['output'] == out}
        if users != {s}:
            raise SystemExit(f'{an["name"]}: rotation accessor {out} is shared with other nodes')
        q = g.accessor(out).astype(float).reshape(-1, 4)
        q = qmul(q, np.repeat(qt[None], len(q), 0))
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        data = np.ascontiguousarray(q, np.float32).tobytes()
        g.bin[start:start + len(data)] = data
        acc['min'] = q.min(0).tolist()
        acc['max'] = q.max(0).tolist()
g.write(args.dst)
print(f'{args.socket} turned {args.deg} deg about its {args.axis}: rest and {len(done)} rotation accessors')
print('WROTE', args.dst)
