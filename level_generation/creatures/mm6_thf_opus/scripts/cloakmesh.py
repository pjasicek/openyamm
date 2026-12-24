"""Cloak and hood as meshes of any fineness, both read from the same settled sheets (work/drape.npz, work/hood.npz) through their pattern coordinates."""
import numpy as np
from clothlib import CUT, DV, NU, NV, P, W, WV, hem
from hoodlib import *
V0 = .57                                                   # above: a closed mantle; below: open in front
# the worn hem: the long waves are in clothlib.hem(); here two real tears (place on the hem, half width, depth, how much lower the second lip hangs) and the nodes that carry the waves
TEARS = [(.310, .016, .105, .012), (.795, .012, .070, -.010)]
_g = [t + .004 * np.sin(37 * t) for t in np.linspace(0, 1, 29)[1:-1] if all(abs(t - c) > .030 for c, *_ in TEARS)]
_h = sorted([(0., 0.), (1., 0.)] + [(t, 0.) for t in _g] + [q for c, w, d, l in TEARS for q in ((c - w, l / 2), (c + .15 * w, -d), (c + w, -l / 2))]); NODES, TAT = np.array(_h).T
def frays(t):                                              # only the detailed cloak: loose threads and nicks of uneven size, more of them beside the tears
    r = np.random.default_rng(5); o = .003 * np.sin(2 * np.pi * 7 * t + 2 * np.sin(23 * t)) * np.sin(2 * np.pi * 3.3 * t + 1); near = lambda x: max(np.exp(-((x - c) / .035) ** 2) for c, *_ in TEARS); x = 0
    while x < 1:
        n = near(x); w = r.uniform(.0012, .0045); d = r.uniform(.001, .005 + .009 * n) * (r.random() < .45 + .4 * n); o -= d * np.clip(1 - np.abs(t - x) / w, 0, 1); x += w * r.uniform(1.1, 5.5 - 3 * n)
    return o
# ------------------------------------------------------------ folds of the detailed cloak, drawn on the pattern
def _lines():
    """(points (u, v), half width m, height m). u counts from the middle of the chest over his left side, v is the length below the collar."""
    L = [([(.022, .015), (.034, .12), (.046, .27)], .011, -.0065), ([(.022, .015), (.052, .10), (.090, .20)], .013, .0045), ([(-.020, .020), (-.050, .10), (-.075, .24)], .012, -.0050), ([(-.012, .03), (-.022, .16), (-.018, .30)], .014, .0035)]      # from the throat down the chest
    L += [([(-.115, .150), (-.050, .262), (.012, .300), (.075, .262), (.120, .165)], .016, .0055), ([(-.095, .095), (-.040, .170), (.010, .192), (.060, .160)], .013, .0040), ([(-.130, .235), (-.070, .330), (-.020, .352)], .014, .0045), ([(.030, .345), (.075, .335), (.135, .245)], .015, .0050)]      # sagging between the shoulders
    r = np.random.default_rng(41)
    for s, u0 in ((1, .25), (-1, .75)):                    # over the shoulder into the sleeve side, and short ones where the cloth lies in the bent arm
        for k in range(8): du = (k - 3.5) * .034 + r.uniform(-.008, .008); v0 = .045 + r.uniform(0, .05); v1 = r.uniform(.30, .56); L.append(([(u0 + .45 * du, v0), (u0 + .85 * du + r.uniform(-.006, .006), .5 * (v0 + v1)), (u0 + 1.25 * du + r.uniform(-.012, .012), v1)], r.uniform(.010, .018), r.choice([-1, 1], p=[.4, .6]) * r.uniform(.0030, .0062)))
        for k in range(7): u = u0 - s * r.uniform(-.045, .085); v = r.uniform(.34, .60); a = s * r.uniform(.015, .050); L.append(([(u - a, v - r.uniform(.03, .07)), (u, v), (u + a * .8, v + r.uniform(-.02, .05))], r.uniform(.007, .012), r.choice([-1, 1]) * r.uniform(.0025, .0050)))
    for k in range(6): u = .5 + (k - 2.5) * .042 + r.uniform(-.012, .012); L.append(([(.5 + (u - .5) * .7, .02), (u, .16), (.5 + (u - .5) * 1.5, r.uniform(.30, .55))], r.uniform(.012, .019), r.choice([-1, 1]) * r.uniform(.003, .0055)))      # from the nape
    L += [([(.335, .165), (.43, .30), (.53, .335), (.62, .27), (.67, .17)], .020, .0060), ([(.37, .27), (.46, .42), (.56, .44)], .020, .0045)]
    for k in range(17): u = .205 + (k + r.uniform(-.38, .38)) * .037; v0 = r.uniform(.55, .95); v1 = r.uniform(1.12, 1.42); L.append(([(u, v0), (u + r.uniform(-.010, .010), .5 * (v0 + v1)), (u + r.uniform(-.022, .022), v1)], r.uniform(.016, .034), r.choice([-1, 1], p=[.45, .55]) * r.uniform(.0040, .0085)))      # the long hanging ones
    return L
