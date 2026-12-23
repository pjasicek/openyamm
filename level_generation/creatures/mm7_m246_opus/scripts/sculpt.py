"""Face and bare-arm shapes after the HD master, as displacement fields over the subdivided body. Used by skin.py (sculpt) and low.py (where
the game mesh needs its edges). Face coordinates: ax = |x|, u = height over the eye line. exec'd after helpers.py."""
G1 = lambda a, c, w: np.exp(-((a - c) / w) ** 2)
FOLD = np.array([(.0275, -.034), (.0340, -.048), (.0400, -.066), (.0420, -.080)])          # nasolabial fold, wing of the nose to beside the mouth
WING = (.0225, -.0430)
def brow(ax): return .0110 + .0075 * ss(.015, .046, ax) - .0060 * ss(.048, .066, ax)       # lower edge of the brow before the sculpt
def lipline(ax): return -.0780 - .0074 * ss(.012, .036, ax)
def poly_d(ax, u, L):
    """Distance to a polyline and the side (+ = towards the cheek)."""
    best = np.full(len(ax), 9.); side = np.zeros(len(ax)); q = np.c_[ax, u]
    for a, b in zip(L[:-1], L[1:]):
        d = b - a; t = np.clip(((q - a) @ d) / (d @ d), 0, 1); e = q - (a + np.outer(t, d)); r = np.linalg.norm(e, axis=1); m = r < best; best[m] = r[m]; side[m] = np.sign(e[:, 0] * -d[1] + e[:, 1] * d[0])[m]
    return best, side
def sculpt_face(v, n, EZ, EY):
    x, y, z = v.T; ax, u = np.abs(x), z - EZ; s = np.sign(x); fr = ss(EY + .075, EY + .030, y) * ss(.095, .075, ax) * ss(-.150, -.125, u); D = np.zeros_like(v); f = np.zeros(len(v))
    # brows: down and together at the inner end, a heavy ridge that overhangs the eye
    b = brow(ax); h = u - b - .003; w = np.exp(-(h / np.where(h > 0, .016, .0085)) ** 2) * ss(.003, .012, ax) * ss(.074, .056, ax); D[:, 2] -= w * (.0092 - .0070 * ss(.018, .052, ax)); D[:, 1] -= w * (.0052 - .0022 * ss(.028, .056, ax)); D[:, 0] -= s * w * .0030 * G1(ax, .021, .012)
    g = G1(ax, 0, .010) * G1(u, .008, .011); D[:, 2] -= .0050 * g; D[:, 1] -= .0025 * g
    # upper lid cuts the eyeball on a slant, the lower lid rises a little, a bag below
    w = G1(ax, .038, .018) * ss(-.0045, .0015, u) * ss(.012, .006, u); D[:, 2] -= w * (.0046 - .0034 * ss(.024, .052, ax)); w = G1(ax, .038, .017) * G1(u, -.0115, .0045); D[:, 2] += .0022 * w; f += .0016 * G1(ax, .036, .014) * G1(u, -.0185, .0040) - .0016 * G1(ax, .036, .015) * G1(u, -.0255, .0028)
    # nose: broad, clear wings with a crease round them, nostrils
    r = np.hypot((ax - WING[0]) / 1.0, (u - WING[1]) / 1.05); a = np.arctan2(u - WING[1], ax - WING[0]); f += 0.0032 * np.exp(-(r / .0088) ** 2) - .0030 * G1(r, .0135, .0028) * ss(-1.9, -.9, a) * ss(2.6, 1.9, a); D[:, 2] += .0060 * G1(ax, .0120, .0050) * G1(u, -.0535, .0045) * (n[:, 2] < .1); f += .0022 * G1(ax, .010, .006) * G1(u, -.020, .016)
    # cheekbones, hollow below, fold from the nose to the mouth
    f += .0062 * G1(ax, .055, .014) * G1(u, -.0230, .0085) - .0055 * G1(ax, .056, .011) * G1(u, -.060, .017); d, side = poly_d(ax, u, FOLD); en = ss(-.030, -.038, u) * ss(-.092, -.074, u); f += en * (-.0024 * np.exp(-(d / .0032) ** 2) + (side > 0) * .0022 * G1(d, .0080, .0060))
    # mouth: wide, corners down, fuller lower lip with a groove under it
    g = G1(u, -.081, .019); D[:, 0] += x * g * .24 * ss(0, .016, ax) * ss(.060, .030, ax); D[:, 2] -= .0074 * ss(.012, .031, ax) * ss(.056, .040, ax) * G1(u, -.081, .012); f += .0050 * ss(.031, .021, ax) * G1(u, -.0885, .0052) - .0040 * ss(.026, .012, ax) * G1(u, -.1010, .0042) + .0012 * ss(.028, .018, ax) * G1(u, -.0715, .0035)
    # square jaw and chin
    j = G1(u, -.100, .026) * ss(EY + .10, EY + .02, y); D[:, 0] += s * (.0085 * j * ss(.034, .056, ax)); f += .0030 * G1(ax, .024, .012) * G1(u, -.122, .010)
    return v + D * fr[:, None] + n * (f * fr)[:, None]
