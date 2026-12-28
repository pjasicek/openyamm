"""club.py: the club as on the sprite: a grown piece of wood that widens evenly from the fist to a blunt end, with knots, a slight bend and an uneven outline. The piece in the fist keeps the section of the installed club, so the modelled grip fits.
Writes export/mm7_m302_club_c.glb (near level, clay colour) and work/claude/club_high.npz (v, f in millimetres, the wood relief for the bake; uv of the unrolled bark in uv). The installed club file is not touched."""
from motion import *
from glblib import Glb
from ren import PAL
from numpy import sin, cos, exp, pi
TOP = 570                                                    # the sprite's club is .53 of the body height long; the installed one was .44
RY = [-66, -60, -45, -30, 0, 30, 60, 90, 120, 502, 527, 547, 562, TOP]; RR = [15, 21.5, 24.3, 24.4, 22, 19.4, 17.2, 18.6, 23., 57, 57, 50, 35, 12]
R0 = PchipInterpolator(RY, RR); free = lambda y: ss(66, 130, y)
# knots: height, bearing (degrees), how far they stand out, half width; the big ones are stubs of cut branches with a hollow in the middle
KNOTS = [(130, 40, 5, 13), (178, 205, 9, 17), (222, 95, 7, 16), (262, 312, 12, 20), (315, 150, 10, 20), (338, 30, 13, 22), (385, 245, 14, 24), (418, 100, 13, 23), (452, 340, 15, 25), (484, 195, 12, 24), (512, 70, 13, 24), (522, 285, 12, 22)]
def surface(y, a, fine=False):
    """point of the club's skin at height y and bearing a (radians)"""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); g = free(y); r = R0(y); e = 0
    e = e + g * r * (.055 * sin(2 * a + y / 61) + .045 * sin(3 * a - y / 43 + 1.1) + .035 * sin(y / 23 + 2 * sin(a))) + g * (.022 * r) * sin(5 * a + y / 31)
    for ky, ka, h, w in KNOTS:
        da = (a - np.radians(ka) + pi) % (2 * pi) - pi; d = np.hypot((y - ky) / 1.15, da * r) / w; h = .85 * h; e = e + g * h * exp(-d ** 2)
        if fine: e = e - g * h * .55 * exp(-(d / .34) ** 2) + g * 1.1 * exp(-((d - .62) / .10) ** 2) - g * .9 * exp(-((d - .95) / .13) ** 2)
    if fine:                                                    # bark drawn along the wood: furrows that wander round the knots
        k = sum(h / w * .9 * np.sign((a - np.radians(ka) + pi) % (2 * pi) - pi) * exp(-np.hypot((y - ky) / 1.6, ((a - np.radians(ka) + pi) % (2 * pi) - pi) * r) ** 2 / (1.7 * w) ** 2) for ky, ka, h, w in KNOTS)
        u = a + .10 * sin(y / 37 + 1.3) + .05 * sin(y / 13.7 + 3 * a) + .35 * k; q = np.abs(sin(7.5 * u + .8 * sin(y / 29) + 1.4 * sin(2 * a + y / 90))); f2 = np.abs(sin(17 * u + 1.1 * sin(y / 17) + 1.7 * sin(3 * a)))
        e = e - g * (2.7 * (1 - q) ** 3.2 * (.35 + .65 * np.clip(.5 + .8 * sin(y / 33 + 5 * sin(a)), 0, 1)) + 1.1 * (1 - f2) ** 3) - (1 - g) * .35 * (1 - f2) ** 2
    cut = ss(550, 569, y); r = r + e * (1 - cut); b = free(y); cx = 5.5 * sin((y - 95) / 205) * b - 2 * b; cz = 6.5 * sin((y - 60) / 245 + .4) * b - 3 * b; return np.stack([cx + r * sin(a), y + 0 * a, cz + r * cos(a)], -1)
def loft(ys, n, fine=False):
    a = np.arange(n) * 2 * pi / n; X = surface(np.asarray(ys, float)[:, None], a[None], fine); m = len(ys); f = []
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); A, B, C_, D_ = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; odd = ((i + j) % 2).astype(bool); f = np.vstack([np.where(odd[..., None], np.stack([A, B, C_], -1), np.stack([A, B, D_], -1)).reshape(-1, 3), np.where(odd[..., None], np.stack([A, C_, D_], -1), np.stack([B, C_, D_], -1)).reshape(-1, 3)])
    X = X.reshape(-1, 3); p0, p1 = X[:n].mean(0) - [0, 1.2, 0], X[-n:].mean(0) + [0, 1.5, 0]; k = len(X); X = np.vstack([X, p0, p1]); q = np.arange(n); f = np.vstack([f, np.c_[q, np.full(n, k), (q + 1) % n], np.c_[(m - 1) * n + q, (m - 1) * n + (q + 1) % n, np.full(n, k + 1)]])
    t = X[f]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); s = (nn * (t.mean(1) - [0, 0, 0]) * [1, 0, 1]).sum()
    if s < 0: f = f[:, ::-1]; nn = -nn
    N = np.column_stack([np.bincount(f.ravel(), weights=c.repeat(3), minlength=len(X)) for c in nn.T]); return X, f, unit(N)
LOW = [-66, -59, -40, 0, 45, 85, 118, 145, 172, 198, 224, 250, 275, 300, 325, 350, 375, 400, 425, 450, 475, 499, 520, 538, 552, 563, 569]
if __name__ == '__main__':
    v, f, n = loft(LOW, 18); g = Glb.__new__(Glb); g.B = bytearray(); g.d = dict(asset=dict(version='2.0', generator='OpenYAMM / numpy'), buffers=[{}], accessors=[], bufferViews=[], scenes=[dict(nodes=[0])], scene=0, nodes=[dict(name='Sword', mesh=0)], materials=[dict(name='Club_A', pbrMetallicRoughness=dict(baseColorFactor=[*((np.frombuffer(bytes.fromhex(PAL['club']), 'u1') / 255.) ** 2.2).tolist(), 1], metallicFactor=0, roughnessFactor=.84))], meshes=[])
    g.d['meshes'] = [dict(name='Sword', primitives=[dict(attributes=dict(POSITION=g.add(v / 1000, 'VEC3', mm=True), NORMAL=g.add(n, 'VEC3')), indices=g.add(f.ravel(), 'SCALAR', 5123), material=0)])]; g.write(P / 'export/mm7_m302_club_c.glb'); print('club', len(f), 'triangles', v.min(0).round(), v.max(0).round())
    x, h, _ = loft(np.linspace(-66, 569, 840), 520, True); np.savez(W / 'club_high.npz', v=x.astype('f'), f=h.astype('i')); print('detailed club', len(h))
