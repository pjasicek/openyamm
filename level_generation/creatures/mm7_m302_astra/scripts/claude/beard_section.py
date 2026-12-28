"""beard_section.py [clip key]: side section of the beard in the posed clip, per height at three distances from the middle: front of the hair, back of the hair, front of vest/fleece/shirt/belt; mm ahead"""
import sys; from clips import *
c, t = make(sys.argv[1] if len(sys.argv) > 1 else 'Standing'); k = int(sys.argv[2]) if len(sys.argv) > 2 else 0; v = skinned(c, k); F = SHAPE['f']; tg = BAS[F[:, 0]]
def cut(sel, y, x):
    q = v[F[sel]]; o = np.array([x, y, -400.]); d = np.array([0, 0, 1.]); e1, e2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); g = np.where(abs(a) > 1e-9, 1 / np.where(a == 0, 1, a), 0); s = o - q[:, 0]; u = g * (s * h).sum(1); w = np.cross(s, e1); vv = g * (w @ d); T = g * (e2 * w).sum(1); m = (u >= 0) & (vv >= 0) & (u + vv <= 1) & (abs(a) > 1e-9); return np.sort(T[m] - 400)
hair = np.isin(tg, ['beard', 'lock', 'tache']); core = tg == 'beard'; body = np.isin(tg, ['vest', 'edge', 'shirt', 'belt', 'buckle', 'face', 'neck'])
print('y      | x: front of locks, front of core, back of core, front of clothes')
for y in range(1080, 640, -30):
    o = []
    for x in (0, 40, 75): a, b, d = cut(hair, y, x), cut(core, y, x), cut(body, y, x); f = lambda q, i: f'{q[i]:4.0f}' if len(q) else '   -'; o.append(f'{x:3d}: {f(a, -1)} {f(b, -1)} {f(b, 0)} {f(d, -1)}')
    print(y, ' | '.join(o))
