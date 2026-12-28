# run inside garments.py: hair, beard and brow. The hair grows out of the scalp in a ragged horseshoe that climbs behind the ears, lies on the nape and the shoulders in matted, wavy clumps of
# uneven length and leaves the ears free; the beard grows on cheek and jaw from the temple in front of the ear and hangs to the collar bones; the brow is one short thick block over the eye.
# The game mesh and the detailed mesh are the same functions, sampled coarse and fine; the detailed one has wavy locks laid over one another on top. Chains: Hair A..C (behind), Lock L/R (beard).
HC = np.array([0., -.045, 1.66])                                   # middle of the skull
_AZ, _ZT = np.arange(-180, 181, 3.), np.linspace(1.535, 1.735, 41); _A, _Z = np.meshgrid(np.radians(_AZ), _ZT, indexing='ij'); _d = np.stack([np.sin(_A), np.cos(_A), 0 * _A], -1).reshape(-1, 3); _o = np.c_[np.zeros(len(_d)), np.full(len(_d), HC[1]), _Z.ravel()]; SKR = .4 - np.nan_to_num(T.ray(_o + _d * .4, -_d, .5)[0], nan=.3).reshape(_A.shape)
for s_ in (1, -1):                                                 # the skull without its ears
    i_ = np.flatnonzero((_AZ * s_ > 90) & (_AZ * s_ < 136)); e_ = np.array([i_[0], i_[-1]]); q_ = SKR[i_]; w_ = ss(1.690, 1.676, _ZT); SKR[i_] = q_ + (np.stack([np.interp(_AZ[i_], np.sort(_AZ[e_]), SKR[np.sort(e_), j]) for j in range(len(_ZT))], 1) - q_) * w_
SKR = gaussian_filter(SKR, (.6, .6))
def skr(az, z):
    """radius of the head round the upright axis at the azimuth az (degrees, 0 = behind, + = his left)"""
    return map_coordinates(SKR, [(np.asarray(az, float) + 180) / 3., np.clip((np.asarray(z, float) - _ZT[0]) / (_ZT[1] - _ZT[0]), 0, len(_ZT) - 1)], order=1)
