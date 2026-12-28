"""Panel round 2, called by panelfix.py after shape2: hood lining to the edge (6), forearm (14), left cuff (15), boot ankle and strap (16), thigh bands (23), floor of lining across the coat (17).
apply() moves points and weights; extra() returns faces to append; normals() renews the stored corner normals of what changed its shape."""
import numpy as np
from scipy.spatial import cKDTree
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def open_edges(V, f):
    k = {}; w = np.array([k.setdefault(tuple(x), len(k)) for x in np.round(V, 5)]); first = {}
    for i, a in enumerate(w): first.setdefault(a, i)
    e = np.sort(np.concatenate([w[f][:, [0, 1]], w[f][:, [1, 2]], w[f][:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); return np.array([[first[a], first[b]] for a, b in u[c == 1]])
def outer(V, f, c, dirs, z):                               # farthest hit of horizontal rays from the axis c at height z: radius, face, barycentric
    o = np.c_[np.broadcast_to(c, (len(dirs), 2)), z]; d = np.c_[dirs, np.zeros(len(dirs))]; t = V[f]; a, e1, e2 = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; out = []
    for p, q in zip(o, d):
        h = np.cross(q, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-13; iv = 1 / np.where(ok, det, 1); s = p - a; u = (s * h).sum(1) * iv; g = np.cross(s, e1); w = (g @ q) * iv; k = (e2 * g).sum(1) * iv; m = ok & (u > -1e-6) & (w > -1e-6) & (u + w < 1 + 1e-6) & (k > 0)
        if not m.any(): out.append((np.nan, -1, 0, 0)); continue
        i = np.argmax(np.where(m, k, -1)); out.append((k[i], i, u[i], w[i]))
    return np.array(out)
def lay(V, W, F, ring_in, ring_out, faces, c, thick=.0035, sink=.004, weights=True):
    """A band on a surface: inner points sink under it, outer points stand thick over it; pushed out until no point of the surface under the band's faces comes nearer than 1.2 mm. Weights: those of the surface below."""
    al = np.r_[ring_in, ring_out]; x = V[al, :2] - c; dr = unit(x); h = outer(V, faces, c, dr, V[al, 2]); assert np.isfinite(h[:, 0]).all(), 'band beside the surface'; r = h[:, 0] + np.r_[np.full(len(ring_in), -sink), np.full(len(ring_out), thick)]
    V[al, :2] = c + dr * r[:, None]; s = set(ring_out.tolist()); bf = F[[all(q in s for q in t) for t in F]]
    for _ in range(12):
        push = np.zeros(len(V)); worst = 0
        for t in bf:
            for b in ((1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
                p = np.array(b) @ V[t]; rad = np.linalg.norm(p[:2] - c); q = outer(V, faces, c, unit(p[None, :2] - c), p[None, 2])[0, 0]; m = q + MARGIN - rad
                if m > 0: worst = max(worst, m); push[t] = np.maximum(push[t], m * np.array(b) / max(b))
        if worst < 2e-4: break
        i = np.nonzero(push)[0]; V[i, :2] += unit(V[i, :2] - c) * push[i][:, None]
    if weights:
        for q, (_, i, u, w) in zip(al, h): t = faces[int(i)]; W[q] = W[t[0]] * (1 - u - w) + W[t[1]] * u + W[t[2]] * w
    return round(worst * 1000, 2), [round(float(np.linalg.norm(V[ring_out, :2] - c, axis=1).min() * 1000)), round(float(np.linalg.norm(V[ring_out, :2] - c, axis=1).max() * 1000))]
def apply(F, PN, V0, V, W, N, pos):
    fs = lambda *n: F[[q.startswith(n) for q in PN]]; u = lambda *n: np.unique(fs(*n))
    # 6: the hood's dark lining runs to the edge of the face opening, with the weights of the mail beside it
    i = u('Lining.coif'); m = u('Mail.coif'); E = open_edges(V, fs('Mail.coif')); c = V[E].mean(1); E = E[(c[:, 2] > 1.50) & (c[:, 2] < 1.86) & (c[:, 1] < .0) & (np.abs(c[:, 0]) < .10)]; T = cKDTree(V[m]); up = i[V0[i, 2] > 1.54]
    for q in up: d, k = T.query(V[q], 4); w = 1 / (d + .002); W[q] = (W[m[k]] * w[:, None]).sum(0) / w.sum()
    A, B = V[E[:, 0]], V[E[:, 1]]; n = 0
    for q in up[V0[up, 1] < -.03]:
        t = np.clip(((V[q] - A) * (B - A)).sum(1) / ((B - A) ** 2).sum(1), 0, 1); p = A + (B - A) * t[:, None]; d = np.linalg.norm(p - V[q], axis=1); k = d.argmin()
        if d[k] < REACH: V[q] = p[k]; W[q] = W[E[k, 0]] * (1 - t[k]) + W[E[k, 1]] * t[k]; n += 1
    for q, k in ((1330, 1257), (1333, 1254), (1324, 1301), (1331, 1255), (1328, 1262)): V[q] = V[k]; W[q] = W[k]         # beside the right jaw corner on corner (frozen numbers), no chord across the bend
    print('hood lining: points on the edge', n, 'of', len(up))
    # 14: outer sides of the two shafts near the wrist further out (ulna 5.4, radius 3.0 mm: the string passes there; panel 3 half a sprite pixel more than before), the gap stays
    a, b = pos[N['B_L_Forearm']], pos[N['B_L_Hand']]; ax = unit(b - a); L = np.linalg.norm(b - a); R_, U_ = u('Bone.radius.L'), u('Bone.ulna.L'); c = V0[R_].mean(0) - V0[U_].mean(0); d = unit(c - ax * (c @ ax))
    for i, k in ((R_, 1), (U_, -1)):
        s = (V[i] - a) @ ax / L; h = V[i] @ d * k; mid = np.array([h[np.abs(s - x) < .12].mean() for x in s]); V[i] += (d * k)[None] * ((.0030 if k > 0 else .0054) * ss(.45, .72, s) * (1 - ss(.95, 1.02, s)) * ss(-.001, .004, h - mid))[:, None]
    # 15: the fold over the left hem is a soft roll instead of a ridge, the last ring is not drawn in
    c = np.array([.085, -.004])
    for n_ in ('Breeches.L', 'Lining.breeches'):
        i = u(n_); i = i[V0[i, 2] < .640]; x = V[i, :2] - c; r = np.linalg.norm(x, axis=1); an = np.arctan2(x[:, 0], -x[:, 1]); f = np.exp(-(an / .75) ** 2); z = V0[i, 2]; shape = np.interp(z, [.569, .574, .586, .599, .615, .634], [.066, .067, .0715, .0735, .0705, .064]); new = r * (1 - f) + shape * f if n_ == 'Breeches.L' else np.where(z > .575, np.minimum(r, r * (1 - f) + (shape - .014) * f), r); V[i, :2] = c + unit(x) * new[:, None]
    R2, R3 = np.arange(4227, 4239), np.arange(4239, 4251)  # panel 3: no waist above the last ring in the front view (rings by their frozen numbers)
    assert set(R2) | set(R3) <= set(u('Breeches.L')); V[R2, 0] = c[0] + (V[R2, 0] - c[0]) * 1.05; V[R3, 0] = c[0] + (V[R3, 0] - c[0]) * 1.03
    A, B, C = (np.arange(a, a + 12) for a in (4215, 4395, 4407)); assert np.linalg.norm(V0[A] - V0[C], axis=1).max() < .012     # frozen numbers: end of the cloth, hem outside, hem inside. One loop, same weights; the inside 4.5 mm further in
    r = np.linalg.norm(V[A, :2] - c, axis=1); V[A, 0] = c[0] + (V[A, 0] - c[0]) * 1.02; V[B] = V[A]; V[C] = V[A]; V[C, :2] = c + (V[A, :2] - c) * (1 - .0045 / r)[:, None]; W[B] = W[C] = W[A]
    lin = u('Lining.breeches'); lo, up = np.arange(4431, 4443), np.arange(4443, 4455); assert set(lo) | set(up) == set(lin), sorted(set(lin) - set(lo) - set(up)); k = C[np.linalg.norm(V0[lo][:, None] - V0[C][None], axis=2).argmin(1)]; assert len(set(k)) == 12; V[lo] = V[k]; W[lo] = W[k]          # the lining begins on the hem's own points
    an = lambda q: np.arctan2(V[q, 0] - c[0], -(V[q, 1] - c[1]))          # its second row hangs with the cloth beside it, 6 mm inside
    def on(ring, a_):                                      # where the ring's outline lies at the angle a_: radius and weights
        w = an(ring); o = np.argsort(w); w = w[o]; ring = ring[o]; j = int(np.searchsorted(w, a_)) % len(w); i, k = ring[j - 1], ring[j]; p0, p1 = V[i, :2] - c, V[k, :2] - c; d = np.array([np.sin(a_), -np.cos(a_)]); r_, t = np.linalg.solve(np.c_[d, p0 - p1], p0); return r_, W[i] * (1 - t) + W[k] * t
    for q in up: a_ = an(np.array([q]))[0]; (r2, w2), (r3, _) = on(R2, a_), on(R3, a_); W[q] = w2; V[q, :2] = c + np.array([np.sin(a_), -np.cos(a_)]) * (min(r2, r3) - .006)
    # 21: the left breeches lie flatter under the coat beside the middle (covered by the flap at rest), so that the flap can lie down on the raised thigh
    for x_, y_, z_, dy in ((.037, -.079, .978, .016), (.081, -.091, .981, .010), (.003, -.042, .973, .008), (.074, -.079, 1.074, .008), (-.006, -.058, 1.085, .006)):
        i = u('Breeches.L'); d = np.linalg.norm(V[i] - [x_, y_, z_], axis=1); assert d.min() < .002, (x_, d.min()); V[i[d < d.min() + 1e-5], 1] += dy
    # 28: strapped thigh and calf get their curve back; the bands are laid on the new surface below, the coat's strips are solved against it
    for n_, c, tab in (('Breeches.R', (-.085, .003), ((.60, 1.), (.637, 1.05), (.676, THIGH[0]), (.710, THIGH[1]), (.765, THIGH[2]), (.833, THIGH[3]), (.915, 1.))), ('Boot.shaft', (-.0855, .003), ((.17, 1.), (.207, 1.03), (.300, CALF[0]), (.410, CALF[1]), (.500, CALF[2]), (.560, 1.03), (.590, 1.)))):
        i = u(n_); k = np.interp(V0[i, 2], *zip(*tab)); V[i, :2] = np.array(c) + (V[i, :2] - c) * k[:, None]
    # jaw (panel 3, last point): lower edge and chin stand out, a shallow hollow above them, the angle under the ear drops: place at rest in mm (both sides), outwards, down
    i = u('Jaw'); q = V0[i] * 1000; q[:, 0] = np.abs(q[:, 0]); n_j = 0
    for p_, o_, d_ in (((11, -128, 1609), 3.4, 4.2), ((9, -116, 1602), 4.5, -.4), ((11, -129, 1621), 1.6, 0), ((24, -109, 1608), 6.4, 1.6), ((26, -112, 1619), 2.4, 0), ((33, -96, 1614), 2.8, 1.5), ((41, -81, 1619), 2.6, 1.8), ((48, -65, 1626), 2.4, 2.4), ((54, -48, 1632), 2.6, 4), ((46, -45, 1627), .5, 3.5), ((55, -20, 1636), .5, 3.5), ((43, -19, 1639), 0, 3.5), ((10, -126, 1632), -2.6, 0), ((23, -114, 1638), -2.2, 0), ((25, -113, 1626), -.2, 0), ((33, -100, 1630), -1.8, 0), ((34, -99, 1623), -.6, 0), ((41, -86, 1636), -1.8, 0), ((43, -85, 1627), -.6, 0)):
        e = np.linalg.norm(q - p_, axis=1); k = i[e < e.min() + .3]; assert e.min() < 1 and len(k) >= 2, (p_, e.min(), len(k)); c = np.array([0, -.045]); V[k, :2] += unit(V[k, :2] - c) * o_ / 1000; V[k, 2] -= d_ / 1000; n_j += len(k)
    print('jaw points moved', n_j)
    # 16: the boot bends over the whole lower calf; one closed strap lies over the seam of shaft and shoe
    i = u('Boot.shaft'); ca, ft = N['B_R_Calf'], N['B_R_Foot']; z = V0[i, 2]; j = i[z < .305]; zz = V0[j, 2]; f = np.interp(zz, [.08, .137, .168, .207, .300], [1, .88, .60, .27, .0]); W[j] = 0; W[j, ft] = f; W[j, ca] = 1 - f
    c = np.array([-.0855, .003]); x = V0[j, :2] - c; V[j, :2] = c + x * (1 - .04 * np.exp(-((zz - .150) / .035) ** 2))[:, None]
    s = u('Belt.ankle'); q = V0[s]; r = np.linalg.norm(q[:, :2] - c, axis=1); an = np.arctan2(q[:, 0] - c[0], -(q[:, 1] - c[1])); up_ = np.zeros(len(s), bool); out = np.zeros(len(s), bool)
    for k in range(len(s)):
        g = np.abs(np.angle(np.exp(1j * (an - an[k])))) < .12; up_[k] = q[k, 2] > (q[g, 2].min() + q[g, 2].max()) / 2; g2 = g & (np.abs(q[:, 2] - q[k, 2]) < .005); out[k] = r[k] > (r[g].min() + r[g].max()) / 2
    V[s] = q; V[s, 2] = np.where(up_, STRAP[1], STRAP[0]); surf = fs('Boot.shaft', 'Shoe.R'); rep = lay(V, W, F, s[~out], s[out], surf, c, .0035, .004); W[s] = 0; W[s, ft] = 1
    for z_ in STRAP:                                       # an even band: no dents between its ten corners
        o = s[out & (np.abs(V[s, 2] - z_) < .001)]; x = V[o, :2] - c; o = o[np.argsort(np.arctan2(x[:, 0], -x[:, 1]))]; r_ = np.linalg.norm(V[o, :2] - c, axis=1); key = np.round(np.arctan2(V[o, 0] - c[0], -(V[o, 1] - c[1])), 2); un, iv = np.unique(key, return_inverse=True); ru = np.array([r_[iv == a].max() for a in range(len(un))])
        for _ in range(6): ru = np.maximum(ru, (np.roll(ru, 1) + np.roll(ru, -1)) / 2 - .0008)
        V[o, :2] = c + unit(V[o, :2] - c) * ru[iv][:, None]
    i = u('Boot.shaft'); i = i[V0[i, 2] < .10]; V[i, :2] = c + (V[i, :2] - c) * .78                # panel 3: the shaft ends inside the shoe, its last visible ring lies under the strap
    print('ankle strap: cloth through it, mm', rep[0], 'radius', rep[1], 'points up/out', int(up_.sum()), int(out.sum()), 'of', len(s))
    b_ = u('Buckle.ankle'); dz = np.mean(STRAP) - V0[s, 2].mean(); old = V0[s][out & (np.abs(an + 1.2) < .25)]; a_ = np.array([np.sin(-1.2), -np.cos(-1.2)]); new = V[s][out & (np.abs(an + 1.2) < .25)]; dr = (np.linalg.norm(new[:, :2] - c, axis=1).mean() - np.linalg.norm(old[:, :2] - c, axis=1).mean()) if len(old) else .003; t_ = np.array([-a_[1], a_[0]]); D, S_ = (V0[b_, :2] - c) @ a_, (V0[b_, :2] - c) @ t_; k_ = np.polyfit(S_, D, 1); dep = D - np.polyval(k_, S_); dep -= dep.min(); z = V0[b_, 2] + dz                 # panel 3: the buckle follows the round of the strap and lies on it
    az = -1.2 + (S_ - S_.mean()) * np.hypot(1, k_[0]) / .052; dr_ = np.c_[np.sin(az), -np.cos(az)]; h = outer(V, fs('Belt.ankle'), c, dr_, np.clip(z, STRAP[0] + .001, STRAP[1] - .001)); assert np.isfinite(h[:, 0]).all(); V[b_, :2] = c + dr_ * (h[:, 0] + dep - .0008)[:, None]; V[b_, 2] = z; print('ankle buckle laid on the strap, depth', round(float(dep.max() * 1000), 1), 'mm')
    # 23: the thigh bands lie on the cloth and move with it
    for n_ in ('Band.0', 'Band.1'):
        i = u(n_); c = np.array([-.085, .003]); r = np.linalg.norm(V0[i, :2] - c, axis=1); an = np.arctan2(V0[i, 0] - c[0], -(V0[i, 1] - c[1])); out = np.array([r[k] > (r[np.abs(np.angle(np.exp(1j * (an - an[k])))) < .12].min() + r[np.abs(np.angle(np.exp(1j * (an - an[k])))) < .12].max()) / 2 for k in range(len(i))]); V[i] = V0[i] + [0, 0, .017 * (n_ == 'Band.0')]; print(n_, 'cloth through it, mm, and radius', lay(V, W, F, i[~out], i[out], fs('Breeches.R'), c, BAND, .005), int(out.sum()), 'of', len(i))
THIGH, CALF = (1.11, 1.19, 1.10, 1.05), (1.09, 1.11, 1.08); MARGIN = .0025; BAND = .0045; REACH = .040; STRAP = (.103, .131)
def extra(F, PN, V, geo):
    """17: a floor of lining across the coat at belt height, face down: from the feet nothing is seen past the hips any more. Uses the coat's own points; paint of a dark lining face."""
    i = np.unique(F[[q == 'Coat.skirt' for q in PN]]); i = i[np.abs(V[i, 2] - 1.127) < .008]; a = np.arctan2(V[i, 0], -(V[i, 1] - .03)); rad = np.hypot(V[i, 0], V[i, 1] - .03); k = {}
    for q in np.argsort(rad): k.setdefault(next((x for x in k if abs(np.angle(np.exp(1j * (x - a[q])))) < .08), a[q]), i[q])
    o = [k[x] for x in sorted(k)]; return np.array([[o[0], o[j + 1], o[j]] for j in range(1, len(o) - 1)])
def hood(V):
    """6: two faces of lining round the lower bend of the hood's edge at the right jaw, seen from inside the hood."""
    out = np.array([[1262, 1261, 1340], [1261, 1315, 1340]]); m = np.cross(V[945] - V[969], V[926] - V[969]); n = np.cross(V[out[:, 1]] - V[out[:, 0]], V[out[:, 2]] - V[out[:, 0]]); return np.where((n @ m > 0)[:, None], out[:, ::-1], out)
def normals(F, PN, V0, V, f, n, part_names):
    """Corner normals of the faces whose shape changed here: mean over the welded neighbours within 55 degrees."""
    zone = np.zeros(len(f), bool); z = V0[f][:, :, 2]; lo = (np.char.startswith(part_names, 'Breeches.L')) & (z.max(1) < .665); zone |= lo; zone |= np.isin(part_names, ['Belt.ankle', 'Band.0', 'Band.1']); zone |= np.char.startswith(part_names, 'Boot.shaft'); zone |= np.char.startswith(part_names, 'Jaw'); zone |= np.char.startswith(part_names, 'Shoe.R') & (z.max(1) > .078); zone |= np.char.startswith(part_names, 'Breeches.R') & (z.max(1) < .92) & (z.min(1) > .60)
    k = {}; w = np.array([k.setdefault(tuple(x), len(k)) for x in np.round(V, 5)]); fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); fu = unit(fn); at = {}
    grp = np.array([p.split('.')[0] + p.split('.')[-1] for p in part_names])
    for q in range(len(f)):
        for v in w[f[q]]: at.setdefault(v, []).append(q)
    m = n.copy()
    for q in np.nonzero(zone)[0]:
        for j in range(3): nb = [x for x in at[w[f[q, j]]] if fu[x] @ fu[q] > .57 and grp[x] == grp[q]]; m[q, j] = unit(fn[nb].sum(0))
    return m, int(zone.sum())
