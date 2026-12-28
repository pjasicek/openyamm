"""touch.py: last touches on the finished skin (called by sculpt.py): wide straight mouth with a dark gap, larger eyes. Alone: `touch.py` tries it on work/tmp/skin1.npy and writes work/tmp/touch.png"""
from brush import *
def touch(C):
    G = C.grab
    # mouth: corners out and back (sprite: three quarters of the face wide), a little up, gap open
    G((4.0, -14.6, 145.4), (1.7, 2.6, 1.5), (1.25, .75, .30)); G((2.2, -16, 145.4), (1.5, 2.6, 1.4), (.45, .10, .0))
    for x in (0, 1.6, 3.2, 4.8): k = (1, 1, .9, .55)[int(x / 1.6)]; b = x > 0; G((x, -16.6 + .07 * x * x, 146.5), (1.15, 2.4, .62), (0, .05, .52 * k), both=b); G((x, -16.2 + .07 * x * x, 144.5), (1.15, 2.4, .62), (0, .10, -.54 * k), both=b)
    G((0, -17, 140.4), (4.2, 4.2, 2.6), (0, .0, .60), both=False)      # chin a little shorter
    # thin lips, a grin instead of a pout: lower lip back and flat, the crease under it filled, gap wider, corners a little up
    for x in (0, 1.7, 3.4): b = x > 0; y = -16.9 + .07 * x * x; G((x, y, 144.9), (1.4, 1.6, .75), (0, .34, -.05), both=b); G((x, y + .5, 143.5), (1.6, 2.2, .8), (0, -.52 + .05 * x, .0), both=b); G((x, y + .5, 142.4), (1.6, 2.2, 1.), (0, -.05, .0), both=b); G((x, y, 144.6), (1.25, 2.4, .5), (0, .10, -.30), both=b); G((x, y, 147.0), (1.25, 2.4, .5), (0, .05, .22), both=b)
    G((5.3, -13.6, 145.2), (1.5, 2.6, 1.5), (.10, .1, .62)); G((5.6, -13.4, 143.4), (1.6, 2.4, 1.3), (0, .15, .45))
    # the skin between lower lip and chin runs straight: no roll under the lip
    v = C.v * 100; n = vnorm(C.v, C.f); ax = np.abs(v[:, 0]); top = np.interp(ax, [0, 2, 3.5, 5, 6], [-16.75, -16.45, -16.0, -14.9, -13.9]); bot = np.interp(ax, [0, 2, 3.5, 5, 6], [-18.0, -17.3, -15.6, -13.2, -12.4]); zt, zb = 145.5, 143.5 + .05 * ax
    u = np.clip((zt - v[:, 2]) / (zt - zb), 0, 1); line = top + (bot - top) * u + .30 * np.sin(np.pi * u); k = (n[:, 1] < .15) & (v[:, 1] < -10) & (v[:, 1] - line < 3.0) & (ax < 6) & (v[:, 2] > 143) & (v[:, 2] < 145.75); w = k * ss(145.8, 145.35, v[:, 2]) * ss(143.0, 143.7, v[:, 2]) * ss(6, 4.6, ax); C.v[:, 1] += (np.minimum(line, v[:, 1]) - v[:, 1]) * w / 100; C.calm((0, -17.4, 143.8), (3.0, 3, 1.6), 150, both=False); C.calm((2.6, -16.4, 143.8), (2.8, 3, 1.6), 150); C.calm((4.9, -13.4, 143.7), (2.4, 3.4, 1.9), 150)
    # eyes: wider, a little higher at the outer corner
    G((5.5, -14.6, 157.1), (.8, 1.6, .7), (.26, .04, .14)); G((2.35, -15.6, 156.3), (.6, 1.4, .6), (-.16, 0, -.10)); G((3.9, -15.6, 157.6), (1.2, 1.4, .45), (0, 0, .14)); G((3.9, -15.6, 155.9), (1.2, 1.4, .45), (0, 0, -.10)); C.refresh()
if __name__ == '__main__':
    d = np.load(P / 'work/skin0.npz'); bn = [str(x) for x in d['bn']]; J = dict(zip(bn, d['J'])); v0 = np.load(P / 'work/tmp/skin1.npy'); C = Clay(v0, d['f'], J, None); touch(C); np.save(P / 'work/tmp/touched.npy', C.v); f = d['f']; k = (v0[f][:, :, 2].min(1) > 1.38) & (np.abs(v0[f][:, 0, 0]) < .14); c = np.full((k.sum(), 3), .5); sheet([view(x, f[k], c, a, 0, (0, -.15, 1.51), .22, 760, persp=1.) for x in (v0, C.v) for a in (0, 35, 90)], 3, P / 'work/tmp/touch.png')
