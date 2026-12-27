"""silver.py: the steel as the sprite has it (user and lead, 2026-12-25): polished silver. One broad soft light on each volume that falls off evenly to a darker edge, and the tier's colour as a pale sheen
along the side away from the light: his left as one sees him from the front, his right from behind (steel_measure.py shows it on the raw bitmaps). Nothing here is random except a slight wavering of the borders.
Everything is a function of place and of the smoothed direction of the surface on the frozen stand (metres), so chart borders stay invisible. Settings: tune.json `silver`."""
import numpy as np
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
bump = lambda x, w: np.exp(-(x / w) ** 2)
def soft(X, V, own, sig, h=.005):
    """V averaged over the texels within about sig metres, in space"""
    lo = X.min(0) - .03; sh = np.ceil((X.max(0) + .03 - lo) / h).astype(int); i = tuple(((X[own] - lo) / h).astype(int).T); f = np.ravel_multi_index(i, sh); blur = lambda w: ndimage.gaussian_filter(np.bincount(f, w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(own.sum())), 1e-6); u = ((X - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(V[own][:, j]) / d, u, order=1, mode='nearest') for j in range(V.shape[1])], -1)
def turn(phi, c):
    """angle from c, front and back alike: a light at c in front has its fellow at c + 180 behind"""
    return (phi - c + 90) % 180 - 90
def seams(X, fam, noise):
    """dark lines between the plates, 0..1: on each leg one slanting across the thigh and one down its outer front, on the boot one down the shin's inner side and one slanting above the ankle; one along the forearm; short scratches on chest and back"""
    o = np.zeros(len(X)); a = np.abs(X[:, 0]); s = np.sign(X[:, 0]); wob = .0016 * noise(X, 30, 71) + .0008 * noise(X, 9, 72)
    def line(m, d, w, k): v = np.zeros(len(X)); v[m] = np.exp(-((d + wob[m]) / w) ** 2) * k * (.72 + .28 * noise(X[m], 26, 73)); np.maximum(o, v, out=o)
    def axis(m, z0, z1):                                    # middle of the limb at every height
        zs = np.linspace(z0, z1, 14); c = np.array([[(a[m & (np.abs(X[:, 2] - z) < .012)].min() + a[m & (np.abs(X[:, 2] - z) < .012)].max()) / 2, (X[m & (np.abs(X[:, 2] - z) < .012)][:, 1].min() + X[m & (np.abs(X[:, 2] - z) < .012)][:, 1].max()) / 2] for z in zs]); return lambda z: (np.interp(z, zs, c[:, 0]), np.interp(z, zs, c[:, 1]))
    m = fam == 'Legs'; ax = axis(m & (X[:, 2] < .86), .39, .85); cx, cy = ax(X[m][:, 2]); u, v = a[m] - cx, X[m][:, 1] - cy; r = np.hypot(u, v); z = X[m][:, 2]
    line(m, z - (.700 + .55 * u - .10 * v), .0017, 1.); an = np.arctan2(u, -v); line(m, (an - np.radians(62) - .25 * (z - .66)) * r, .0016, ss(.45, .49, z) * (1 - ss(.86, .90, z)))      # the second below the belt to above the guard
    line(m, z - (.555 - .42 * u + .2 * v), .0014, .7 * ss(.1, .6, np.cos(an - 2.4)))      # behind, above the hollow of the knee
    m = fam == 'Boot'; ax = axis(m & (X[:, 2] > .13), .14, .39); cx, cy = ax(X[m][:, 2]); u, v = a[m] - cx, X[m][:, 1] - cy; r = np.hypot(u, v); z = X[m][:, 2]; an = np.arctan2(u, -v); line(m, (an + np.radians(38)) * r, .0015, .9 * ss(.13, .17, z)); line(m, z - (.150 + .35 * u + .25 * v), .0015, .8)
    m = fam == 'Forearm'; line(m, X[m][:, 1] + .034 - .10 * (a[m] - .41), .0013, .8 * ss(.0, .4, -(X[m][:, 1] + .03) / .05 + .3))
    m = fam == 'Cuirass'
    for x0, z0, x1, z1, b in ((-.105, 1.205, -.070, 1.175, 0), (-.112, 1.235, -.092, 1.190, 0), (.060, 1.330, .112, 1.300, 0), (.080, 1.200, .120, 1.222, 0), (-.060, 1.390, -.098, 1.360, 0), (-.105, 1.330, -.060, 1.300, 1), (.075, 1.260, .115, 1.290, 1), (.050, 1.380, .098, 1.352, 1)):
        q = X[m][:, [0, 2]]; e = np.array([x1 - x0, z1 - z0]); t = np.clip(((q - [x0, z0]) @ e) / (e @ e), 0, 1); d = np.linalg.norm(q - [x0, z0] - t[:, None] * e, axis=1); line(m, d, .0015, .8 * ((X[m][:, 1] > -.03) == bool(b)) * np.sin(np.pi * np.clip(t, .06, .94)) ** .5)
    return np.clip(o, 0, 1)
