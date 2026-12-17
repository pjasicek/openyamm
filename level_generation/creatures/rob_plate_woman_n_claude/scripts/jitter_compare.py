"""Jitter gate for clip corrections (memory "Smooth clip corrections"): joint positions at 48 fps, second difference
(mm per frame^2) max and p95 over frames, and the angular step of the joint's world rotation (deg per frame) max, in the
source clip and the corrected clip. A correction passes when it adds no spike: corrected max <= source max x 1.25 + 0.5 mm.
Args: <source glb> <corrected glb> <clip,clip,...> <joint,joint,...>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
FPS = 48


def track(path, clip, joints):
    g = Glb(Path(path)); m = Model(g); names = [n.get('name') or '' for n in g.json['nodes']]
    an = next(a for a in g.json['animations'] if a['name'] == clip)
    dur = max(float(g.accessor(s['input']).max()) for s in an['samplers'])
    ts = np.arange(0, dur + 1e-6, 1 / FPS)
    P = {j: [] for j in joints}; R = {j: [] for j in joints}
    for t in ts:
        W = m.world(m.sample(clip, t))
        for j in joints:
            M = W[names.index(j)]; P[j].append(M[:3, 3].copy())
            r = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0); R[j].append(r)
    return {j: (np.array(P[j]), np.array(R[j])) for j in joints}


def stats(p, r):
    acc = np.linalg.norm(p[2:] - 2 * p[1:-1] + p[:-2], axis=1) * 1000
    rel = np.einsum('fij,fik->fjk', r[:-1], r[1:])
    ang = np.degrees(np.arccos(np.clip((np.trace(rel, axis1=1, axis2=2) - 1) / 2, -1, 1)))
    dang = np.abs(np.diff(ang))
    return acc.max(), np.percentile(acc, 95), dang.max()


bad = 0
for clip in sys.argv[3].split(','):
    a = track(sys.argv[1], clip, sys.argv[4].split(',')); b = track(sys.argv[2], clip, sys.argv[4].split(','))
    for j in a:
        sa, sb = stats(*a[j]), stats(*b[j])
        ok = sb[0] <= sa[0] * 1.25 + 0.5
        bad += not ok
        print(f'JITTER {clip:12s} {j:16s} acc max {sa[0]:6.2f} -> {sb[0]:6.2f} p95 {sa[1]:5.2f} -> {sb[1]:5.2f} '
              f'ang-step change max {sa[2]:5.2f} -> {sb[2]:5.2f} {"ok" if ok else "SPIKE"}')
print('JITTER', 'PASS' if bad == 0 else f'FAIL {bad}')
