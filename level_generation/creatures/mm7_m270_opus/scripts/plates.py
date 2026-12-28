"""Breastplate: what the bitmap shows on the steel, placed by measure on the body (x to his left, z up, metres): two broad lights on the breast, a middle line, soft muscle planes on the belly, cooler flanks, few large rust spots."""
import numpy as np
g = lambda a, c, w: np.exp(-((a - c) / w) ** 2); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); L = np.array([.2126, .7152, .0722])
def planes(part, p):
    """light (+) and shadow (-) of the drawn muscles"""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; f = np.where(part == 'Plate.front', 1., 0); b = np.where(part == 'Plate.back', 1., 0); run = 1 - ss(-.045, .040, y); t2 = (part == 'Tier.two') * run; t3 = (part == 'Tier.three') * run; mid = f + b + t2 + t3; all_ = np.maximum(f + b, np.char.startswith(part.astype(str), 'Tier.'))          # front planes run out round the flank, no edge at y = 0
    m = f * (1.0 * g(x, .052, .030) * g(z, 1.272, .042) - .55 * g(z, 1.196 + .25 * np.maximum(x - .05, 0), .016) * (1 - ss(.075, .125, x)) - .25 * g(x, .012, .014) * g(z, 1.29, .05)) + t2 * (.65 * g(x, .040, .024) * g(z, 1.105, .026) - .35 * g(z, 1.062, .010)) + t3 * (.60 * g(x, .034, .022) * g(z, .996, .024)) + b * (.75 * g(x, .050, .026) * g(z, 1.26, .070) - .35 * g(x, .088, .018) * g(z, 1.22, .06))
    return m - .30 * all_ * ss(.085, .150, x), mid * (-1.0 * g(x, 0, .0032) + .35 * g(x, .0085, .0035))
def steel(c, part, p, T): m, line = planes(part, p); l = c @ L; k = 1 + T['planes'] * m + T['line'] * line; cool = np.clip(-m, 0, 1)[:, None] * T['cool']; return np.clip(c * np.maximum(k, .25)[:, None], 0, 1) * (1 - cool + cool * np.array([.90, .91, 1.12]))
def vnoise(p, size, seed):
    """smooth value noise -1..1 on a random lattice"""
    q = p / size; i0 = np.floor(q).astype(int); t = q - i0; t = t * t * (3 - 2 * t); lo = i0.min(0); R = np.random.default_rng(seed).uniform(-1, 1, i0.max(0) - lo + 2); i = i0 - lo; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + R[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * np.prod([t[:, d] if e else 1 - t[:, d] for d, e in enumerate((a, b, c))], 0)
    return r
def wob(p, s, k): return .6 * vnoise(p, s * 1.6, k + 100) + .3 * vnoise(p, s * .8, k + 200) + .2 * vnoise(p, s * .4, k + 300)
def rust_spots(col, orm, pn, pos, m, T):
    for i, (n, x, z, r) in enumerate(T['rust']):
        a = m & (pn == n); p = pos[a]; front = p[:, 1] < 0 if n != 'Plate.back' else p[:, 1] > 0; d = np.hypot(p[:, 0] - x, (p[:, 2] - z) * .85) / r + .75 * wob(p, .0060, i) + .30 * wob(p, .0022, i + 9); w = (1 - ss(.55, 1.10, d)) * front * T['rust_strength']; ring = g(d, .80, .16) * front * .35
        c = col[a]; l = np.clip(c @ L, .25, .8)[:, None]; rust = np.array(T['rust_colour']) / 255 * (.72 + .5 * l + .22 * wob(p, .0032, i + 3)[:, None]); col[a] = np.clip(c * (1 - w[:, None]) * (1 - ring[:, None] * (1 - w[:, None])) + rust * w[:, None], 0, 1); o = orm[a]; o[:, 0] *= 1 - .85 * w; o[:, 1] = o[:, 1] * (1 - w) + .88 * w; o[:, 2] *= 1 - .95 * w; orm[a] = o
    return col, orm
