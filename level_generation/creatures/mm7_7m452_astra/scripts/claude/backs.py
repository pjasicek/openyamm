"""backs.py <clips.npz> [rig.npz]: where a back face shows in front of the next front face, by part, over poses and 24 views, in cm2 of picture (0 wanted: such a spot is an opening one can look into)"""
from solve import *
from kit import Rig, clips
from rast import _l, ptr
from collections import Counter
b = Rig(sys.argv[2] if len(sys.argv) > 2 else P / 'work/claude/rig.npz'); F = np.ascontiguousarray(b.f.astype('i4')); R = 1000; S = 2.4
def pick(v, fn, az, el, at):
    a, e = np.radians([az, el]); d = A([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = A([np.cos(a), np.sin(a), 0]); u = np.cross(d, r); q = v - at; p = np.ascontiguousarray(np.stack([R / 2 + q @ r * R / S, R / 2 - q @ u * R / S, -(q @ d)], 1).astype('f4')); fr = fn @ d >= 0
    def draw(f): f = np.ascontiguousarray(f); z = np.empty(R * R, 'f4'); i = np.empty(R * R, 'i4'); c = np.zeros((R * R, 3), 'f4'); _l.rast(ptr(p), ptr(f), len(f), R, R, ptr(z), ptr(i), ptr(c)); return z, i
    z0, i0 = draw(F); z1, i1 = draw(F[fr]); h = (i0 >= 0) & ~fr[np.maximum(i0, 0)] & ((i1 < 0) | (np.abs(z1 - z0) > .0015)); return Counter(b.tag[i0[h]].tolist())
for c, fr in (('Standing', (0, 40)), ('Fidget', (45,)), ('Attack', (4, 9, 14, 20, 24, 29, 36)), ('Walking', (0, 8, 16, 24)), ('Jog', (0, 5, 10, 15)), ('Hit', (8, 16)), ('Death', (12, 24, 39))):
    r, p = clips(sys.argv[1])[c]; n = Counter(); worst = (0, '')
    for i in fr:
        v = b.skin(r[i], p[i]); fn = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]])
        for az in range(0, 360, 45):
            for el in (-20, 5, 45):
                k = pick(v, fn, az, el, p[i, IX['B_Pelvis']]); n += k; m = max(k.items(), key=lambda x: x[1], default=('', 0)); worst = max(worst, (m[1], f'{m[0]} frame {i} view {az}:{el}'))
    s = (S / R * 100) ** 2; print(f'{c:9s} per picture {sum(n.values()) * s / len(fr) / 24:6.2f} cm2 |', {k: round(x * s / len(fr) / 24, 2) for k, x in n.most_common(9)}, '| worst', round(worst[0] * s, 1), worst[1])