def lip_seam(v, n, EZ, EY):                                # after the sculpt: a crisp line between the lips, pulled down at the corners
    ax, u = np.abs(v[:, 0]), v[:, 2] - EZ; fr = (v[:, 1] < EY + .02); return -.0020 * fr * G1(u, lipline(ax / 1.25), .0013) * ss(.039, .031, ax)
def sculpt_arm(v, n, SH, EL, WR):
    """Deltoid, biceps, triceps and the upper forearm of the bare arm. Nothing within the bracer."""
    d1 = EL - SH; L1 = np.linalg.norm(d1); d1 = d1 / L1; d2 = WR - EL; L2 = np.linalg.norm(d2); d2 = d2 / L2; t = (v - SH) @ d1 / L1; t2 = (v - EL) @ d2 / L2; k = np.sign(SH[0]); out = np.array([k * math.cos(math.atan2(abs(d1[2]), abs(d1[0])) - math.pi / 2), 0, 0]); out = np.array([k * abs(d1[2]), 0, abs(d1[0])]); fw = np.array([0, -1., 0])
    near_ = np.linalg.norm(v - (SH + np.outer(np.clip(t, 0, 1), d1 * L1)), axis=1) < .13; up = near_ * ss(-.34, -.10, t) * (t2 < .10); o, a = n @ out, n @ fw
    f = up * (.0190 * G1(t, .13, .23) * ss(-.45, .5, o) - .0036 * G1(t, .45, .075) * ss(.1, .7, o) + .0215 * G1(t, .58, .22) * ss(-.15, .75, a) + .0165 * G1(t, .48, .23) * ss(-.15, .75, -a) - .0040 * G1(o, .35, .20) * G1(t, .62, .14) * (np.abs(a) < .9))
    m = (np.linalg.norm(v - (EL + np.outer(np.clip(t2, 0, 1), d2 * L2)), axis=1) < .10) * ss(-.10, .16, t2) * ss(.47, .38, t2); f += m * (.0040 * G1(t2, .32, .20) * ss(-.3, .7, o) + .0045 * G1(t2, .32, .18) * ss(-.2, .7, -o) + .0020 * G1(t2, .30, .18)); lim = np.where(t < 1, t - 1, t2) * .25; f += (near_ | (np.abs(t2) < .4)) * (np.linalg.norm(v - EL, axis=1) < .16) * .0055 * G1(lim, -.010, .034)
    return v + n * f[:, None]
