"""Leg crossing check per clip on the spider GLB: every frame (24 fps), the closest approach between bone segments of
different legs (femur = Femur head -> Tibia head, tibia = Tibia head -> Tarsus head, tarsus = Tarsus head -> the
lowest skinned point of its piece). Below 2.5 cm (two leg radii) the legs touch or pass through each other.
Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

m = Model(Glb(sys.argv[1]))
names = [n.get('name') for n in m.glb.json['nodes']]
legs = [f'{s}{i}' for s in 'LR' for i in range(1, 5)]
idx = {b: names.index(b) for b in names if b and any(b.endswith('_' + l) for l in legs)}
prim = m.primitives[0]
jn = [names[j] for j in m.joints]
dom = prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]
tarsus_verts = {l: np.where(dom == jn.index(f'Tarsus_{l}'))[0] for l in legs}


def seg_dist(p, q, r, s):
    d1, d2, w = q - p, s - r, p - r
    a, b, c, d, e = d1 @ d1, d1 @ d2, d2 @ d2, d1 @ w, d2 @ w
    den = a * c - b * b
    sN = np.clip((b * e - c * d) / den, 0, 1) if den > 1e-12 else 0.0
    tN = np.clip((b * sN + e) / c, 0, 1) if c > 1e-12 else 0.0
    sN = np.clip((b * tN - d) / a, 0, 1) if a > 1e-12 else 0.0
    return float(np.linalg.norm((p + d1 * sN) - (r + d2 * tN)))


worst_all = []
import os
ONLY = os.environ.get("CLIP")      # CLIP=<name>: that clip only, every frame printed
for clip in m.clips:
    if ONLY and clip != ONLY:
        continue
    length = m.clip_times(clip)[-1]
    worst = (9.0, None, 0.0); bad = 0; frames = 0
    for t in np.arange(0, length + 1e-6, 1 / 24):
        W = m.world(m.sample(clip, float(t)))
        pts = m.skinned_positions(W)[0][0]
        segs = {}; frames += 1; fmin = 9.0
        for l in legs:
            fe, ti, ta = (W[idx[f'{b}_{l}']][:3, 3] for b in ('Femur', 'Tibia', 'Tarsus'))
            v = pts[tarsus_verts[l]]
            tip = v[np.argmax(np.linalg.norm(v - ta, axis=1))]
            segs[l] = [(fe, ti), (ti, ta), (ta, tip)]
        for i, a in enumerate(legs):
            for b in legs[i + 1:]:
                for k, sa in enumerate(segs[a]):
                    for j, sb in enumerate(segs[b]):
                        if k == 0 and j == 0 or a[0] != b[0] and (k == 0 or j == 0):
                            continue        # femur roots sit side by side at the body
                        dd = seg_dist(*sa, *sb)
                        if dd < fmin:
                            fmin, fpair = dd, f'{a}.{k} x {b}.{j}'
                        if dd < worst[0]:
                            worst = (dd, f'{a}.{k} x {b}.{j}', float(t))
        bad += fmin < 0.025
        if ONLY:
            print(f"  t {t:.2f} closest {fmin:.3f} {fpair}")
    worst_all.append(worst[0])
    print('LEGS %-9s closest %.3f m  %s at %.2f s  frames under 2.5 cm %d/%d  %s' % (clip, worst[0], worst[1], worst[2], bad, frames,
                                                         'TOUCH' if worst[0] < 0.025 else 'ok'))
print('LEGS worst %.3f m' % min(worst_all))
