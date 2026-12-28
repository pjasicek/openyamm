"""Bench for the fall: fall_try.py [frames, e.g. 14-48:2] -> bone groups through each other (joints next to each other left out), lowest point per part (mm), head and pelvis height, sword arm. fall(keys) -> numbers for a search."""
import sys, numpy as np, death, moves as M, export
from rig import *
from bones import Bones
NEXT = [{'Hips', S + 'UpLeg'} for S in ('Left', 'Right')] + [{S + a, S + b} for S in ('Left', 'Right') for a, b in (('UpLeg', 'Leg'), ('Leg', 'Foot'), ('ForeArm', 'Radius'), ('Radius', 'Hand'), ('Shoulder', 'Scapula'), ('UpLeg', 'Kneecap'), ('Kneecap', 'Leg'), ('Scapula', 'Arm'), ('Arm', 'ForeArm'), ('Arm', 'Radius'), ('ForeArm', 'Hand'), ('Foot', 'ToeBase'), ('Shoulder', 'Arm'))] + [{'Hips', 'Lumbar.0'}, {'Lumbar.0', 'Lumbar.1'}, {'Lumbar.1', 'Lumbar.2'}, {'Lumbar.2', 'Lumbar.3'}, {'Head', 'Jaw'}, {'Spine2', 'Lumbar.3'}]
B = Bones(); G = [g for g in B.g if not (g.startswith(('LeftHand', 'RightHand')) and g[-1].isdigit() and g[-1] in '12')]; side = lambda g: 'R' if g.startswith('RightHand') or g == 'Cutlass' else 'L' if g.startswith('LeftHand') else g
PAIRS = [(a, b) for i, a in enumerate(G) for b in G[i + 1:] if {a, b} not in NEXT and side(a) != side(b) and not (a.startswith('Neck') and b.startswith('Neck'))]
B.pose(bindR(), JX); REST = {q: B.depth(*q) for q in PAIRS}
PART = dict(pelvis=['Hips'], ribs=['Spine2'], skull=['Head', 'Jaw'], armR=['RightArm', 'RightForeArm', 'RightRadius'], handR=[g for g in B.g if g.startswith('RightHand')], blade=['Cutlass'], armL=['LeftArm', 'LeftForeArm', 'LeftRadius'], handL=[g for g in B.g if g.startswith('LeftHand')], thighR=['RightUpLeg', 'RightKneecap'], shinR=['RightLeg'], footR=['RightFoot', 'RightToeBase'], legL=['LeftUpLeg', 'LeftLeg'], footL=['LeftFoot', 'LeftToeBase'])
def fall(frames, q=None, fine=True):
    q = q or death.death(); R, p = extend(q, export.mixang(OPEN, LIMP, np.clip((np.arange(len(q['R'])) / 30 - .2), 0, 1))); hit, low = {}, {}
    if fine: R, p = export.glide.glide(R, p)
    for i in frames:
        B.pose(R[i], p[i]); low[i] = [min(B.x[g][:, 2].min() for g in v) * 1000 for v in PART.values()]
        for a, b in PAIRS:
            if B.near(a, b):
                d = B.depth(a, b)
                if d > max(.0005, REST[a, b] + .001): hit.setdefault((a, b), {})[i] = round(d * 1000, 1)
    return q, R, p, hit, low
if __name__ == '__main__':
    a = (sys.argv[1] if len(sys.argv) > 1 else '8-48:2').replace(':', '-').split('-'); fr = list(range(int(a[0]), int(a[1]) + 1, int(a[2]))); q, R, p, hit, low = fall(fr)
    for (a, b), v in sorted(hit.items(), key=lambda x: -sum(x[1].values())): print(f'{a} x {b}:', ' '.join(f'{i}:{d}' for i, d in v.items()))
    print('  f ' + ' '.join(f'{k:>6s}' for k in PART) + ' |  head pelvis cm | arm bend, forearm turn'); be, tu = M.bend(q, 'R'), turn_of(q, 'Right')
    for i in fr: print(f'{i:3d} ' + ' '.join(f'{x:6.0f}' for x in low[i]) + f" | {p[i, JI['Head'], 2] * 100:5.0f} {p[i, JI['Hips'], 2] * 100:5.0f} | {be[i]:4.0f} {tu[i]:4.0f}")
    h = p[:, JI['Head']]; print('head travel cm', ' '.join(f'{x:.0f}' for x in np.linalg.norm(np.diff(h, axis=0), axis=1) * 100))