def folds(UV):
    """Height in metres along the outer normal: soft rolls with a shallow trough on one side, fading at both ends."""
    u, v = UV.T; o = np.zeros(len(u)); wv = np.interp(v, WV[:, 0], WV[:, 1])
    for n, (pts, w, amp) in enumerate(_lines()):
        c = cr(np.array(pts), np.linspace(0, 1, 220)); du = (u[:, None] - c[:, 0] + .5) % 1 - .5; x, y = du * wv[:, None], v[:, None] - c[:, 1]; d2 = x * x + y * y; i = d2.argmin(1); d = np.sqrt(d2[np.arange(len(u)), i]); t = np.gradient(c, axis=0); sg = np.sign(x[np.arange(len(u)), i] * t[i, 1] - y[np.arange(len(u)), i] * t[i, 0] * wv); f = np.sin(np.pi * np.clip((i + 9) / 237, 0, 1)) ** .7
        ww = w * (.75 + .6 * i / 219); o += amp * f * (np.exp(-(d / ww) ** 2) - .55 * np.exp(-((d - 1.8 * ww) / (1.05 * ww)) ** 2) * (sg * (1 if n % 3 else -1) > 0))
    a = 2 * np.pi * u; return o * 1.35 * ss(.015, .085, v) + .0007 * np.sin(9 * a + 31 * v + 2 * np.sin(17 * v)) * np.sin(23 * v + 5 * np.sin(3 * a)) * np.clip(v / .1, 0, 1)
def _inv(s, v): c = CUT[s]; return np.interp(v, c[:, 1], c[:, 0])
def _vcut(u): s = np.where(np.asarray(u) >= 0, 1, -1); a = np.abs(u); return np.where(s > 0, np.interp(a, CUT[1][:8, 0], CUT[1][:8, 1]), np.interp(a, CUT[-1][:8, 0], CUT[-1][:8, 1]))
def smooth_sheet(X, ix, top=26, it=10):
    """The first rows under the collar are pressed together in the solver; a slight smoothing round the neck takes the crimps out."""
    G = np.full((NU, NV + 1, 3), np.nan); m = ix >= 0; G[m] = X[..., ix[m], :] if X.ndim == 2 else np.nan
    for k in range(it):
        w = np.clip(1.25 - np.arange(top) / top, 0, 1)[None, :, None] * .8; H = G[:, :top]; H = H * (1 - w) + w * (np.roll(H, 2, 0) + np.roll(H, 1, 0) * 2 + H * 2 + np.roll(H, -1, 0) * 2 + np.roll(H, -2, 0)) / 8; G[:, :top] = np.where(np.isnan(H), G[:, :top], H)
    return G
