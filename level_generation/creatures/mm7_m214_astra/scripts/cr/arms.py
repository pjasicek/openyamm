"""Thickness of arms and neck across the limb: sprite (pixels across the axis of the raised bare arm) against the body under the guards. mm at her height."""
from view import *
from PIL import Image
S = 1.7476 / 206; N = P.parent / 'mm7_m214/native'
def across(nm, a, b, t):
    im = np.array(Image.open(N / f'm214{nm}.png').convert('RGBA'))[..., 3] > 0; y, x = np.where(im); im = im[y.min():, x.min():]; a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); q = np.array([-d[1], d[0]]); c = a + (b - a) * t; n = []
    for s in (1, -1):
        r = 0.
        while r < 12:
            u = c + q * s * r; i, j = int(u[1]), int(u[0])
            if not (0 <= i < im.shape[0] and 0 <= j < im.shape[1]) or not im[i, j]: break
            r += .1
        n.append(r)
    return sum(n)
K = Skin(0); T = tris(K.F); X = K.X
def model(p, q, t, part):
    a, b = RIG.pos[RIG.ix[p]], RIG.pos[RIG.ix[q]]; d = unit(b - a); c = a + (b - a) * t; k = (part[T] > .4).all(1) & (X[T][:, :, 0].mean(1) > (-.1 if 'Neck' in p else .1)); f = T[k]; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); h = (X - c) @ d; g = h[e[:, 0]] * h[e[:, 1]] < 0; e = e[g]; u = X[e[:, 0]] + (X[e[:, 1]] - X[e[:, 0]]) * (h[e[:, 0]] / (h[e[:, 0]] - h[e[:, 1]]))[:, None]; u = u - c; x = unit(np.cross(d, [0, 0, 1.] if abs(d[2]) < .95 else [1., 0, 0])); y = np.cross(d, x); w = [np.ptp(u @ (x * np.cos(o) + y * np.sin(o))) for o in np.linspace(0, np.pi, 24, endpoint=False)]; return 1000 * min(w), 1000 * max(w)
arm = K.of('upperarm', 'lowerarm', 'wrist'); pts = {'aa0': ((49, 40), (25, 48), (10, 24)), 'aa1': ((33, 38), (11, 49), (5, 26)), 'aa3': ((30, 38), (52, 50), (74, 22))}
print('part            sprite mm (views)            model mm, smallest and largest width')
for part, t, i, p, q in (('upper arm', .45, 0, 'UpperArm', 'Forearm'), ('upper arm', .6, 0, 'UpperArm', 'Forearm'), ('above elbow', .78, 0, 'UpperArm', 'Forearm'), ('forearm', .3, 1, 'Forearm', 'Hand'), ('forearm', .5, 1, 'Forearm', 'Hand'), ('forearm', .75, 1, 'Forearm', 'Hand'), ('wrist', .95, 1, 'Forearm', 'Hand')):
    print(f'{part:12s} {t:.2f}', [round(1000 * S * across(n, w[i], w[i + 1], t)) for n, w in pts.items()], [round(x) for x in model('B_L_' + p, 'B_L_' + q, t, arm)])
for t in (.3, .5, .7): print('neck', t, [round(x) for x in model('B_Neck', 'B_Head', t, K.of('neck', 'head'))])
