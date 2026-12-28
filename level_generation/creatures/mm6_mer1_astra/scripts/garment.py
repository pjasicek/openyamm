"""Claude round, cloth step 3: tunic, skirt, collar and trim: the simulated cloth (cloth.py) gets thickness, raised woven trims with rolled edges, seams and wool; the game mesh is Astra's grid laid on that surface (same vertex order, so weights and clips hold).
Parts Doublet, Robe, Collar, Binding (metres)."""
from nb import *
pl = np.load(W / 'plain.npz'); g = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
def cloth(k): d = np.load(W / f'cloth_{k}.npz'); return d, d['v'].astype(float), pad(d['f']).astype(int), d['mats'][d['m']], d['ring'].astype(float)
def finer(v, f, m, par):                                   # one more level; par is carried along
    q, f, m = subdiv(np.c_[v, par], f, m, None, 1); return q[:, :3], f, m, q[:, 3:]
def wool(v, s=1.):                                         # felted wool: uneven, no weave that could show as a grid
    x, y, z = v.T; return s * (.00030 * noise(x * 150 + y * 90, z * 160 - y * 60, 11, 9, .6, 1.8) + .00022 * noise(x * 420 - y * 260, z * 400 + y * 200, 12, 9, .6, 1.8))
def braid(u, w):
    """Woven trim: u along the band in metres, w across 0..1. Two cords along the edges, a plaited middle."""
    p = u / .0105; c = np.abs(((p + (w - .5) * 2.2) % 1) - .5) * 2; d = np.abs(((p - (w - .5) * 2.2) % 1) - .5) * 2; over = (np.floor(p) % 2) > 0; mid = np.maximum(np.where(over, 1., .72) * (1 - c ** 2), np.where(over, .72, 1.) * (1 - d ** 2)); edge = np.maximum(g(w, .07, .055), g(w, .93, .055)) * (.86 + .14 * np.sin(u / .0036 * TAU + w * 9)); return np.where((w > .15) & (w < .85), .0006 * mid, 0) + .0006 * edge      # final review 1: flat woven band; with .0010 and .0017 it looked like a twisted rope
# ---- tunic
d, v, f, m, ring = cloth('tunic'); n0 = int(d['cage']); v, f, m, q = finer(v, f, m, ring[:, None]); ring = q[:, 0]; nn = normals(v, f); trunk = ring < .5; f4 = np.where(f >= 0, f, f[:, :1]); rf = ring[f4].mean(1); sm = lap(v, edges(f), 10, .5)
gold = ((rf > 2) & (rf < 4)) | (rf > 16.95); m = np.where(rf > 20.25, 'Lining', np.where(gold, 'Gold', np.where(m == 'Gold', 'Tunic', m))); h = wool(v); sd = np.sign(v[:, 0]); C = pl['Doublet_v']
# along each band: the angle round the arm's own middle, in metres
for s in (1, -1):
    k = (sd == s) & ~trunk; a0, b0 = (.241 * s, 0, 1.325), (.371 * s, -.018, 1.089); wr = (.391 * s, -.093, .884)
    for lo_, hi_, a, b in ((2, 4, a0, b0), (16.95, 20.1, b0, wr)):
        t, n1, n2 = frame(np.array(b) - np.array(a), (0, -1, 0)); on = k & (ring > lo_ - .3) & (ring < hi_ + .3); c = v[on].mean(0); r = v[on] - c; ang = np.arctan2(r @ n2, r @ n1); L = np.linalg.norm(r - np.outer(r @ t, t), axis=1).mean(); w = (ring[on] - lo_) / (hi_ - lo_); lift = ss(-.03, .05, w) * ss(1.03, .95, w); cnt = np.round(TAU * L / .021) * .021 / (TAU * L); h[on] = h[on] * (1 - lift) + lift * (.0022 + braid(ang * L * cnt, np.clip(w, 0, 1)))
        h[on] -= .0011 * (g(w, -.06, .05) + g(w, 1.07, .06)) * (lo_ < 5)      # the cloth is pulled in beside the seam of the band
