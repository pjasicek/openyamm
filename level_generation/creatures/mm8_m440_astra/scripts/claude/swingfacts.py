"""swingfacts.py: every second frame of the Attack: hand height, club's slope (+ up) and side angle (+ to his left), lowest club point, tip speed and speed of the hand kept per frame after the hit; heel steps of the walk"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); sys.argv, args = sys.argv[:1], sys.argv[1:]
from posed import *
for role in args or ['Attack']:
    p, r = clip(role, False); K, H = J.index('Club'), J.index('B_R_Hand'); c = [club(role, i)[0] for i in range(len(p))]; tip = A([q[np.linalg.norm(q - p[i][K] * 1000, axis=1).argmax()] for i, q in enumerate(c)]); h = p[:, H] * 1000; d = tip - h; v = np.r_[0, np.linalg.norm(np.diff(h, axis=0), axis=1)] * .06; vt = np.r_[0, np.linalg.norm(np.diff(tip, axis=0), axis=1)] * .06
    for i in range(0, len(p), 2): print(f'{role} f{i:2d} {i / 60:.3f}s hand y {h[i][1]:5.0f} x {h[i][0]:5.0f} z {h[i][2]:5.0f}  club slope {np.degrees(np.arcsin(d[i][1] / np.linalg.norm(d[i]))):4.0f} side {np.degrees(np.arctan2(d[i][0], d[i][2])):5.0f}  lowest {c[i][:, 1].min():5.0f}  tip x {tip[i][0]:5.0f}  hand {v[i]:4.1f}  tip {vt[i]:5.1f} m/s')
    k = v[1:] / np.maximum(v[:-1], .3); j = range(58, min(75, len(k))); print('hand speed kept per frame f58..f75:', [round(float(k[i]), 2) for i in j])
p, r = clip('Walking', False); s = A([[p[i][J.index(f'B_{q}_Foot')][1] * 1000 + (r[i][J.index(f'B_{q}_Foot')] @ A([0, -.1, -.08]))[1] * 1000 for q in 'RL'] for i in range(len(p))]); print('heel rise per frame, walk: most %.0f mm' % np.diff(s, axis=0).max())
