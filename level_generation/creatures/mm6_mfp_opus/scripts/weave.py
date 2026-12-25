"""The woven pattern of the sari as a function of the cloth's own coordinates (metres along and across), for previews now and the painter later:
pairs of columns of gold discs with a pale centre on violet, dark diamonds between them, orange-red bands with white dots left and right."""
import numpy as np, math
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
VIO, DARK, GOLD_, RIM, PALE, RED, WHITE = (np.array(c, float) for c in ((.745, .23, .475), (.49, .115, .33), (.94, .61, .12), (.77, .38, .06), (.98, .84, .54), (.865, .325, .115), (.97, .88, .76)))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
CELL, BAND, PER = .053, .036, .143                                     # disc spacing, width of a dotted band, repeat of the columns
def mix(c, d, w): return c * (1 - w[:, None]) + d * w[:, None]
def disc_(c, x, y, r, e=.0008):
    q = np.hypot(x, y); a = np.arctan2(y, x); c = mix(c, GOLD_, ss(r + e, r - e, q)); c = mix(c, RIM, ss(e, 0, np.abs(q - r * .62)) * .7 + 0 * q); c = mix(c, RIM, .6 * ss(.35, .0, np.abs((a / (math.pi / 4)) % 1 - .5)) * ss(r * .66, r * .70, q) * ss(r * .98, r * .92, q)); c = mix(c, PALE, ss(r * .40 + e, r * .40 - e, q)); return mix(c, GOLD_ * .92, ss(r * .15 + e, r * .15 - e, q))      # pale ring round a gold eye
def field(s, h, wide=PER, cell=CELL):
    """s across the columns (m), h along them (m)"""
    s, h = s + .0007 * np.sin(h * 97 + 1.7 * np.sin(s * 41)), h + .0008 * np.sin(s * 83 + 2.1 * np.sin(h * 37 + 1))      # printed by hand: no disc quite like the next
    c = np.repeat(VIO[None], len(s), 0); x = np.mod(s, wide); nb = wide - BAND; k = np.clip(np.floor(x / (nb / 2)), 0, 1); cx = x - (k + .5) * nb / 2; cy = np.mod(h, cell) - cell / 2; q = np.abs(x - nb / 2) + np.abs(np.mod(h + cell / 2, cell) - cell / 2); c = mix(c, DARK, ss(.0105, .0090, q)); c = disc_(c, cx, cy, min(nb / 4, cell / 2) * .93); return dotted(c, x - nb - BAND / 2)
def dotted(c, d, w=BAND):
    """d: distance from the middle of a band"""
    return c, d, w
def pattern(s, h):
    c, d, w = field(s, h); b = np.abs(d); c = mix(c, RED, ss(w * .36, w * .36 - .0008, b)); c = mix(c, VIO * .8, ss(.0008, 0, np.abs(b - w * .40)) * .5); return dots(c, b - w * .27, h, .0030)
def dots(c, d, h, r, step=.0088): return mix(c, WHITE, ss(r + .0005, r - .0005, np.maximum(np.abs(d), np.abs(np.mod(h, step) - step / 2))) * 1.)
def strip(s, v, half):
    """sash: discs drawn long down the middle, a dotted orange-red border on both sides. s along (m), v -1..1, half width (m)"""
    c = np.repeat(VIO[None], len(s), 0); y = v * half; cell = .060; x = np.mod(s, cell) - cell / 2; q = np.abs(np.mod(s + cell / 2, cell) - cell / 2) + np.abs(np.abs(y) - half * .55) * 1.6; c = mix(c, DARK, ss(.011, .009, q)); c = disc_(c, x * .66, y * .0190 / np.maximum(half - .0125, .010), .0190); b = half - np.abs(y); c = mix(c, RED, ss(.0135, .0127, b)); return dots(c, b - .0070, s, .0024, .0075)
SHADE = .32      # how dark the pattern gets in the folds
TINT = np.array([.62, 1.12, 1.05])      # the shadow is red-brown: green and blue sink first; a grey shadow turns the gold olive in the game
shaded = lambda c, k: c * np.clip(1 - np.asarray(k)[:, None] * TINT, 0, 1)
_M = {}
def coords():
    """dense samples of the three cloths with their coordinates"""
    if _M: return _M
    import sari as SA
    u = np.linspace(0, SA.UE, 420); t = np.linspace(0, 1, 330); U, T = np.meshgrid(u, t, indexing='ij'); Z = SA.hem(U) + (SA.ZT - SA.hem(U)) * T; g = SA.sfold(U, Z); g = g - gaussian_filter(g, (9, 14), mode='nearest'); _M['fold'] = (u, t, g); _M['Skirt'] = (cKDTree(SA.skirt(U, Z).reshape(-1, 3)), np.stack([U.ravel() * .137, Z.ravel(), g.ravel()], 1))
    a = np.linspace(0, SA.TW, 420); b = np.linspace(0, 1, 60); A, B = np.meshgrid(a, b, indexing='ij'); _M['Waistband'] = (cKDTree(SA.band(A, B).reshape(-1, 3)), np.stack([A.ravel() * .135, B.ravel()], 1))
    u = np.linspace(0, 1, 900, endpoint=False); v = np.linspace(-1, 1, 90); A, B = np.meshgrid(u, v, indexing='ij'); hw = np.interp(A, np.linspace(0, 1, SA.NU + 1), np.r_[np.linalg.norm(np.diff(SA.SX, axis=1), axis=2).sum(1), 0][:SA.NU + 1] if 0 else np.append(np.linalg.norm(np.diff(SA.SX, axis=1), axis=2).sum(1) / 2, np.linalg.norm(np.diff(SA.SX[0], axis=0), axis=1).sum() / 2)); _M['Sash'] = (cKDTree(SA.sash(A, B).reshape(-1, 3)), np.stack([A.ravel() * SA.SLEN, B.ravel(), hw.ravel(), SA.pleat(A, B).ravel()], 1)); return _M
