"""Broad light and shade of the skin as on the sprite (panel 2, S3): pale light on the ridges of the muscles, deep warm shade in the grooves and on the undersides, both soft and following the form; and a fine irregular grain.
light(v, f) -> per vertex of the skin -1 (deepest groove) .. +1 (highest ridge); it is measured against the surroundings, so that a thin finger is not lighter than a thigh. grain(p) -> about -1..1, clumps of 3 to 6 mm, no round spots. brow(p) -> 0..1 the crease under the outer brow."""
import numpy as np
from geo import edges, smooth, vnorm
from zones import noise, ss
def light(v, f):
    e = edges(f); n = vnorm(v, f); h = ss(1.43, 1.50, v[:, 2]); o = 0
    for it, wide, wb, wh in ((40, 600, .45, .75), (260, 2600, .85, .45)):      # the single bulge, and the whole muscle
        c = ((v - smooth(v, e, it, .6)) * n).sum(1) * 1e3; c = c - smooth(c[:, None], e, wide, .6)[:, 0]; s = np.sqrt(smooth((c * c)[:, None], e, wide, .6)[:, 0]); s = np.maximum(s, np.percentile(s, 30)); o = o + np.clip(c / s, -2.2, 2.2) * (wb + (wh - wb) * h)
    o = smooth(o[:, None], e, 25, .6)[:, 0]; up = n[:, 2]; ax, z = np.abs(v[:, 0]), v[:, 2]; front = ss(.15, .75, -n[:, 1])
    o = o + .95 * front * np.exp(-((ax - .088) / .062) ** 2 - ((z - 1.288) / .064) ** 2)      # the breast muscles are the lightest red of the sprite
    be = front * ss(.16, .11, ax) * ss(.93, .98, z) * ss(1.19, 1.15, z); o = np.where(o < 0, o * (1 - .6 * be), o)      # no dark patches beside the belly
    lg = (z < .92) * (ax < .30) * ss(.10, .20, z); o = o + .45 * lg * (np.abs(n[:, 1]) - .55); o = o + .55 * up * (1 - .4 * h) - .35 * ss(.35, .95, -up); return np.tanh((o - np.median(o)) * .95)
def grain(p):
    """threads and clumps: two fields of different size folded into each other, so that no dot is round"""
    a, b, c = noise(p, .8), noise(p + 7.3, 1.45), noise(p * [1, 1, .6] + 3.1, 1.05); return np.clip(.55 * a + .45 * b + .55 * (.8 - 1.6 * np.abs(c)), -2., 2.) / 1.05
def brow(p):
    ax = np.abs(p[:, 0]); z0 = np.interp(ax, [.030, .042, .055, .066, .076], [1.5740, 1.5775, 1.5800, 1.5770, 1.5700]); return np.exp(-((p[:, 2] - z0) / .0030) ** 2) * ss(.030, .046, ax) * ss(.078, .066, ax) * (p[:, 1] < .0)
def lay(SAVE, sk, B, T, L):
    """light, shade, grain, brow crease and the uneven ear ridge as a factor on the colour; the middle tone of the skin stays as it was. Light turns paler, shade warmer and fuller"""
    F, W = {}, {}
    for w, D in SAVE.items():
        a = D['mat'] == D['mn'].index('skin'); p, b, pa = D['pos'][a], B[w], D['mask'][..., 2][a]; fa = D['fam'][a]; ar = fa == 'TailArrow'; b = b * np.where(ar, 0, np.where(np.char.startswith(fa.astype(str), 'Tail'), ss(1.055, .985, p[:, 1]), 1)); k = 1 - .55 * pa; er = (D['fam'][a] == 'Head') * ss(.094, .104, np.abs(p[:, 0]))
        m = 1 + k * np.where(b > 0, T['light'], T['shade']) * b * (1 - .5 * er); m *= 1 + .28 * (D['fam'][a] == 'Torso') * (D['nor'][a][:, 1] < 0) * np.exp(-((np.abs(p[:, 0]) - .082) / .027) ** 2 - ((p[:, 2] - 1.056) / .030) ** 2); m *= 1 - T['brow'] * (D['fam'][a] == 'Head') * brow(p); m *= 1 + T['ear'] * er * noise(p, 9)
        m *= 1 + T['ridge'] * ar * np.exp(-(p[:, 0] / .0045) ** 2) * ss(1.055, 1.10, p[:, 1]) * ss(1.300, 1.25, p[:, 1]);      # the arrow of the tail is one quiet colour with a narrow light on its ridge
        tl_ = np.char.startswith(fa.astype(str), 'Tail'); q_ = np.where(ar, .78 + .22 * ss(1.05, 1.11, p[:, 1]), .60 * ss(.985, 1.055, p[:, 1])) * tl_; m *= 1 - (1 - T['arrow']) * q_      # as quiet as on the sprite, led softly into the shaft
        F[w] = (a, m, b, k); W[w] = 1 / D['px'][a] ** 2 * D['own0'][a]
    x = np.concatenate([F[w][1] for w in F]); y = np.concatenate([W[w] for w in F]); o = np.argsort(x); med = x[o][np.searchsorted(np.cumsum(y[o]), y.sum() / 2)]; print('broad: factor middle', round(float(med), 3), 'p5 p95', np.percentile(x / med, [5, 95]).round(2))
    for w, D in SAVE.items():
        a, m, b, k = F[w]; c = D['col'][a] * (m / med)[:, None]; l = (c @ L)[:, None]; D['col'][a] = l + (c - l) * (1 - T['pale'] * k * np.clip(b, 0, 1) + T['full'] * k * np.clip(-b, 0, 1))[:, None]
def lay_grain(SAVE, T):
    """the grain lies over everything, the skin round the horns too"""
    for D in SAVE.values():
        a = D['mat'] == D['mn'].index('skin'); p = D['pos'][a]; k = 1 - .5 * D['mask'][..., 2][a]; g = grain(p); D['col'][a] *= (1 + T['grain'] * k * (g - g.mean()))[:, None]
