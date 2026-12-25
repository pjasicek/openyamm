"""Step 1f: the knife (outline read off the side master) and its place in the waistband. Own axes: x to the point, y to the cutting edge, z across the flat; the origin is the middle of the grip.
Detailed and game mesh from the same sections -> work/knife.npz (parts Blade, Ferrule, Grip, Pommel; low ones Low.*), work/knife_place.npz (R, p in the rest pose)."""
from geo import *
MM = .000399; O = np.array([263., 578.]); STEEL, BRASS, WOOD, PALE = (.62, .63, .65), (.78, .62, .28), (.36, .20, .12), (.90, .86, .74); TW = 2 * math.pi
_ax = un(np.array([262., 455.]) - np.array([272., 700.])); _ay = np.array([-_ax[1], _ax[0]]); _ay = _ay if _ay[0] > 0 else -_ay
def loc2(q): q = (np.asarray(q, float) - O) * MM; return np.stack([q @ _ax, q @ _ay], -1)
_K = lambda *q: np.array([(x, 466 - (466 - y) * 1.10) for x, y in q], float)      # the blade: short, curved, broadest before the point, as in the bitmaps
SP = _K((196, 128), (212, 158), (225, 198), (233, 248), (237, 300), (239, 350), (239, 400), (238, 466)); ED = _K((196, 128), (238, 146), (278, 178), (306, 222), (318, 272), (313, 324), (298, 374), (285, 420), (281, 466)); RI = _K((196, 128), (222, 152), (252, 186), (279, 230), (291, 276), (288, 326), (278, 374), (270, 420), (269, 466))
CEN = np.array([(262, 455), (257, 500), (258, 550), (262, 600), (268, 650), (275, 692)]); HWD = np.array([25, 28, 29, 30.5, 30, 24.])          # middle line and half width of the handle
def blade(n, fine):
    s = np.linspace(0, 1, n) ** (1. if fine else .92); a, r, e = (spline(q, 0, s) for q in (SP, RI, ED)); a, r, e = loc2(a), loc2(r), loc2(e); t = .0021 * np.clip(s / .10, .12, 1) ** .7; z = lambda q, h: np.c_[q, h]; rows = [z(a, -t * .85), z(a, t * .85), z(r, t), z(e, .00015 + 0 * t), z(e, -.00015 - 0 * t), z(r, -t)]
    if not fine: rows = [rows[0], rows[1], rows[2], z(e, 0 * t), rows[5]]
    G = np.array(rows).transpose(1, 0, 2); v, f = grid(G, cap0=False, cap1=True); return v, outward(v, f)
def handle(xs, S, prof, fine):
    """sections along the bent middle line; xs in picture rows, prof: half width scale"""
    c = np.stack([np.interp(xs, CEN[:, 1], CEN[:, 0]), xs], 1); c = loc2(c); hw = np.interp(xs, CEN[:, 1], HWD) * MM * prof; a = np.linspace(0, TW, S, endpoint=False) + (0 if fine else math.pi / S); rows = [np.c_[np.full(S, p[0]), p[1] + np.cos(a) * h, np.sin(a) * h * .80] for p, h in zip(c, hw)]; v, f = grid(np.array(rows), cap0=True, cap1=True); return v, outward(v, f)
def parts(fine=True):
    S = 40 if fine else 7; o = {}; o['Blade'] = (*blade(80 if fine else 10, fine), STEEL)
    x = np.linspace(458, 500, 24 if fine else 3); t = (x - 458) / 42; o['Ferrule'] = (*handle(x, S, (1.02 + .05 * t + (.05 * (np.exp(-((t - .10) / .07) ** 2) + np.exp(-((t - .92) / .06) ** 2)) if fine else 0)), fine), BRASS)
    x = np.linspace(496, 688, 160 if fine else 5); t = (x - 496) / 192; o['Grip'] = (*handle(x, S, .98 + .06 * np.sin(math.pi * t) + 0 * t, fine), WOOD)
    if fine: v, f, c = o['Grip']; ang = np.arctan2(v[:, 2], v[:, 1] - np.interp(v[:, 0], *loc2(CEN[::-1]).T)); ph = (v[:, 0] / .0155 + ang / TW) % 1; v = v + vnorm(v, tri(f)) * (-.0011 * np.exp(-((ph - .5) / .07) ** 2) + .0004 * np.sin(math.pi * ((ph + .5) % 1)))[:, None]; o['Grip'] = (v, f, c)      # the leather band wound round the wood
    x = np.r_[682, 688, 694, 702, 709, 713.5] if fine else np.r_[682, 692, 703, 713]; o['Pommel'] = (*handle(x if not fine else np.interp(np.linspace(0, 5, 40), range(6), x), S, np.interp(np.linspace(0, 1, 40) if fine else (x - 682) / 31.5, [0, .18, .38, .62, .86, 1], [1.02, 1.15, 1.36, 1.38, .98, .35]), fine), PALE); return o
