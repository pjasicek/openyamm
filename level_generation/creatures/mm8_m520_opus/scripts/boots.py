# run inside garments.py: fur and hide boots: turned-down lined shaft, wrapped straps, laced instep, flat sole, bare toes
bo, cu, li, so_, st_, la = Part('Boot', HIDE), Part('BootCuff', HIDE), Part('BootIn', LINE), Part('Sole', SOLE), Part('Strap', STRAP), Part('Lace', STRAP); BT = {}
lw_ = sw['W'][:, [i for i, n in enumerate(bn_) if any(q in n for q in ('lowerleg', 'foot', 'toe'))]].sum(1)
for k, sg in (('L', 1), ('R', -1)):
    kn, an = J['lowerleg01.' + k], J['foot.' + k]; tn = J['toe3-1.' + k]; TF = Tree(v, t_[(lw_[t_].min(1) > .5) & (np.sign(v[t_][:, :, 0]).mean(1) == sg)]); fw = un((tn - an) * [1, 1, 0])
    top = kn + (an - kn) * .235; c = np.array([top, kn + (an - kn) * .4, kn + (an - kn) * .7, an + [0, 0, .035]]); L = Limb(c, fw, TF, n=160, S=96, rmax=.13, blur=(3, 3)); LL = L.len; side = np.array([-fw[1], fw[0], 0.])
    XB = float(np.interp(1, [0, 1], [0, LL])); zt = top[2]
    def rad(x, a, hi=False):
        """the outer side of the boot: thick wound hide with bulges between the straps"""
        u = x / LL; r = L.R(x, a); shaft = 1.; r = r * (1 - .0 * u); o = np.interp(u, [0, .2, .45, .65, .80, .9, .95, 1.], [.014, .021, .030, .034, .033, .033, .033, .032]); b = .0105 * np.sin(2 * PI * (u * 4.6 + .10 * np.sin(a * 1 + sg)) + .8 * np.sin(2 * a)) * ss(.12, .34, u) * ss(1., .8, u) + .0050 * np.sin(3 * a + 9 * u + sg) * shaft; o = o + b
        return np.maximum(r, L.R(np.minimum(x + .03, LL), a) * .0) + o
    def surf(x, a, off=0., hi=False): return push(L.point(x, a, rad(x, a, hi) + off).reshape(-1, 3), .006, TF, 2).reshape(np.broadcast(x, a).shape + (3,))
    WA = np.radians([0, 9, 27, 58, 88, 115, 138, 159, 180]); W0 = np.r_[0, PI / 14 + 2 * PI / 14 * np.arange(7), PI]
    def slice_(z, a, hi=False):
        """one level of the foot part: seen from outside inward, so that heel and instep are covered; in front it ends before the toes, which come out of it"""
        a = (a + PI) % (2 * PI) - PI; w = np.sign(a) * np.interp(np.abs(a), W0, WA); m_ = ss(.150, .080, z); w = w * m_ + a * (1 - m_); d = np.cos(w)[:, None] * fw + np.sin(w)[:, None] * side * SG; o = an * [1, 1, 0] + fw * np.interp(z, [.014, .05, .10, .16], [.052, .044, .018, 0.]) + [0, 0, z]; R = np.array([(.40 - np.nan_to_num(TF.ray(o + d * .40 + [0, 0, e], -d, .6)[0], nan=.36)) for e in (-.004, .006, .016)]).max(0); R = gaussian_filter(R, .02 * len(a), mode='wrap') if hi else R
        g = np.interp(z, [.014, .05, .10, .16], [.0175, .0175, .023, .030]) + .004 * np.sin(3 * w + 30 * z + sg) + .008 * ss(2.0, 2.7, np.abs(w)) * ss(.12, .07, z); R = R + g; tl = .150 + .008 * np.sin(5 * w + sg * 1.3) + .005 * np.sin(11 * w) + (.004 * np.sin(31 * w) if hi else 0); cw = np.cos(w); fo = (o - an) @ fw + R * cw; R = np.where(fo > tl, (tl - (o - an) @ fw) / np.maximum(cw, .05), R); return o + d * R[:, None]
    SG = 1 if np.cross(fw, side)[2] > 0 else -1; SG = SG * (1 if L.b[-1] @ side > 0 else -1); ZS = [.150, .118, .090, .064, .040, .0135]
    def build(S, us, zs, hi):
        a = np.linspace(0, 2 * PI, S, endpoint=False) + PI / S; rows = [surf(np.full(S, u * LL), a, 0, hi) for u in us]
        for z in zs: p = slice_(z, a, hi); t = ss(.165, .120, z); q = surf(np.full(S, LL * .999), a, 0, hi); q[:, 2] = z; rows.append(p * t + q * (1 - t))
        vv, ff = grid(np.array(rows), close_u=True, cap1=True); q = ff[2 * S]; n = np.cross(vv[q[1]] - vv[q[0]], vv[q[2]] - vv[q[0]]); ok = n @ (vv[q[0]] - L.at(np.array([us[2] * LL]))[0]) > 0; return vv, (ff if ok else [z[::-1] for z in ff])[:-S]      # the sole closes it below
    US = [.015, .13, .25, .37, .49, .61, .73, .85]
    vv, ff = build(14, US, ZS, False); bo.add('lo', vv, ff); BM = Tree(vv, tri(ff))
    if HI: vh, fh = build(140, np.linspace(.015, .88, 130), np.linspace(.158, .0135, 60), True); vh = vh + vnorm(vh, tri(fh)) * (worn(vh) + .6 * pelt(vh, .75, .7) * ss(.10, .16, vh[:, 2]))[:, None]; bo.add('hi', vh, fh)
    # the shaft's upper end: turned over outward, its ragged edge hanging; inside a dark lining that closes on the leg
    def cuff(S, hi):
        a = np.linspace(0, 2 * PI, S, endpoint=False) + PI / S; ed = .085 + .018 * np.sin(3 * a + 1.2 * sg) + .014 * np.sin(7 * a + 2) + (.010 * np.abs(noise(np.cos(a) * 6, np.sin(a) * 6, seed=43)) if hi else 0.); slant = .010 * np.cos(a + 2.4) + .006 * np.sin(2 * a); r0 = lambda x: L.R(np.full(S, x), a); R0 = rad(np.full(S, .10 * LL), a)
        fl = (lambda q: 0.); P_ = lambda x, r: L.point(x + slant, a, r)
        rows = [P_(np.full(S, .075), r0(.075) + .0012), P_(np.full(S, .010), r0(.010) + .0055), P_(np.full(S, -.010), r0(.0) + .0095), P_(np.full(S, -.013), np.maximum(R0 - .004, r0(0.) + .016) + fl(0)), P_(np.full(S, .010), R0 + .005 + fl(1))] + [P_(ed * q, R0 + .007 + .005 * q + .004 * np.sin(5 * a + 2) * q + fl(q * 5)) for q in ((.5, 1.) if not hi else np.linspace(.2, 1, 60))] + [P_(ed * .62, R0 - .004 + 0 * a)]; n_in = 2; return np.array(rows), n_in
    for kk, S_ in (('lo', 14),) + ((('hi', 160),) if HI else ()):
        rw, ni = cuff(S_, kk == 'hi'); vv, ff = grid(rw[ni - 1:], close_u=True); q = ff[3 * S_]; n = np.cross(vv[q[1]] - vv[q[0]], vv[q[2]] - vv[q[0]]); fl_ = n @ (vv[q[0]] - L.at(np.array([.02]))[0]) < 0; ff = [z[::-1] for z in ff] if fl_ else ff; vv = vv + vnorm(vv, tri(ff)) * pelt(vv, .12, 1.6)[:, None] if kk == 'hi' else vv; cu.add(kk, vv, ff); vv, ff = grid(rw[:ni], close_u=True); ff = [z[::-1] for z in ff] if fl_ else ff; li.add(kk, vv, ff)
    # sole: the outline of the whole foot with a margin, flat, a little thicker at the heel
    ft = v[(v[:, 2] < .045) & (np.sign(v[:, 0]) == sg) & (lw_ > .5)]; p2 = np.vstack([ft[:, :2]] + [slice_(z, np.linspace(0, 2 * PI, 96, endpoint=False))[:, :2] for z in (.0135, .035)]); side = side[:2]; q2 = np.c_[(p2 - an[:2]) @ fw[:2], (p2 - an[:2]) @ side]; ys = np.linspace(q2[:, 0].min() - .006, q2[:, 0].max() + .007, 9)
    def outline(n):
        yy = np.linspace(q2[:, 0].min(), q2[:, 0].max(), 40); lo = np.array([q2[np.abs(q2[:, 0] - y) < .012][:, 1].min() for y in yy]); hi = np.array([q2[np.abs(q2[:, 0] - y) < .012][:, 1].max() for y in yy]); lo, hi = gaussian_filter(lo, 1.5) - .0095, gaussian_filter(hi, 1.5) + .0095; y0, y1 = yy[0] - .007, yy[-1] + .008; pts = np.vstack([np.c_[yy, hi], [[y1, (hi[-1] * .7 + lo[-1] * .3)], [y1, (hi[-1] * .3 + lo[-1] * .7)]], np.c_[yy, lo][::-1], [[y0, lo[0] * .7 + hi[0] * .3], [y0, lo[0] * .3 + hi[0] * .7]]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1))]; x = np.linspace(0, d[-1], n, endpoint=False); w = np.vstack([pts, pts[:1]]); return np.c_[np.interp(x, d, w[:, 0]), np.interp(x, d, w[:, 1])]
    for kk, n in (('lo', 20),) + ((('hi', 260),) if HI else ()):
        q = outline(n); c_ = q.mean(0); W3 = lambda q, z: np.c_[an[:2] + q[:, :1] * fw[:2] + q[:, 1:] * side, np.full(len(q), z)]; e = (lambda z: q if kk == 'lo' else c_ + (q - c_) * (1 + .004 * noise(q[:, 0] * 90, q[:, 1] * 90, z * 260, seed=45))[:, None]); rows = [W3(c_ + (q - c_) * .985, 0.)] + [W3(e(z), z) for z in ((.003, .0135) if kk == 'lo' else (.002, .005, .0075, .0085, .011, .0135))] + [W3(c_ + (q - c_) * .955, .0165)]; vv, ff = grid(rows, cap0=True, cap1=True); so_.add(kk, vv, outward(vv, ff))
    # straps: flat bands wound round shaft and ankle, crossing; laces over the instep
    aa = np.linspace(0, 2 * PI, 200, endpoint=False)
    def band(part, x, w, th, n, off):
        for kk, nn in (('lo', n),) + ((('hi', 200),) if HI else ()):
            i = (np.linspace(0, 200, nn, endpoint=False) + (200 / 28 if nn == 14 else 0)).round().astype(int) % 200; rows = []
            for dx, o in ((-1, -.013), (-.86, th), (.86, th), (1, -.013)) if kk == 'lo' else ((-1, -.003), (-1, th * .7), (-.85, th), (-.7, th * .78), (0, th * .9), (.7, th * .78), (.85, th), (1, th * .7), (1, -.003)): xx = x + dx * w; r = np.max([rad(xx + e, aa) for e in (-.006, 0, .006)], 0); p = L.point(xx, aa, r + off + o); rows.append(p[i])
            vv, ff = grid(np.array(rows), close_u=True); q = ff[nn + 1]; nrm = np.cross(vv[q[1]] - vv[q[0]], vv[q[2]] - vv[q[0]]); ff = ff if nrm @ (vv[q[0]] - L.at(np.array([x.mean()]))[0]) > 0 else [z[::-1] for z in ff]; part.add(kk, vv, ff)
    for u, am, p0 in ((.46, .055, .5), (.58, -.060, 1.1), (.78, .045, 0.), (.90, -.03, 2.)): band(st_, LL * (u + am * np.cos(aa - p0 * sg)), .0125, .0036, 11, .0020)
    side3 = np.r_[side, 0.]
    dn = un(-fw * .75 + np.array([0, 0, -.66])); al = un(fw * .66 + np.array([0, 0, -.75])); c0 = an * [1, 1, 0] + fw * .085 + [0, 0, .135]
    for f0, f1, s_ in ((-.030, .004, 1), (-.030, .004, -1), (.012, .046, 1), (.012, .046, -1)):      # laced over the instep, laid on from the front above
        q = np.linspace(-1, 1, 24); o = c0 - dn * .4 + al * (f0 + (f1 - f0) * (q + 1) / 2)[:, None] + side3 * (.036 * q * s_)[:, None]; h = BM.ray(o, dn, 1.)[0]; assert np.isfinite(h).all(), ('lace beside the boot', h.round(3)); h = gaussian_filter(h, 1.5, mode='nearest') - .0030; cord(la, o + dn * h[:, None], .0044, 6, 3, -dn, tw=0, strands=2, nhi=60, Shi=10)
    BT[k] = dict(c=c.tolist() if 0 else L.c.tolist(), top=top.tolist())
[p.done() for p in (bo, cu, li, so_, st_, la)]