def cyl(az, q, z): a = np.radians(az); a, q, z = np.broadcast_arrays(a, q, z); return np.stack([np.sin(a) * q, HC[1] + np.cos(a) * q, z], -1)
def locks(u, w, seed, L, B, amp, lam, H, n, lay=1.):
    """wavy locks over the sheet (u across, w along, metres): each rises out of the ones above it, swings to and fro and ends in a point. Height in metres; strands inside every lock"""
    rg = np.random.default_rng(seed); u, w = np.broadcast_arrays(np.asarray(u, float), np.asarray(w, float)); h = np.zeros(u.shape); D = np.zeros(u.shape); I = np.zeros(u.shape); u0, u1, w0, w1 = u.min(), u.max(), w.min(), w.max(); w_ = np.sort(rg.uniform(w0 - .75 * L, w1 - .15 * L, n)); w_[: n // 6] = w0 - rg.uniform(0, .02, n // 6)
    for i in range(n):
        l, b, a, c = L * rg.uniform(.65, 1.35), B * rg.uniform(.65, 1.4), amp * rg.uniform(.5, 1.4), rg.uniform(u0, u1); lm, ph, dr, hh = lam * rg.uniform(.8, 1.3), rg.uniform(0, 2 * PI), rg.normal(0, .10), H * rg.uniform(.65, 1.); t = (w - w_[i]) / l; m_ = (t > 0) & (t < 1) & (np.abs(u - c) < a + b + abs(dr) * l + .004)
        if not m_.any(): continue
        tt = t[m_]; x = u[m_] - c - a * np.sin(2 * PI * tt * l / lm + ph) * ss(0, .3, tt) - dr * tt * l; r = x / (b * np.interp(tt, [0, .12, .55, .85, 1], [.55, 1, .9, .5, .02])); g = np.clip(1 - np.abs(r) ** 2.2, 0, None) ** .55 * hh * np.interp(tt, [0, .30, .85, 1], [.25, .85, 1, .55]) + lay * H * .45 * (np.abs(r) < 1) * tt; k_ = g > h[m_]; o = h[m_]; o[k_] = g[k_]; h[m_] = o; o = D[m_]; o[k_] = x[k_]; D[m_] = o; o = I[m_]; o[k_] = i + 1; I[m_] = o
    return h + H * (.13 * noise(D * 420 + I * 7.3, w * 26, seed=7) + .08 * noise(D * 900 + I * 3.1, w * 40, seed=8)) * (I > 0)
LINE_ = lambda az: np.interp(np.abs(az), [0, 25, 50, 74, 92, 106, 120, 140], [1.712, 1.720, 1.729, 1.721, 1.704, 1.696, 1.694, 1.698]) + .0075 * noise(np.asarray(az) * .13, seed=1) + .0045 * noise(np.asarray(az) * .33, seed=2)
def ground(p): t = TB.ray(np.c_[p[:, :2], np.full(len(p), 1.58)], (0, 0, -1), 1.)[0]; return np.where(np.isfinite(t), 1.58 - np.nan_to_num(t), 1.40)
AE = 89.; WL = np.array([15, 27, 12, 30, 17, 24, 11, 28, 19, 25.]); WL *= 2 * AE / WL.sum(); BD = np.r_[-AE, -AE + np.cumsum(WL)]; LEN = np.array([.004, -.020, .016, -.026, .002, -.012, .018, -.028, .006, -.010])
BD2 = np.r_[-AE, (BD[1:] + BD[:-1]) / 2 + np.array([2, -3, 2, 1, -2, 3, -1, 2, -2, 1.]), AE]; WL2 = np.diff(BD2); LEN2 = np.array([.0, -.016, .004, -.034, -.002, -.022, .006, -.038, -.004, -.018, .0])
def lock(az, B, W): i = np.clip(np.searchsorted(B, az, 'right') - 1, 0, len(W) - 1); return i, np.clip((az - B[i]) / W[i] * 2 - 1, -1, 1)
FLR = lambda az: .026 + .022 * ss(45, 85, np.abs(np.asarray(az, float))) + .046 * np.clip(np.cos(np.radians(az)), 0, 1) ** 1.3
_ag = np.linspace(-AE, AE, 107); _q1 = skr(_ag, 1.60) + FLR(_ag); _z1 = np.maximum(np.interp(np.abs(_ag), [0, 60, 89], [1.522, 1.528, 1.525]), gaussian_filter(ground(cyl(_ag, _q1, 0.)), 2) + .022)
def hair(az, s, fine=False, under=False):
    """point of the mass: az along the hairline, s from the root to the tips"""
    az, s = np.broadcast_arrays(np.asarray(az, float), np.asarray(s, float)); B_, W_, N_ = (BD2, WL2, LEN2) if under else (BD, WL, LEN); i, t = lock(az, B_, W_); e = np.clip((AE - np.abs(az)) / 9., 0, 1); s0 = s; s = s * (1 - (.10 + .16 * (np.sin(i * 2.4 + (1.3 if under else 0)) > 0)) * np.abs(t) ** 3.2 * ss(.2, 1, s)); ph = np.array([.3, 2.1, 4.0, 5.2, 1.2, 3.1, .8, 2.7, 4.6, 5.9, 1.7])[i]
    a = az + (7.0 * noise(az * .045, s * 2.6, seed=3) * ss(.05, .6, s) + 4.2 * np.sin(6.6 * s + ph) * ss(.12, .5, s) * (1 - np.abs(t) ** 3 * .5)) * e; z0 = LINE_(az); q0 = skr(az, z0); z1 = np.interp(az, _ag, _z1) + N_[i] * (1 - np.abs(t)); q1 = np.interp(az, _ag, _q1); h = z0 - z1
    B = [(1 - s) ** 3, 3 * (1 - s) ** 2 * s, 3 * (1 - s) * s * s, s ** 3]; q = B[0] * q0 + B[1] * (q0 + .024 * (.35 + .65 * e)) + B[2] * (q1 - .008) + B[3] * (q1 + .002); z = B[0] * z0 + B[1] * (z0 - .24 * h) + B[2] * (z1 + .38 * h) + B[3] * z1
    g = ss(.0, .18, s); q = np.maximum(q, skr(a, z) + (.012 * ss(0, .35, s) + .002 * g) * (.45 + .55 * e) - .0025 * (1 - g)); rel = ss(.05, .6, s); q = q + rel * (.0190 * (1 - np.abs(t) ** 2.2) - .0090) * (.4 + .6 * e) + .0085 * noise(az * .08, s * 3.4, seed=5) * ss(.08, .45, s) + .0050 * np.sin(8.2 * s + ph * 1.7) * ss(.25, .7, s) * e - (.0095 if under else 0)
    if fine: q = q - .0035 * ss(0, .1, s0) + locks(np.radians(az) * .150, s0 * .20, 61 if under else 60, .120, .0085, .0080, .064, .0080, 320) * ss(0, .06, s0) * (.5 + .5 * e); z = z - .012 * np.abs(noise(az * .9, seed=8)) * ss(.8, 1, s0)
    return cyl(a, q, z)
def rows_in(az, r1):
    """the underside: from the tips back up to the neck, closed there"""
    n = len(az); c = (r1 - HC) * [1, 1, 0]; q = np.linalg.norm(c, axis=1); d = c / q[:, None]; m_ = r1 - d * .011 + [0, 0, .004]; top = cyl(az, skr(az, 1.575) - .004, np.full(n, 1.590)); mid = r1 * .45 + top * .55 - d * .004; return [m_, mid, top]
def put(part, rows, at, hint, k='lo', ends=False, by=3):
    vv, ff = grid(np.array(rows), close_u=False); q = tri(ff); m_ = q.max(1) < np.shape(rows)[1] * by; nr = np.cross(vv[q[:, 1]] - vv[q[:, 0]], vv[q[:, 2]] - vv[q[:, 0]]); ff = ff if (nr[m_] * hint(vv[q[m_]].mean(1))).sum() > 0 else [x[::-1] for x in ff]
    if ends:                                                   # both side edges closed, so that nobody looks between the outer and the inner side
        m, n = np.shape(rows)[:2]; ff = [list(x) for x in ff]
        for c0, c1 in ((0, 1), (n - 1, n - 2)):
            c = np.arange(m) * n + c0; way = vv[c].mean(0) - vv[np.arange(m) * n + c1].mean(0); T_ = [[c[m - 1], c[i], c[i + 1]] for i in range(m - 2)]; nr = sum(np.cross(vv[b] - vv[a], vv[d] - vv[a]) for a, b, d in T_); ff += T_ if nr @ way > 0 else [x[::-1] for x in T_]
    part.add(k, vv, ff, at)
rad = lambda p: un((p - HC) * [1, 1, 0]); hp = Part('Hair', HAIR); at_ = lambda R_, anc: np.concatenate([np.c_[anc if anc is not None else r, r[:, 0], 0 * r[:, 0]] for r in R_])
for k, az, S_ in (('lo', np.sort(np.r_[BD, (BD[1:] + BD[:-1]) / 2 + np.array([1, -2, 1.5, -2.5, 2, -1, 1, 2, -1.5, 0])]), (0, .10, .30, .54, .78, 1.)),) + ((('hi', np.linspace(-AE, AE, 1200), np.linspace(0, 1, 260)),) if HI else ()):
    S2, A2 = np.meshgrid(S_, az, indexing='ij'); R_ = list(hair(A2, S2, fine=k == 'hi')); R_ += rows_in(az, R_[-1]); put(hp, R_, at_(R_, cyl(az, skr(az, 1.62), 1.62)) if k == 'lo' else None, rad, k, True)
# a second, longer layer under it: only its uneven points show below and between those of the first
for k, az, S_ in (('lo', np.sort(np.r_[BD2, (BD2[1:] + BD2[:-1]) / 2]), (.45, .75, 1.)),) + ((('hi', np.linspace(-AE, AE, 1000), np.linspace(.45, 1, 130)),) if HI else ()):
    S2, A2 = np.meshgrid(S_, az, indexing='ij'); R_ = list(hair(A2, S2, fine=k == 'hi', under=True)); r1 = R_[-1]; R_.append(r1 - rad(r1) * .009 + [0, 0, .004]); R_.append(R_[0] - rad(R_[0]) * .001); put(hp, R_, at_(R_, cyl(az, skr(az, 1.62), 1.62)) if k == 'lo' else None, rad, k, True)
# single clumps on it, each with its own swing: they break the outline behind the ears, over the shoulders and at the nape
for a0, a1, s0_, s1_, w, th, ln, up_ in ((74, 80, .24, 1.10, .0200, .0100, .5, .010), (-72, -79, .34, 1.16, .0210, .0105, -.5, .012), (50, 57, .18, 1.02, .0210, .0100, .5, .008), (-46, -40, .26, 1.13, .0220, .0100, -.4, .012), (24, 14, .34, 1.20, .0215, .0100, .5, .010), (-12, -23, .20, 1.06, .0220, .0105, -.5, .011), (3, 8, .50, 1.12, .0190, .0095, .4, .009)):
    tq_ = np.linspace(0, 1, 5); az_ = a0 + (a1 - a0) * tq_ + 4.5 * np.sin(5.5 * tq_ + a0); q_ = s0_ + (s1_ - s0_) * tq_; c = hair(np.clip(az_, -AE + 2, AE - 2), np.minimum(q_, 1.)); n_ = rad(c); c = c + n_ * (th * np.array([-.95, -.45, -.15, .05, .20]) + up_ * tq_ ** 3)[:, None]; c[:, 2] -= np.maximum(q_ - 1, 0) * .17; c[:, 2] = np.maximum(c[:, 2], ground(c) + .010); clump(hp, c, n_, w, th, anchor=cyl(float(a0), skr(float(a0), 1.62), 1.62).ravel(), uv=(c[-1, 0], 0, 1), lean=ln, rings=4, root=.6, crest=.55, curl=.45)
# over the ears it runs on to the temples, thin at its upper edge, ragged at its lower one
for s in (1, -1):
    aa_ = np.array([80, 89, 95, 103, 109, 117, 122, 128, 134, 141.]) + (0 if s > 0 else np.array([0, 2, -1, 2, 3, -2, 1, 2, 0, 0.])); zb = np.array([1.630, 1.648, 1.640, 1.662, 1.655, 1.645, 1.664, 1.642, 1.652, 1.690]) if s > 0 else np.array([1.634, 1.640, 1.661, 1.652, 1.640, 1.660, 1.664, 1.650, 1.640, 1.688])
    for k, a in (('lo', aa_),) + ((('hi', np.linspace(80, 141, 320)),) if HI else ()):
        low = np.interp(a, aa_, zb) + (.004 * noise(a * .6, seed=16 + s) if k == 'hi' else 0); g = np.array([0, .14, .45, .80, 1., .92]) if k == 'lo' else np.linspace(0, 1, 90); o = np.interp(g, [0, .14, .45, .80, 1], [-.0015, .0030, .0080, .0105, .0045]); G2, A2 = np.meshgrid(g, a, indexing='ij'); e_ = np.interp(A2, [80, 90, 130, 141], [.35, 1, 1, .15]) * (1 + .45 * np.sin(A2 * .31 + 1.7 * s)); Z2 = LINE_(s * A2) * (1 - G2) + low[None] * G2; o2 = o[:, None] * np.where(o[:, None] > 0, e_, 1)
        if k == 'lo': o2[-1] = -.001; Z2[-1] += .002
        else: o2 = o2 + (locks(np.radians(A2) * .115 + G2 * .014, G2 * .040, 63 + s, .055, .0062, .0030, .040, .0045, 130) - .0012) * ss(0, .15, G2)
        R_ = list(cyl(s * A2, skr(s * A2, np.maximum(Z2, 1.655)) + o2, Z2)); put(hp, R_, np.concatenate([np.c_[r, r[:, 0], 0 * a] for r in R_]) if k == 'lo' else None, rad, k)
    # strands of their own length and swing on it; two lie over the top of the ear
    for a0, a1, z0_, z1_, off, w, th, ln in (((97, 91, 1.692, 1.622, .0175, .0088, .0060, .4), (108, 104, 1.690, 1.632, .0165, .0074, .0052, -.4), (119, 124, 1.692, 1.640, .0060, .0080, .0056, .5), (88, 82, 1.694, 1.640, .0090, .0092, .0062, -.3)) if s > 0 else ((101, 107, 1.692, 1.618, .0180, .0084, .0058, -.4), (92, 90, 1.694, 1.636, .0120, .0090, .0060, .4), (114, 110, 1.690, 1.648, .0120, .0070, .0050, .3), (127, 121, 1.690, 1.632, .0055, .0082, .0056, -.5))):
        tq_ = np.linspace(0, 1, 5); az_ = s * (a0 + (a1 - a0) * tq_ + 2.2 * np.sin(4.6 * tq_ + a0)); z_ = z0_ + (z1_ - z0_) * tq_; c = cyl(az_, skr(az_, np.maximum(z_, 1.655)) + .0075 + off * np.sin(PI * np.clip(tq_, 0, 1) * .62) ** 1.3, z_); n_ = rad(c); d_, _, k_, _, nn_ = T.near(c, 1.); sg_ = np.where(((c - k_) * nn_).sum(1) < 0, -d_, d_); c = c + n_ * np.maximum(.0045 - sg_, 0)[:, None]; clump(hp, c, n_, w, th, anchor=cyl(float(s * a0), skr(float(s * a0), 1.62), 1.62).ravel(), uv=(c[0, 0], 0, 0), lean=ln, rings=3, root=.6, crest=.5, curl=.40)
hp.done()
# the beard: u across from the edge at the ear to the edge on the cheek (0..1 outer side, 1..2 inner side), q down
bp = Part('Whisker', HAIR); QS = np.array([0, .10, .22, .35, .48, .60, .72, .86, 1.]); QZ = np.array([1.690, 1.672, 1.642, 1.606, 1.568, 1.534, 1.500, 1.464, 1.434]); YB = np.array([-.124, -.114, -.1115, -.110, -.100, -.080, -.078, -.090, -.108]); YF = np.array([-.140, -.151, -.163, -.175, -.183, -.188, -.191, -.190, -.180]); QT = np.array([.0015, .0070, .0120, .0160, .0205, .0250, .0280, .0260, .0120])
gy, gz = np.linspace(-.200, -.060, 57), np.linspace(1.500, 1.710, 64); Y2, Z2 = np.meshgrid(gy, gz, indexing='ij'); BX = {}
for s in (1, -1): x_ = .30 - T.ray(np.stack([0 * Y2 + s * .30, Y2, Z2], -1).reshape(-1, 3), (-s, 0, 0), .5)[0].reshape(Y2.shape); x_ = np.where(np.isfinite(x_), np.nan_to_num(x_), .05); BX[s] = gaussian_filter(np.minimum(x_, np.interp(Z2, [1.50, 1.54, 1.60, 1.70], [.112, .114, .116, .114])), (1.2, 1.2))
def beard(s, u, q, fine=False):
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float)); out = u <= 1; x = np.where(out, u, 2 - u); f = lambda a: np.interp(q, QS, a); jag = .16 * noise(q * 9, x * 0 + 3 + s, seed=17) * (1 - np.abs(2 * x - 1)) ** 0
    x2 = x + np.where(x < .5, -jag, jag * 1.2) * (2 * x - 1) ** 2 * .45; tip = .20 * np.cos(2.5 * PI * x + .8 * s) ** 2; z = f(QZ) + np.where(out, (.046 * (tip / .20 - .45)) * ss(.62, 1, q), .012 * ss(.6, 1, q)); y = f(YB) * (1 - x2) + f(YF) * x2; y = y + (.0060 * np.sin(q * 17 + x * 3 + s) + .004 * noise(q * 5, x * 3, seed=18)) * ss(.2, .6, q); y = np.maximum(y, np.interp(z, [1.50, 1.53, 1.60, 1.66], [-.196, -.183, -.180, -.170]))
    xj = map_coordinates(BX[s], [np.clip((y + .200) / .0025, 0, 56), np.clip((z - 1.500) / (.210 / 63), 0, 63)], order=1); hang = ss(1.535, 1.490, z); xh = np.interp(z, [1.41, 1.46, 1.51], [.092, .101, .107]) - .55 * np.maximum(-.150 - y, 0) - .30 * np.maximum(y + .110, 0); bx = xj * (1 - hang) + xh * hang; c = np.stack([s * bx, y, z], -1); dr = un(np.stack([np.full(z.shape, s * .93), -.20 - 1.1 * np.clip(x - .5, 0, 1) * ss(.3, .7, q), 0 * z - .05], -1)); th = f(QT) * np.clip(1 - np.abs(2 * x - 1) ** 2.6, 0, 1) ** .8
    lob = 1 + .26 * np.cos(2 * PI * (2.4 * x + .25 * np.sin(q * 7 + s)) + s) + .22 * noise(q * 6, x * 2.5 + 9 * s, seed=12); o = np.where(out, th * lob, -f(np.array([.002, .003, .003, .003, .004, .008, .022, .018, .006])) * (1 - (2 * x - 1) ** 2) * 1.5 - .002)
    if fine: o = o + np.where(out, (locks(x * .062, q * .285, 70 + s, .080, .0066, .0056, .046, .0064, 210, .8) - .0028) * np.clip(1 - np.abs(2 * x - 1) ** 8, 0, 1) * ss(0, .06, q), -.6 * locks(x * .062, q * .285, 75 + s, .080, .0070, .0050, .046, .0055, 150, .8) * ss(.62, .72, q))
    return c + dr * o[..., None]
