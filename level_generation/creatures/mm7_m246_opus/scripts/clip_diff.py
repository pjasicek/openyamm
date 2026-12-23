"""clip_diff.py <installed.glb> <candidate.glb>: per clip, which joints turn differently against their parent (largest difference in degrees over the clip), length, key count, and the path of the sword hand
against the chest and in the world (largest difference in cm)."""
import sys; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave'); import numpy as np; from sway import load, pose
from scipy.spatial.transform import Rotation as Ro
def curves(p):
    d, acc = load(p); o = {}
    for a in d['animations']:
        c = {}
        for x in a['channels']: s = a['samplers'][x['sampler']]; c[(d['nodes'][x['target']['node']]['name'], x['target']['path'])] = (acc(s['input'])[:, 0], acc(s['output']))
        o[a['name']] = c
    return d, o
A, B = curves(sys.argv[1]), curves(sys.argv[2])
for k in A[1]:
    a, b = A[1][k], B[1][k]; T = [max(t[-1] for t, _ in q.values()) for q in (a, b)]; r = {}
    for (n, w), (t, v) in a.items():
        if w == 'rotation': r[n] = float(np.degrees((Ro.from_quat(v).inv() * Ro.from_quat(b[(n, w)][1])).magnitude()).max()) if len(v) == len(b[(n, w)][1]) else 999
    pa, pb = pose(sys.argv[1], k, 60)[0], pose(sys.argv[2], k, 60)[0]; h = lambda q, n: np.array([f[n] for f in q]); hd = np.linalg.norm(h(pa, 'Sword') - h(pb, 'Sword'), axis=1).max() * 100; L = lambda q: np.array([f['_RB_Spine1'].T @ (f['Sword'] - f['B_Spine1']) for f in q]); ch = np.linalg.norm(L(pa) - L(pb), axis=1).max() * 100
    print(f'{k:9s} {T[0]:.2f}/{T[1]:.2f} s | sword hand moved: world {hd:4.1f} cm, against the chest {ch:4.1f} cm | same joints {sum(x < .5 for x in r.values())} of {len(r)}; changed:', ', '.join(f'{n} {x:.0f}' for n, x in sorted(r.items(), key=lambda z: -z[1])[:14] if x >= .5))