x, y, z = v.T; b_ = np.abs(np.abs(x) - 0); side = trunk & (nn[:, 0] * sd > .3) & (z < 1.22) & (z > .93); u = y + .035
h -= side * (.0013 * np.exp(-(u / .0016) ** 2) - .0007 * np.exp(-((u - .007) / .0045) ** 2) * (1 + .7 * np.sin(z / .019 * TAU + 2 * noise(z * 60, z * 30, 3)))); v = v + nn * h[:, None]      # side seam with small puckers
lv = lap(v, edges(f), 5, .5)[:n0]; lf = pl['Doublet_f']; cr_ = np.where(np.arange(n0) < 1024 - 588, 0, (np.arange(n0) - (1024 - 588)) % 294 // 14 + 1); q4 = np.where(lf >= 0, lf, lf[:, :1]); rl = cr_[q4].mean(1); lm = np.where(rl > 20.2, 'Lining', np.where(((rl > 2) & (rl < 4)) | (rl > 16.95), 'Gold', 'Tunic'))
def side_ok(v, f, lv, lf):                                 # the game mesh faces the same way as the detailed one
    T, _ = tris(lf); c = lv[T].mean(1); n = np.cross(lv[T[:, 1]] - lv[T[:, 0]], lv[T[:, 2]] - lv[T[:, 0]]); t = Tree(v, f); q_, i, _ = t.near(c); return ((t.N[i] * unit(n)).sum(1) > 0).mean()
ok = side_ok(v, f, lv, lf); lf = flip(lf) if ok < .5 else lf; print('tunic: faces the same way', max(ok, 1 - ok).round(3)); 
drop = lambda p: p - np.c_[0 * p[:, :2], .013 * ss(.055, .115, np.abs(p[:, 0])) * ss(.235, .175, np.abs(p[:, 0])) * ss(1.375, 1.425, p[:, 2])]      # the slope from the collar to the shoulder lies 13 mm lower, by the outline over the sprite
v, lv = drop(v), drop(lv); Part('Doublet', v, f, m, lv, lf, lm).save()
# ---- skirt: outer cloth, raised hem band with a ragged upper edge, turned edge, lining inside
d, v, f, m, row = cloth('skirt'); n0 = int(d['cage']); assert len(row) == len(v); v, f, m, q = finer(v, f, m, row[:, None]); row = q[:, 0]; nn = normals(v, f); cen = np.array([0, -.024, 0]); th = np.arctan2(v[:, 0], -(v[:, 1] + .024)); out = (nn * (v - cen) * [1, 1, 0]).sum(1).mean() > 0
if not out: f = flip(f); nn = -nn
# final review 1: the hem runs in one soft line; the pleats of the simulation made its edge jagged
tb = np.linspace(-math.pi, math.pi, 181)[:-1] + math.pi / 180; ib = ((th / TAU + .5) * 180).astype(int) % 180; zlo = np.full(180, 9.); np.minimum.at(zlo, ib, v[:, 2]); wz = np.exp(-np.minimum(np.arange(180), 180 - np.arange(180)) ** 2 / 2 / 11. ** 2); wz /= wz.sum(); zsm = np.real(np.fft.ifft(np.fft.fft(zlo) * np.fft.fft(wz))); per = lambda y: np.interp(th, np.r_[tb[0] - TAU / 180, tb, tb[-1] + TAU / 180], np.r_[y[-1], y, y[0]]); v[:, 2] += per(zsm - zlo) * ss(6.5, 11, row); ed_ = np.flatnonzero(row > 10.99); v[ed_, 2] += (per(zsm)[ed_] - v[ed_, 2]); print('hem smoothed by at most mm', 1000 * np.abs(zsm - zlo).max().round(4)); nn = normals(v, f)
z = v[:, 2]; rag = 7. + .22 * noise(th * 7, th * 3 + 1, 41, 7, .8, 2.) + .10 * np.sin(th * 23); w = (row - rag); lift = ss(-.05, .16, w); L = .25; strand = noise(th * 26 + 2.2 * np.sin(z * 90), z * 330 + 1.5 * np.sin(th * 14), 42, 9, .7, 1.7); strand2 = noise(th * 60, z * 760, 43, 8, .7, 1.7)
h = wool(v) * (1 - lift) + lift * (.0034 + .0016 * strand + .0008 * strand2 + .0012 * g(w, .12, .10)) - .0012 * g(w, -.10, .07)
seam = np.exp(-((np.abs(th) - 1.52) * .24 / .0016) ** 2) * (1 - lift); h -= .0012 * seam; v = v + nn * h[:, None]; f4 = np.where(f >= 0, f, f[:, :1]); m = np.where((row - rag)[f4].mean(1) > 0, 'Gold', 'Tunic')
E_, c_ = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]), 1), axis=0, return_counts=True); bd = E_[c_ == 1]; low = bd[v[bd][:, :, 2].mean(1) < .5]; loop = np.unique(low); rd = unit((v - cen) * [1, 1, 0]); k_ = ss(8.2, 9.6, row)[:, None]; hz = unit(unit(nn * [1, 1, 0]) * (1 - k_) + rd * k_); inner = v - hz * (.0065 + .004 * ss(11, 8, row))[:, None]; 
rad_ = np.linalg.norm((v - cen)[:, :2], axis=1); nb_ = 180; bi = ((th / TAU + .5) * nb_).astype(int) % nb_; mn = np.full(nb_, 9.); hem_ = row > 9.; np.minimum.at(mn, bi[hem_], rad_[hem_]); mn = np.minimum(mn, np.minimum(np.roll(mn, 1), np.roll(mn, -1))); mn = (np.roll(mn, 1) + 2 * mn + np.roll(mn, -1)) / 4      # the cloth curls in at the hem: the lining stays inside its narrowest place, or the back of the cloth shows through it
want = np.interp((th / TAU + .5) * nb_ - .5, np.arange(-1, nb_ + 1), np.r_[mn[-1], mn, mn[0]]) - .003; ri = np.linalg.norm((inner - cen)[:, :2], axis=1); lim = np.minimum(ri, want * ss(8.2, 9.2, row) + 9 * (1 - ss(8.2, 9.2, row))); inner = np.c_[(cen + (inner - cen) * (lim / ri)[:, None])[:, :2], inner[:, 2]]; keepf = (row[f4].mean(1) > 5.2); N = len(v); V2 = np.vstack([v, inner]); F2 = [f, flip(f[keepf]) + N]; M2 = [m, np.where((z - per(zsm))[f4[keepf]].mean(1) < .050, 'Gold', 'Lining')]
# the turned edge between the two sheets, rounded
fi = {(int(a), int(b)) for q in f for a, b in zip(q, np.roll(q, -1))}; ed = np.array([(a, b) if (a, b) in fi else (b, a) for a, b in low.tolist()]); mid = {int(i): N * 2 + k for k, i in enumerate(loop)}; V2 = np.vstack([V2, (v[loop] + inner[loop]) / 2 - [0, 0, .0030]]); mm_ = np.array([[mid[int(a)], mid[int(b)]] for a, b in ed]); F2 += [np.c_[ed[:, 1], ed[:, 0], mm_[:, 0], mm_[:, 1]], np.c_[mm_[:, 1], mm_[:, 0], ed[:, 0] + N, ed[:, 1] + N]]; M2 += [np.full(len(ed), 'Gold')] * 2
Fd, Md = np.vstack(F2), np.concatenate(M2)
s_ = lap(v, edges(f), 5, .5); O = s_[:432].reshape(12, 36, 3); hzc = lap(hz, edges(f), 20, .5)[:432].reshape(12, 36, 3); hzc = unit(hzc * [1, 1, 0]); zb = O[11, :, 2]; R = [O[r] for r in range(12)]; R[10] = O[10] + hzc[10] * .001; R[11] = O[11] - hzc[11] * .0055 - [0, 0, .002]
for up, inw in ((.018, .0125), (.050, .0190), (.078, .0250)):      # the lining goes up inside the hem, along the inner side of the cloth
    p = np.array([[np.interp(zb[j] + up, O[::-1, j, 2], O[::-1, j, c]) for c in range(3)] for j in range(36)]); R.append(p - hzc[11] * inw)