def lay(p, gap):          # the outer side stays over the cheek
    sh = p.shape; q = p.reshape(-1, 3); d, _, k_, _, n_ = T.near(q, 1.); sg = np.where(((q - k_) * n_).sum(1) < 0, -d, d); return (q + n_ * np.maximum(np.asarray(gap).ravel() - sg, 0)[:, None]).reshape(sh)
tz = lambda z: np.clip((1.512 - z) / .092, 0, 1.2)
for s in (1, -1):
    for k, U_, S_ in (('lo', np.r_[0, .15, .32, .50, .68, .85, 1, 1.33, 1.67], QS),) + ((('hi', np.r_[np.linspace(0, 1, 230), np.linspace(1.01, 1.99, 100)], np.linspace(0, 1, 330)),) if HI else ()):
        U2, S2 = np.meshgrid(U_, S_); p = beard(s, U2, S2, k == 'hi'); ou = (U2 > .01) & (U2 < .99) & (p[..., 2] > 1.505); g_ = np.where(ou, .0050 * ss(0, .1, S2), -9); p = np.where(ou[..., None], lay(p, g_), p); vv, ff = grid(p, close_u=True, cap0=False, cap1=True); q = tri(ff); n_ = np.cross(vv[q[:, 1]] - vv[q[:, 0]], vv[q[:, 2]] - vv[q[:, 0]]); o_ = vv[q].mean(1) - np.repeat(p.mean(1), 1, 0)[np.minimum(q.min(1) // len(U_), len(S_) - 1)]; ff = ff if (n_ * o_).sum() > 0 else [x[::-1] for x in ff]; bp.add(k, vv, ff, np.c_[vv, np.full(len(vv), s), tz(vv[:, 2])])
    for u0, u1, q0, q1, w, th, ln in ((.18, .06, .52, 1.00, .0140, .0095, .5), (.52, .60, .58, 1.10, .0165, .0105, -.4), (.84, .92, .50, 1.03, .0145, .0095, .4), (.80, .88, .26, .64, .0120, .0065, -.5)):
        q = np.linspace(q0, q1, 5); u = np.linspace(u0, u1, 5) + .05 * np.sin(np.linspace(0, 5, 5) + s + u0 * 9); c = beard(s, np.clip(u, .02, .98), np.minimum(q, 1.)); n_ = un(np.array([s * .9, -.42, 0])); c = c + n_ * (th * np.array([-.6, .15, .40, .45, .2]))[:, None]; c[:, 2] -= np.maximum(q - 1, 0) * .26; clump(bp, c, n_, w, th, anchor=c[0], uv=(s, 0, 1), lean=ln * s, rings=3, root=.6, crest=.5, curl=.42); bp.at[-1][:, 4] = tz(bp.q['lo'][0][-1][:, 2])
    CH[f"Lock{'L' if s > 0 else 'R'}"] = ['B_Head', [[s * .104, -.146, 1.505], [s * .100, -.152, 1.462], [s * .090, -.156, 1.418]]]
bp.done()
# the brow: a short thick block of bristles right over the eye, hardly wider than it, round in front, set on the bare forehead
from scipy.interpolate import CubicSpline as CS_
XB = .063; wp = Part('Brow', HAIR); B0 = np.array([[-XB, 1.681], [-.050, 1.6905], [-.026, 1.6975], [0, 1.6955], [.026, 1.6970], [.050, 1.6915], [XB, 1.683]]); JX = np.array([-XB, -.054, -.041, -.027, -.013, 0, .013, .027, .041, .054, XB]); JLO = 1e-3 * np.array([1.5, -3.2, 1.2, -2.4, .8, -1.6, 1.6, -2.8, 1.0, -3.4, 2.0]); JUP = 1e-3 * np.array([-1, 2.4, -1.8, 1.6, -2.2, 1.2, 2.2, -1.8, 1.8, -2.0, 1.0]); xb = np.linspace(-XB, XB, 61); PCH = (xb, CS_(B0[:, 0], B0[:, 1])(xb))
def bw(x, dz=0.): x = np.asarray(x, float); z = np.interp(x, *PCH) + dz; y = T.ray(np.stack([x + 3e-4, 0 * x - 1., z], -1).reshape(-1, 3), (0, 1, 0), 2.)[0].reshape(x.shape) - 1; p = np.stack([x, y, z], -1); return p, T.near(p.reshape(-1, 3), 1.)[4].reshape(p.shape)
def brow(x, b, fine=False):
    """b from 0 at the lower edge to 1 at the upper edge"""
    x, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(b, float)); m_ = np.minimum(np.abs(x) / XB, 1); h = .0205 * (.36 + .64 * (1 - m_ ** 3.5)); th = .0275 * (.50 + .55 * np.exp(-(x / .040) ** 2)) * np.clip(1 - m_ ** 5, 0, 1) ** .7; a = 2 * b - 1; p, n = bw(x, a * h * .95 + .0022 * noise(x * 110, b * 2, seed=14) + np.interp(x, JX, JLO) * np.clip(-a, 0, 1) + np.interp(x, JX, JUP) * np.clip(a, 0, 1)); n = un(gaussian_filter(n, (0, 1.2, 0)) if n.ndim == 3 else n); n = un(n * [1, 1, .1] + [0, -.35, -.06]); o = th * np.clip(1 - np.abs(a) ** 2.8, 0, 1) ** .62 * (1 + .22 * noise(x * 80, b * 1.8, seed=15)) - .0085 * (np.abs(a) > .985) - .0055 * ss(.96, 1, m_)
    if fine: o = o + (locks(np.where(x > 0, 1, -1) * 0 + b * .062 + .10 * np.abs(x), np.abs(x) + .2 * (x < 0), 80, .034, .0040, .0016, .05, .0052, 150) - .0018) * np.clip(1 - np.abs(a) ** 8, 0, 1) * np.clip(1 - m_ ** 8, 0, 1)
    return p + n * o[..., None] + np.array([0, 0, -1.]) * (np.maximum(o, 0) * .16)[..., None]
for k, X_, B_ in (('lo', np.array([-XB, -.054, -.041, -.027, -.013, 0, .013, .027, .041, .054, XB]), np.array([0, .10, .34, .64, .90, 1.])),) + ((('hi', np.linspace(-XB, XB, 460), np.linspace(0, 1, 160)),) if HI else ()):
    U2, B2 = np.meshgrid(X_, B_); p = brow(U2, B2, k == 'hi'); put(wp, p, np.c_[p.reshape(-1, 3), np.zeros((p.size // 3, 2))] if k == 'lo' else None, lambda q: np.array([0, -1., 0]), k, by=9999)
for x0, x1, b0, b1, w, th in ((.034, .072, .72, .50, .0085, .0065), (.040, .066, .28, .02, .0075, .0060), (-.036, -.074, .40, .16, .0090, .0065), (-.038, -.066, .80, .78, .0078, .0060)):
    tq_ = np.linspace(0, 1, 4); x_ = x0 + (x1 - x0) * tq_; c = brow(np.clip(x_, -XB * .97, XB * .97), np.clip(b0 + (b1 - b0) * tq_, .1, .9)); c[:, 0] = x_; c[:, 2] += np.maximum(b0 + (b1 - b0) * tq_ - .9, 0) * .030; c[:, 1] += np.array([.007, .001, -.0005, .002]); clump(wp, c, np.array([0, -1., .1]), w, th, anchor=c[0], lean=.1, rings=2, root=.7, crest=.5, curl=.35)
wp.done()
CH['HairA'] = ['B_Head', [[.092, .035, 1.612], [.122, .070, 1.566], [.138, .088, 1.520]]]; CH['HairB'] = ['B_Head', [[0, .080, 1.612], [0, .122, 1.564], [0, .150, 1.518]]]; CH['HairC'] = ['B_Head', [[-.092, .035, 1.612], [-.122, .070, 1.566], [-.138, .088, 1.520]]]
