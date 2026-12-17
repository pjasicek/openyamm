"""How are an arm's half-joint helpers keyed in a clip? Per 1/24 s: the joint's local rotation angle from rest, the
helper's, and the helper's angle from the half rotation (slerp(rest, joint, 0.5), helper_keys.py's rule).
Usage: helper_probe.py <glb> <clip> <L|R>"""
import sys

import numpy as np

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model  # noqa: E402

g = Glb(sys.argv[1]); m = Model(g); CLIP, SIDE = sys.argv[2], sys.argv[3]
names = [n.get('name') for n in g.json['nodes']]


def qang(a, b):
    return float(np.degrees(2 * np.arccos(min(1.0, abs(float(np.dot(a, b)))))))


def half(r0, q):
    s = 1.0 if np.dot(q, r0) >= 0 else -1.0
    h = q * s + r0
    return h / np.linalg.norm(h)


for joint in ('UpperArm', 'Forearm'):
    j, h = names.index(f'Bip01 {SIDE} {joint}'), names.index(f'Bip01 {SIDE} {joint}_H')
    r0 = np.array(g.json['nodes'][j].get('rotation', [0, 0, 0, 1]), float)
    rh = np.array(g.json['nodes'][h].get('rotation', [0, 0, 0, 1]), float)
    print(joint, 'rest joint vs helper', round(qang(r0, rh), 1))
    for t in np.arange(0, float(m.clip_times(CLIP)[-1]) + 1e-6, 1 / 24):
        loc = m.sample(CLIP, float(t))
        qj = np.asarray(loc.get(j, m.rest[j])[1], float); qh = np.asarray(loc.get(h, m.rest[h])[1], float)
        print(f'  {t:.3f} joint {qang(r0, qj):6.1f} helper {qang(rh, qh):6.1f} helper-vs-half {qang(half(r0, qj), qh):6.1f}')