lv = np.vstack(R); lf = pl['Robe_f']; rr = np.where(lf >= 0, lf, lf[:, :1]) // 36; lm = np.where(rr.mean(1) > 13.1, 'Lining', np.where(rr.mean(1) > 7, 'Gold', 'Tunic')); ok = side_ok(V2, Fd, lv, lf); lf = flip(lf) if ok < .5 else lf; print('skirt: faces the same way', max(ok, 1 - ok).round(3), 'hem z', zb.min().round(3), zb.max().round(3)); Part('Robe', V2, Fd, Md, lv, lf, lm).save()
# ---- neck: a flat woven trim on the edge of the tunic, and an open shirt collar with a V in front and at the nape
from sections import target_r, YC as YN
tu = load('Doublet'); K = 28; L0 = tu.lv[1024 - 588 - 28:1024 - 588]; L1 = tu.lv[1024 - 588 - 56:1024 - 588 - 28]; assert L0[:, 2].min() > 1.36, L0[:, 2].min(); ro = lambda a, it=2: a if it == 0 else ro((np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4, it - 1); an = np.arctan2(L0[:, 0], -(L0[:, 1] + .01))
tg = unit(np.roll(L0, -1, 0) - np.roll(L0, 1, 0)); dn = unit(ro(L1 - L0)); dn = unit(dn - tg * (dn * tg).sum(1)[:, None]); up = np.cross(tg, dn); up = up * np.sign(up[:, 2:3]); up = unit(ro(up)); HW, HT = .0180, .0052
sec = [(-1.0, -1.1), (-.98, .55), (-.55, 1.0), (.55, 1.0), (.98, .60), (1.03, -1.1)]; rows = [L0 + dn * HW * a + up * (.0010 + HT * b) for a, b in sec]; C = Cage(); C.grid(np.array(rows), 'Gold'); Lb = np.linalg.norm(np.roll(L0, -1, 0) - L0, axis=1).sum(); C.par = np.c_[np.tile(np.cos(np.arange(K) / K * TAU), 6), np.tile(np.sin(np.arange(K) / K * TAU), 6), np.repeat(np.linspace(0, 1, 6), K)]
def trim(v, n, q): u = np.arctan2(q[:, 1], q[:, 0]) / TAU * np.round(Lb / .021) * .021; w = np.clip((q[:, 2] - .12) / .76, 0, 1); return v + n * (braid(u, w) * ss(0, .05, w) * ss(1, .95, w) - .0008)[:, None]
def up_out(C, ref): F = pad(C.f); V = np.array(C.v); T, _ = tris(F); c = V[T].mean(1); nn_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); C.f = C.f if (nn_ * ref(c)).sum() > 0 else [q[::-1] for q in C.f]
up_out(C, lambda c: np.tile([0, 0, 1.], (len(c), 1))); part('Binding', C, 4, orient=False, micro=trim)
# final review 1: the shirt collar lies open: a fold close round the neck, from it two flat wings out to the trim, a notch in front and at the nape. It was a standing ring
ab = np.abs(np.arctan2(L0[:, 0], -(L0[:, 1] - YN))); ip = lambda *y: np.interp(ab, [0, .28, .62, 1.05, 1.6, 2.2, 2.65, 2.95, math.pi], y); ctr = np.array([0, YN, 0]); dr_ = unit((L0 - ctr) * [1, 1, 0]); zz = lambda z: np.c_[0 * ab, 0 * ab, z]
z_t = ip(1.4470, 1.4610, 1.4830, 1.4960, 1.4985, 1.4980, 1.4930, 1.4770, 1.4600); rad = target_r(ab, z_t); reach = np.linalg.norm((L0 - ctr)[:, :2], axis=1) - HW; out_ = ip(.10, .50, .74, .66, .58, .60, .70, .40, .08); T0 = ctr + dr_ * (rad + .0050)[:, None] + zz(z_t)
re_ = rad + .0050 + np.maximum(reach - rad - .005, .004) * out_; tip = ctr + dr_ * re_[:, None] + zz(ip(1.4440, 1.4560, 1.4700, 1.4860, 1.4940, 1.4920, 1.4840, 1.4710, 1.4560)); base = L0 - dn * HW * .55 - up * .0035; mid = ctr + dr_ * (re_ - .0045)[:, None] + zz(tip[:, 2] - .0050)
inn = ctr + dr_ * np.minimum(rad + .0005, target_r(ab, z_t - .010) + .0030)[:, None] + zz(z_t - .008)
yoke = ctr + dr_ * (target_r(ab, z_t - .044) - .024)[:, None] + np.c_[0 * an, 0 * an, z_t - .046]      # stop A2: the shirt goes on inside the collar into the neck; without it one looks past the leaning neck into the empty tunic
C = Cage(); i = C.grid(np.array([base, mid, tip, T0, inn, yoke]), 'Blue'); C.crease(i[2], .55); C.crease(i[1], .35); up_out(C, lambda c: (c - ctr) * [1, 1, 0] * (c[:, 2:3] * 0 + 1)); C.par = np.c_[np.tile(np.cos(np.arange(K) / K * TAU), 6), np.tile(np.sin(np.arange(K) / K * TAU), 6), np.repeat(np.array([1.6, 1.05, 1, .35, 0, -.6]), K)]
F_ = pad(C.f); V_ = np.array(C.v); o_ = V_[F_[:K * 2, :3]].mean(1); n_ = np.cross(V_[F_[:K * 2, 1]] - V_[F_[:K * 2, 0]], V_[F_[:K * 2, 2]] - V_[F_[:K * 2, 0]])
if (n_ * (o_ - ctr) * [1, 1, 0]).sum() < 0: C.f = [q[::-1] for q in C.f]
def linen(v, n, q): u = np.arctan2(q[:, 1], q[:, 0]); w = q[:, 2]; o = ss(1.02, .97, w); d = (1 - w) * .052; h = -.0006 * g(d, .0055, .0011) + .0004 * g(d, .0055, .0007) * np.sin(u * .1 / .0034 * TAU) + .0014 * noise(u * 8, w * 2.4, 51, 7, .7, 1.8) + .0007 * noise(u * 24, w * 5, 53, 7, .7, 1.8); return v + n * (h * o)[:, None]
part('Collar', C, 4, orient=False, micro=linen)
print('CLOTH game', {k: len(tris(load(k).lf)[0]) for k in ('Doublet', 'Robe', 'Collar', 'Binding')})
if '--pic' in sys.argv:
    import shot; shot.COL |= {'Tunic': (.09, .21, .10), 'Gold': (.33, .17, .045), 'Lining': (.05, .08, .06), 'Blue': (.06, .10, .32), 'Mouth': (.1, .03, .03)}
    for low in (0, 1): ms = shot.parts(['Doublet', 'Robe', 'Collar', 'Binding', 'Skin', 'Cap'], low); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[k], box=None, h=1700)) for k in ('front', 'q', 'left', 'back')]), W / f'tmp/cloth{low}.png')
