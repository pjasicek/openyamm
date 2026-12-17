"""Soften a joint's whip inside a time window of one clip: each rotation key in [t0, t1] moves toward the slerp between
the window's edge poses, by (1 - keep) x a smooth bump (0 at the edges, 1 in the middle), so the motion keeps its
direction and timing but loses part of its peak. Only that channel's keys change (new accessor; the rest of the GLB is
kept). For EBORA's die2 on the Witch: the neck whips 19 -> 66 -> 24 deg in 0.25 s as she lands (EBORA itself 9.6 % bad
head surface at that moment, the Witch with her long hair 13.1 %).
Usage: soften_joint.py <in.glb> <out.glb> --clip Death --joint "Bip01 Neck" --window 0.5 0.85 --keep 0.45"""
import argparse, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, slerp

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--clip', required=True); ap.add_argument('--joint', action='append', required=True)
ap.add_argument('--window', type=float, nargs=2, required=True); ap.add_argument('--keep', type=float, default=0.5)
o = ap.parse_args()
g = Glb(Path(o.src))
names = [n.get('name') for n in g.json['nodes']]
anim = next(a for a in g.json['animations'] if a['name'] == o.clip)
t0, t1 = o.window
for joint in o.joint:
    node = names.index(joint)
    ch = next(c for c in anim['channels'] if c['target']['node'] == node and c['target']['path'] == 'rotation')
    s = anim['samplers'][ch['sampler']]
    ts = g.accessor(s['input'])[:, 0].astype(float); q = g.accessor(s['output']).astype(float)

    def at(t):
        k = int(np.clip(np.searchsorted(ts, t, side='right') - 1, 0, len(ts) - 2))
        f = float(np.clip((t - ts[k]) / max(ts[k + 1] - ts[k], 1e-9), 0, 1))
        return slerp(q[k], q[k + 1], f)
    qa, qb = at(t0), at(t1)
    out = q.copy(); peak_before = peak_after = 0.0
    for k, t in enumerate(ts):
        if t0 < t < t1:
            u = (t - t0) / (t1 - t0); bump = np.sin(np.pi * u) ** 2
            base = slerp(qa, qb, u)
            out[k] = slerp(base, q[k], 1 - (1 - o.keep) * bump)
            d0 = 2 * np.degrees(np.arccos(min(1, abs(float(np.dot(base, q[k]))))))
            d1 = 2 * np.degrees(np.arccos(min(1, abs(float(np.dot(base, out[k]))))))
            peak_before, peak_after = max(peak_before, d0), max(peak_after, d1)
    s['output'] = g.append_accessor(out.astype(np.float32), 'VEC4')
    print('SOFTEN', o.clip, joint, 'window', t0, t1, 'peak off the baseline %.1f -> %.1f deg' % (peak_before, peak_after))
g.write(Path(o.dst))