def curve(at, v, d):
    """smooth curve through the nodes"""
    return PchipInterpolator(at, v)(np.clip(d, at[0], at[-1]))
bell = lambda x, w: np.exp(-np.abs(x / w) ** 3)
def silver(X, Nn, fam, own, ao, noise, K):
    """-> brightness 0..1 (as painted, sRGB), weight of the sheen, dark seams, smoothed normals, 1 in the hollow of the knee.
    Round a limb the brightness follows one curve (K profile): dark edge, soft flank, narrow bright core, dark zone, thin second reflection on the shadow side; `amp` lets the core swell and fade along the limb. Shallow dents only bend the borders of the lights by a few millimetres."""
    n = len(X); t, w, hol = np.zeros(n), np.zeros(n), np.zeros(n); M = np.zeros_like(Nn)
    for f in np.unique(fam):
        for s in (-1, 1):
            k = (fam == f) & ((X[:, 0] >= 0) == (s > 0)) if f in ('Forearm', 'Boot') else fam == f
            if k.any() and (k & own).any(): M[k] = soft(X[k], Nn[k], own[k], K['smooth'].get(f, K['smooth']['default']))
    M /= np.maximum(np.linalg.norm(M, axis=1), 1e-6)[:, None]; z = X[:, 2]; wav = noise(X, 130, 811); de = noise(X, 46, 823); phi = np.degrees(np.arctan2(M[:, 0], -M[:, 1])); fro = ss(.30, -.30, M[:, 1]); up = M[:, 2]; pr = np.array(K['profile'])
    for f in np.unique(fam):
        k = fam == f; lv = [v / 255 for v in K['level'].get(f, K['level']['default'])]; zz, x, fr, dk = z[k], X[k, 0], fro[k], de[k]; a = phi[k] + K['wander'] * wav[k] + K['bend'] * dk      # lv: edge, flank, core, second reflection
        side = lambda wd: ss(-wd, wd, x)
        if f == 'Cuirass':                                 # the core is a long lens beside the lacing on his right, a calmer light on his left; behind the same on the shoulder blades, the other way round
            c = K['chest']; xx, zc = x + .004 * dk + .006 * wav[k], zz + .008 * dk
            def lens(x0, z0, wd, hg): r = np.hypot((xx - x0 - .10 * (zc - z0)) / wd, (zc - z0) / hg); return curve([0, .30, .62, 1., 1.5, 2.2, 3.2], [1, .92, .62, .30, .13, .04, 0], r)
            X0, Z0 = c['at']; l = (lens(-X0, Z0, c['wide'], c['high']) + c['second'] * lens(X0 + .016, Z0 + .004, c['wide'] * .9, c['high'] * .85)) * fr + c['back'] * (lens(X0 + .022, Z0 + .012, c['wide'], c['high'] * .8) + c['second'] * lens(-X0 - .028, Z0 + .008, c['wide'], c['high'] * .7)) * (1 - fr)
            flank = np.abs(turn(a, 0)); mid = curve([0, 25, 45, 62, 78, 90], [.80, .72, .42, .12, .10, .05], flank) * (.42 + .58 * ss(*c['low'], zz)); thin = bump(flank - 70, 7) * (x * np.where(fr > .5, 1, -1) > 0) * bell(zz - 1.27, .10) * .8
            cen = c['wander'] * np.sin((zz - 1.06) * 2 * np.pi / .24 + .6) + .010 * wav[k]; cb = c['wander'] * np.sin((zz - 1.06) * 2 * np.pi / .27 + 2.9) + .010 * wav[k]; h_ = c['fade'] / 2; s_ = ss(-h_, h_, x - cen) * fr + ss(-h_, h_, -x - cb) * (1 - fr); s_ = c['trace'] + (1 - c['trace']) * s_; s_ = s_ * (1 - c['through'] * np.clip(l / c['second'], 0, 1) * ss(.2, .8, s_)); b = lv[0] + (lv[1] - lv[0]) * mid; b = b + (lv[3] - b) * thin; b = b + (lv[2] - b) * np.clip(l, 0, 1)
        elif f == 'Dome':
            def spot(v, wd): r = np.degrees(np.arccos(np.clip(M[k] @ (np.array(v) / np.linalg.norm(v)), -1, 1))) + 3 * dk; return curve([0, .35, .7, 1.1, 1.7, 2.6, 6], [1, .9, .55, .26, .08, 0, 0], r / wd)
            l = spot((-.50, -.70, .58), 21) + .8 * spot((.50, .70, .58), 21); mid = curve([-.4, 0, .35, .7, 1], [.0, .10, .45, .8, .9], up[k]); thin = bump(turn(a, 62), 7) * bell(up[k] - .38, .34); s_ = bump(turn(a, 50), 36); b = lv[0] + (lv[1] - lv[0]) * mid; b = b + (lv[3] - b) * thin * .8; b = b + (lv[2] - b) * np.clip(l, 0, 1)
        else:
            c = np.full(len(zz), float(K['light_at'])); amp = np.ones(len(zz)); th = np.ones(len(zz)); wide = 1.
            if f == 'Legs':                                # each leg its own: his right thigh is lit most below the seam, his left above it; the light wanders over from one to the other, only the drawn seam cuts it, and dies away under the belt
                L = side(.012 + .045 * ss(.84, .92, zz)); two = lambda p, q: L * p + (1 - L) * q; sm = .700 + .55 * (np.abs(x) - .10); r = zz - sm + .004 * dk; A, B = K['thigh_right'], K['thigh_left']; g = ss(-.06, .06, r); hi, lo = bell(r - .080, .115), bell(r + .085, .110)
                c = two(B[0] * g + B[2] * (1 - g), A[0] * g + A[2] * (1 - g)); amp = two(B[1] * hi + B[3] * lo, A[1] * hi + A[3] * lo); under = ss(.985, .895, zz); amp = np.minimum(amp, 1.05) * under * (fr + (1 - fr) * K['behind']); th = bell(r + .02, .17) * under
                hol[k] = ss(.66, .54, zz) * ss(-.03, .03, X[k, 1])
            elif f == 'Boot': L = side(.01); amp = .35 + .65 * bell(zz - .27, .115); c = c + 10 * L - 8 * (1 - L); th = bell(zz - .26, .10)
            else: th = .8 * th
            d = turn(a, c); bs = curve(pr[:, 0], pr[:, 1], d); co = curve(pr[:, 0], pr[:, 2], d / (.62 + .38 * np.clip(amp, 0, 1))); thin = bump(d - K['thin_at'], K['thin_wide']) * th; s_ = bump(turn(phi[k] + K['wander'] * wav[k], c + K['sheen_at']), K['sheen_wide'])
            if f == 'Legs': pel = ss(.88, .955, zz); bs = bs * (1 - pel) + .55 * pel; s_ = s_ * ss(.99, .90, zz) + .25 * pel; bs = bs * (1 - .4 * hol[k]) + .45 * .4 * hol[k]; amp = amp * (1 - .5 * hol[k])
            if f == 'Boot': low = ss(.13, .09, zz); bs = bs * (1 - low) + low * (.25 + .5 * ss(0, .8, up[k])); amp = amp * (1 - low) + low * 1.4 * ss(.45, .95, up[k]); th *= 1 - low; thin *= 1 - low
            b = lv[0] + (lv[1] - lv[0]) * bs; b = b + (lv[3] - b) * thin; b = b + (lv[2] - b) * np.clip(co * amp, 0, 1)
        t[k] = b; w[k] = np.clip(s_, 0, 1) * K['share'].get(f, K['share']['default'])
    return t, w, seams(X, fam, noise), M, hol
def painted(t, line, ao, fine, hol, K):
    """the painting's own fine marks, a little shade in the corners and the seams on top; nothing of it in the hollow of the knee, whose folds would show as ripples"""
    return np.clip(t * fine ** (K['fine'] * (1 - hol)) * (1 - K['ao'] * (1 - ao) * (1 - .9 * hol)), .03, .97) * (1 - K['seam'] * line)
def sheen(t, tier, K, grey):
    """colour (r g b over luma) of the sheen at painted brightness t: the sprite's, measured per tier for each brightness; nothing above the brightest sheen of the sprite"""
    s = K['sheen'][tier]; at = np.array(K['sheen']['luma']) / 255; q = np.stack([np.interp(t, at, [v[j] for v in s]) for j in range(3)], -1); return grey + (q - grey) * K['strength'] * (1 - ss(*(v / 255 for v in K['white']), t))[..., None]