def wound(p):
    """place in the waistband (angle x .135 m, fold number + place in the fold, both exact): the folds lie so close that the nearest point of the cloth jumps between them"""
    import sari as SA
    z = p[:, 2]; a = np.arctan2(p[:, 0], SA.yc(z) - p[:, 1]); t = (z - SA.BZ0 + .013 * np.exp(-(SA.wrap_(a + 1.5) / .9) ** 2) - .002 * np.sin(2 * a + 1)) / (SA.BZ1 - SA.BZ0); l = np.stack([np.broadcast_to(SA.lay(a, i), a.shape) for i in range(3)], 1); i = np.clip((t[:, None] >= l).sum(1) - 1, 0, 2); return np.c_[np.mod(a, 2 * math.pi) * .135, (i + np.clip((t - np.take_along_axis(l, i[:, None], 1)[:, 0]) * 3, 0, .999)) / 3]
def at(name, p):
    if name == 'Waistband': return wound(p)
    T, X = coords()[name]; d, i = T.query(p, k=4); w = 1 / np.maximum(d, 1e-5) ** 2; w /= w.sum(1)[:, None]; return (X[i] * w[..., None]).sum(1) if name != 'Sash' else (lambda q: np.c_[np.where(np.ptp(q[..., 0], axis=1) > .5, q[:, 0, 0], (q[..., 0] * w).sum(1)), (q[..., 1:] * w[..., None]).sum(1)])(X[i])
def skirt_net(P):
    """vertices of the skirt of the game mesh and of its lining with their exact place in the cloth (as low.py laid them): two layers lie so close that the nearest point of the cloth is not always the right one"""
    import sari as SA
    q = [0.]; [q.extend((c, c + st)) for c, st, *_ in SA.PLEAT]; Q = np.array(q + [6.24, 6.52, 6.95, 7.43]); T = np.array([0, .11, .24, .37, .50, .62, .73, .83, .92, 1.]); H = SA.hem(Q); Z = H[:, None] + (SA.ZT - H)[:, None] * T[None]; U = np.where(Q[:, None] < 2.1, SA.along(Q[:, None], Z), Q[:, None]); o = (SA.skirt(U, Z, .0010).reshape(-1, 3), np.c_[U.ravel(), Z.ravel()])
    lz = lambda z: np.where(Q < 2.1, SA.along(Q, z), Q); rows = [(Q, H, .0010), (Q, H + .0020, -.0045), (lz(.44), 0 * Q + .44, -.0110), (lz(.60), 0 * Q + .60, -.014), (lz(.74), 0 * Q + .74, -.014)]; return dict(outer=o, lining=(np.concatenate([SA.skirt(*r) for r in rows]), np.concatenate([np.c_[r[0], r[1]] for r in rows])))
def folded(uz):
    """(u, z) of the skirt -> metres round, height, relief of the fold there"""
    import sari as SA; from scipy.interpolate import RegularGridInterpolator
    coords(); u, t, g = _M['fold']; h = SA.hem(uz[:, 0]); return np.c_[uz[:, 0] * .137, uz[:, 1], RegularGridInterpolator((u, t), g)(np.c_[np.clip(uz[:, 0], u[0], u[-1]), np.clip((uz[:, 1] - h) / (SA.ZT - h), 0, 1)])]
def paint(p, kinds, c, skirt=None):
    b = np.array([k.split('.')[0] for k in np.unique(kinds)]); c = np.array(c, float)
    for full in np.unique(kinds):
        n = full.split('.')[0]
        if n not in ('Skirt', 'Waistband', 'Sash') or full.endswith('lining'): continue
        i = np.flatnonzero(kinds == full); q = skirt if n == 'Skirt' and skirt is not None else at(n, p[i])
        if n == 'Skirt':
            import sari as SA; k = pattern(q[:, 0] - .0165 + .034, q[:, 1]); e = q[:, 0]; k = mix(k, RED, ss(.0145, .0137, e)); k = dots(k, e - .0072, q[:, 1], .0030); c[i] = shaded(k, SHADE * (1 - ss(-.0028, .0026, q[:, 2])))      # the shade the folds will get from the baked detail
        elif n == 'Waistband': k = np.repeat(VIO[None], len(i), 0); y = q[:, 1] * 3; fl = np.floor(np.clip(y, 0, 2.999)); y = y - fl; x = np.mod(q[:, 0] + fl * .031, .062) - .031; k = disc_(k, x * .42, (y - .55) * .020, .0088); k = mix(k, RED, ss(.24, .20, y)); c[i] = dots(k, (y - .12) * .020, q[:, 0], .0012, .0070)      # folded lengthwise: long narrow discs, a red edge on every fold
        else: c[i] = shaded(strip(q[:, 0], q[:, 1], q[:, 2]), SHADE * (1 - ss(.0004, .0055, q[:, 3])))
    return c