def knuckles(v, n, J, s):
    f = np.zeros(len(v)); K = [J[f'finger{q}-1{s}'][0] for q in range(2, 6)]; W_ = J['wrist' + s][0]; al = np.mean(K, axis=0) - W_; al /= np.linalg.norm(al)
    for i, k in enumerate(K):
        d2 = J[f'finger{i + 2}-1{s}'][1] - k; d2 /= np.linalg.norm(d2); top = al - d2; top = top / np.linalg.norm(top); p = k + top * .011; r = np.linalg.norm(v - p, axis=1); f += .0024 * np.exp(-(r / .0088) ** 2) * (n @ top > .2)
        if i < 3: q = (k + K[i + 1]) / 2 + top * .010; r = np.linalg.norm(v - q, axis=1); f -= .0000 * np.exp(-(r / .0050) ** 2) * (n @ top > .2)
    return v + n * f[:, None]
def close_fist(v, n, J, s):
    """Widen fingers 2 to 5 along the row of knuckles until neighbours touch; thickness towards the handle stays."""
    K = np.array([J[f'finger{q}-1{s}'][0] for q in range(2, 6)]); row = K[3] - K[0]; row /= np.linalg.norm(row); best = np.full(len(v), 9.); fi = np.full(len(v), -1); tt_ = np.zeros(len(v)); off = np.zeros(len(v))
    for q in [1, 2, 3, 4, 5]:
        for k in (1, 2, 3):
            a, b = map(np.array, J[f'finger{q}-{k}{s}']); d = b - a; t = np.clip((v - a) @ d / (d @ d), 0, 1); c = a + np.outer(t, d); r = np.linalg.norm(v - c, axis=1); r = r + .05 * (((v - c) * n).sum(1) < .25 * r); m = r < best; best[m] = r[m]; fi[m] = q - 2; tt_[m] = (t + k - 1)[m]; off[m] = ((v - c) @ row)[m]
    W_ = np.asarray(J['wrist' + s][0]); al = K.mean(0) - W_; al /= np.linalg.norm(al); on = (best < .019) & (fi >= 0) & ((v - W_) @ al > .03); out = v.copy()
    for i in range(4):
        m = on & (fi == i) & (tt_ > .35); gap = np.mean([np.linalg.norm((K[j] - K[i]) @ row) for j in (i - 1, i + 1) if 0 <= j < 4]) / 2; wide = np.percentile(np.abs(off[m]), 92); f = np.clip(gap * 1.03 / wide, 1, 1.6); print('finger', i + 2, 'half width mm', round(wide * 1e3, 1), 'half gap', round(gap * 1e3, 1), 'x', round(f, 2))
        k = on & (fi == i); f_ = np.where((i == 0) & (off < 0) | (i == 3) & (off > 0), min(f, 1.08), f); out[k] += np.outer((off * (f_ - 1) * ss(.02, .40, tt_) * ss(.019, .016, best))[k], row)
    return out
def webs(v, J, s):
    """Mask of the valleys between the knuckles (relaxed: a fist has shallow round valleys, not notches)."""
    K = [np.array(J[f'finger{q}-1{s}'][0]) for q in range(2, 6)]; W_ = np.asarray(J['wrist' + s][0]); al = np.mean(K, axis=0) - W_; al /= np.linalg.norm(al); m = np.zeros(len(v))
    for i in range(3): m = np.maximum(m, ss(.017, .008, np.linalg.norm(v - ((K[i] + K[i + 1]) / 2 + al * .008), axis=1)))
    return m
def fill_webs(v, J, s, d=.0068):
    """Raise the valleys between the knuckles: the row reads as four soft bumps from behind, also with few triangles."""
    K = [np.array(J[f'finger{q}-1{s}'][0]) for q in range(2, 6)]; W_ = np.asarray(J['wrist' + s][0]); al = np.mean(K, axis=0) - W_; al /= np.linalg.norm(al); row = K[3] - K[0]; row /= np.linalg.norm(row); f = np.zeros(len(v))
    for i in range(3): e = v - ((K[i] + K[i + 1]) / 2 + al * .007); a, b = e @ row, e - np.outer(e @ row, row); f = np.maximum(f, np.exp(-(a / .0078) ** 2 - ((b ** 2).sum(1)) / .0135 ** 2))
    return v + np.outer(f * d, al)