def weights(ix, u, v):
    """Four particles and weights for each pattern point."""
    u = np.asarray(u) % 1; a = u * NU; b = np.clip(np.asarray(v) / DV, 0, NV - 1e-6); i, j = np.floor(a).astype(int) % NU, np.floor(b).astype(int); fa, fb = a - np.floor(a), b - j; I = np.stack([ix[i, j], ix[(i + 1) % NU, j], ix[(i + 1) % NU, j + 1], ix[i, j + 1]], -1); w = np.stack([(1 - fa) * (1 - fb), fa * (1 - fb), fa * fb, (1 - fa) * fb], -1)
    w = np.where(I < 0, 0, w); assert (w.sum(-1) > .2).all(), ('point outside the sheet', np.argwhere(w.sum(-1) <= .2)[:5], u[w.sum(-1) <= .2][:5], np.asarray(v)[w.sum(-1) <= .2][:5]); return np.maximum(I, 0), w / w.sum(-1, keepdims=True)
def pattern(front, rowsA, rowsB, sub=1):
    """Pattern points and quads. front: columns across the chest; rowsA: fractions of the mantle's length; rowsB: fractions from the elbows to the hem; sub: pieces between two nodes of the hem."""
    uL, uR = _inv(1, V0), -_inv(-1, V0); nd = np.unique(np.concatenate([np.linspace(a, b, sub, endpoint=False) for a, b in zip(NODES[:-1], NODES[1:])] + [[1.]])); f = np.linspace(uR, uL, front + 1); lin = np.linspace(0, 1, len(nd)); t0 = nd * .55 + lin * .45; back = uL + t0 * (1 + uR - uL); cols = np.r_[f, back[1:-1]]; UV = []; F = []; nA = len(cols); RA, RB = len(rowsA), len(rowsB)
    vb = np.where(np.arange(nA) <= front, np.minimum(_vcut(cols), V0), V0)
    for r in rowsA: UV += [(c, .012 + (b - .012) * r) for c, b in zip(cols, vb)]
    for r in range(RA - 1):
        for c in range(nA): d = (c + 1) % nA; F.append((r * nA + c, r * nA + d, (r + 1) * nA + d, (r + 1) * nA + c))
    base = (RA - 1) * nA; prev = [base + front + k for k in range(len(nd) - 1)] + [base]; tat = np.interp(nd, NODES, TAT) + (0 if sub == 1 else frays(nd))
    for r in rowsB[1:]:
        tt = t0 * (1 - r) + nd * r; row = []
        for k, t in enumerate(tt):
            v = V0 + r * (1.38 - V0); a, b = _inv(1, v), 1 - _inv(-1, v); u = a + t * (b - a); vv = V0 + r * (hem(u) + tat[k] * r ** 2 - V0); row.append(len(UV)); UV.append((u, vv))
        F += [(prev[k], prev[k + 1], row[k + 1], row[k]) for k in range(len(row) - 1)]; prev = row
    return np.array(UV), np.array(F), dict(nA=nA, front=front, RA=RA, quadsA=(RA - 1) * nA)
def hood_at(H, p, q):
    """Bilinear in the hood's sheet; p rows, q columns -> (len(p), len(q)) points and particle weights."""
    ps, qs, idx = H['ps'], H['qs'], H['idx']; i = np.clip(np.searchsorted(ps, p, 'right') - 1, 0, len(ps) - 2); j = np.clip(np.searchsorted(qs, q, 'right') - 1, 0, len(qs) - 2); a = ((p - ps[i]) / (ps[i + 1] - ps[i]))[:, None, None]; b = ((q - qs[j]) / (qs[j + 1] - qs[j]))[None, :, None]; x = lambda di, dj: H['x'][idx[np.ix_(i + di, j + dj)]]; return (x(0, 0) * (1 - b) + x(0, 1) * b) * (1 - a) + (x(1, 0) * (1 - b) + x(1, 1) * b) * a