def tucked(v): R, p = place(); return v @ R.T + p
def place():
    """the knife under the sash at the front of her right side: pommel up beside the belly, point behind the hip, flat side on the cloth, the handle on what lies below it, the blade between skirt and sash"""
    f_ = P / 'work/knife_place.npz'
    if f_.exists() and '--place' not in __import__('sys').argv: q = np.load(f_); return q['R'], q['p']
    import sari as SA; L = Mesh.load(P / 'work/low.npz').p; V, F, o = [], [], 0
    for n in ('Belly', 'Waistband', 'Skirt'): V.append(L[n][0]); F.append(tri(np.asarray(L[n][1])) + o); o += len(L[n][0])
    T = Tree(np.vstack(V), np.vstack(F)); g_ = SA.sash(np.linspace(0, 1, 120, endpoint=False)[:, None], np.linspace(-1, 1, 15)[None], 1.); v_, f_s = grid(g_, close_u=False); TS_ = Tree(v_, tri(np.array(f_s))); K = parts(False); bl = np.vstack([K['Blade'][0]]); hd = np.vstack([K[k][0] for k in K if k != 'Blade']); tip = bl[:, 0].max(); bl = bl[bl[:, 0] > bl[:, 0].min() + .012]; best = (9e9,); a = np.array([-.1, -.086, 1.046])
    for lean in np.radians(np.arange(4, 46, 3)):
        d = np.array([0, math.sin(lean), -math.cos(lean)])
        for tilt in np.radians(np.arange(-14, 27, 4)):
            x = d * math.cos(tilt) + np.array([-1., 0, 0]) * math.sin(tilt)
            for roll in np.radians(np.arange(-24, 25, 6)):
                z = np.array([-1., 0, 0]); z = un(z - x * (z @ x)); y = np.cross(z, x); z = z * math.cos(roll) + y * math.sin(roll); y = np.cross(z, x); R = np.stack([x, y, z], 1)
                for al in (.02, .035, .05):
                    for yo in (-.02, 0., .02):
                        c = a + d * al + [0, yo, 0]; qh, qb = hd @ R.T + c, bl @ R.T + c; far = lambda q: np.c_[np.full(len(q), -.35), q[:, 1:] + 1.3e-4]; one = lambda q: np.tile([1., 0, 0], (len(q), 1)); gb = -.35 + T.ray(far(qh), one(qh), .35)[0]; gb = np.where(np.isfinite(gb), gb, 0.); sh = (gb - qh[:, 0]).min() - .0012      # the handle touches what it lies on
                        gs = -.35 + TS_.ray(far(qb), one(qb), .33)[0]; free = ~np.isfinite(gs); gs = np.where(free, 0, gs); go = np.maximum(gs + .0045 - (qb[:, 0] + sh), 0) * ~free; bb = -.35 + T.ray(far(qb), one(qb), .35)[0]; inn = np.maximum(qb[:, 0] + sh - np.where(np.isfinite(bb), bb, 0.), 0); aw = np.maximum(gb - (qh[:, 0] + sh) - .012, 0)
                        w = bl[:, 0] / tip; cost = 3 * go.max() + go.mean() * 6 + .05 * (free * (w > .45)).mean() + .010 * free.mean() + np.maximum(inn - .010, 0).max() * 2 + inn.mean() * .3 + aw.mean() * .5 + .001 * abs(roll) + .004 * abs(math.degrees(lean) - 28) / 28
                        if cost < best[0]: best = (cost, R, c + [sh, 0, 0], np.degrees([lean, tilt, roll]).round(), (go.max(), free.mean(), inn.max(), aw.max(), al, yo))
    print('knife: lean, tilt, roll', best[3], 'at', best[2].round(3), 'blade through the sash mm', round(1e3 * best[4][0], 1), 'uncovered', round(float(best[4][1]), 2), 'in the skirt mm', round(1e3 * best[4][2], 1), 'handle off mm', round(1e3 * best[4][3], 1), best[4][4:]); np.savez(f_, R=best[1], p=best[2]); return best[1], best[2]
if __name__ == '__main__':
    m = Mesh(); [m.add(k, *q) for k, q in parts(True).items()]; [m.add('Low.' + k, *q) for k, q in parts(False).items()]; m.save(P / 'work/knife.npz'); print({k: len(tri(q[1])) for k, q in m.p.items()}); place(); t = Mesh(); [t.add('Knife' + k, tucked(q[0]), q[1], q[2]) for k, q in parts(False).items()]; t.save(P / 'work/tuck.npz')
