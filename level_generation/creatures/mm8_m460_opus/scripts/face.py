"""The face after the user's second review (2026-12-25), in two steps. shape(Q, base): points only (warp.py): eyes to level slits with a flat ball, the hairline lower and round, the old brow shells sunk out of sight.
paint(...): (compose.py, head set) one warm tone from forehead to chin, thin painted brows in the tier's hair colour, a soft fold over the upper lid, a round hairline of fine strands on the skin. Triangles and UVs stay."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
NECK = np.array([0, -.015, 1.518]); ZC = 1.6648      # head enlarged about the neck joint by warp.py; height of both eyes
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lids(p, open_=.50):
    """how far the lids move: up to down over the eye, fading out to brow and cheek"""
    x, z = np.abs(p[:, 0]), p[:, 2]; k = ss(.0165, .0225, x) * ss(.0525, .0455, x) * (p[:, 1] < -.10); d = z - ZC; up = -(1 - open_) * np.minimum(d, .0065) * ss(.0165, .0060, d) * (d > 0); lo = (1 - open_) * np.minimum(-d, .0050) * ss(.0145, .0045, -d) * (d <= 0); return k * (up + lo)
def shape(Q, base):
    Q = Q.copy(); eye, skin, hair = base == 'Eye', base == 'Skin', base == 'Hair'; head = Q[:, 2] > 1.56; m = eye | skin & head; x = np.abs(Q[:, 0]); e = eye
    rim = -.1605 + 5.2 * np.maximum(x - .030, 0) ** 1.75 + 1.2 * np.maximum(.030 - x, 0) ** 1.35; Q[e, 1] = np.where(Q[e, 1] < rim[e], rim[e] + .25 * (Q[e, 1] - rim[e]), Q[e, 1]); Q[m, 2] += lids(Q[m])
    b = base == 'Brow'
    for s in (-1, 1): k = b & (np.sign(Q[:, 0]) == s); c = Q[k].mean(0); Q[k] = c + (Q[k] - c) * .35 + [0, .045, 0]
    x, y, z = Q[hair].T; d = .0155 * np.exp(-(x / .021) ** 2) * (.30 + .70 * ss(1.7665, 1.7535, z)) * ss(1.792, 1.770, z) * ss(-.120, -.140, y) * (z > 1.715); Q[hair] += np.c_[0 * d, -.62 * d, -d]; return Q
def paint(col, orm, mask, relief, pos, part_skin, part_brow, own, ao, hairlum, T, noise, G):
    """col etc. at 2048; pos: places of the first freeze"""
    q = NECK + 1.105 * (pos - NECK); x, y, z = np.abs(q[..., 0]), q[..., 1], q[..., 2]; L = np.array([.2126, .7152, .0722]); F = part_skin & (y < -.02) & (z > 1.555); f = col[F]; p = q[F]; X, Y, Z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; K = T['face']; tone = np.array(K['tone']) / 255
    # 0 his right half has the larger share of the texture: the left half takes its colours from there, so the face is even
    dst = p[:, 0] > 0; src = own[F] & (p[:, 0] < -.0004); d, i = cKDTree(p[src] * [-1, 1, 1]).query(p[dst], 4, workers=6); wt = 1 / (d + 2e-4) ** 2; mx = (f[src][i] * wt[..., None]).sum(1) / wt.sum(1)[:, None]; kk = (ss(.006, .003, d[:, 0]) * ss(.0002, .0010, X[dst]))[:, None]; f[dst] = f[dst] * (1 - kk) + mx * kk
    f_in = f.copy(); edge_ = ss(1.557, 1.592, Z) * ss(-.022, -.060, Y)
    old = ss(.0110, .0060, cKDTree(q[part_brow & own][::7] * [1, 1, 1]).query(p, workers=6)[0])      # where the old brow stood: its shadow and edge go
    # 1 one tone: every texel's surroundings (12 mm on the face) come to it; pores and lips stay
    lip = np.exp(-((Z - K['mouth'][0]) / .0085) ** 4) * ss(.0290, .0235, X) * (Y < -.12); nos = np.exp(-(((X - .0115) / .008) ** 2 + ((Z - 1.6175) / .006) ** 2)) * (Y < -.12); w = own[F] & ((f @ L) > .30) & (lip < .35) & (nos < .3) & (old < .05); h = .003; lo = p.min(0) - .02; sh = np.ceil((p.max(0) + .02 - lo) / h).astype(int); P_ = np.c_[X, Y, Z]; lo = P_.min(0) - .02; sh = np.ceil((P_.max(0) + .02 - lo) / h).astype(int); i = tuple(((P_[w] - lo) / h).astype(int).T); bl = lambda a: (lambda c: ndimage.gaussian_filter(c, .009 / h) + .02 * ndimage.gaussian_filter(c, .022 / h))(np.bincount(np.ravel_multi_index(i, sh), a, minlength=sh.prod()).reshape(sh)); den = np.maximum(bl(np.ones(w.sum())), 1e-9); u = ((P_ - lo) / h - .5).T; b = np.stack([ndimage.map_coordinates(bl(f[w][:, j]) / den, u, order=1, mode='nearest') for j in range(3)], -1)
    g = np.clip(tone / np.maximum(b, .05), .6, 2.6); k = (K['even'] * (1 - .55 * lip) * (1 - .8 * nos))[:, None]; fine = noise(P_, 700., 70)[:, None]; f = f * (1 - old[:, None]) + b * (.98 + .04 * fine) * old[:, None]; f = f * g ** k
    dk = np.clip((f @ L) / (tone @ L), 0, 1); lift = (1 - lip) * (1 - nos) * ss(.93, .72, dk); f = f * (1 + (np.minimum(.90 / np.maximum(dk, .2), 3) - 1) * lift)[:, None]                      # what is left of brow shadow and dark rings
    cor = np.exp(-(((X - .0285) / .0050) ** 2 + ((Z - K['mouth'][0]) / .0065) ** 2)) * (Y < -.12); f = f * (1 - .9 * cor[:, None]) + .9 * cor[:, None] * tone * .95      # beside the mouth: no red corners
    f = f_in + (f - f_in) * edge_[:, None]
    tem = ss(.046, .056, X) * ss(1.672, 1.684, Z) * (lip < .1) * .85; f = f * (1 - tem[:, None]) + tone * (.965 + .05 * fine) * tem[:, None]      # faint lines of the old hair edge at the temples
    # 2 upper lid: a soft fold 5 mm over the edge, a thin darker edge of lashes; none below
    ux = np.clip((X - .0182) / .0306, 0, 1); arch = np.sin(np.pi * ux ** .85) ** .8; edge = 1.6640 + .0068 * arch + .0014 * ux; inx = ss(.014, .021, X) * ss(.056, .047, X) * (Y < -.12); d = Z - edge; fold = np.exp(-((d - .0042) / .0011) ** 2) * inx; lash = np.exp(-((d - .0002) / .0010) ** 2) * inx; f = f * (1 - K['fold'] * fold - K['lash'] * lash)[:, None]
    # 3 mouth: a straight, quiet line between the lips
    mz = K['mouth'][0]; ln = np.exp(-((Z - mz) / .0010) ** 2) * ss(.0250, .0190, X) * (Y < -.12); f = f * (1 - K['mouth'][1] * ln)[:, None]
    # 4 brows: thin, on the bone, soft ends, single hairs with skin between
    t = np.clip((X - .0120) / .0500, 0, 1); mid = 1.6766 + .0030 * np.sin(np.pi * .5 * np.minimum(t / .62, 1)) - .0030 * ss(.62, 1, t); half = K['brow'][0] * (.80 + .20 * ss(0, .25, t)) * (1 - .60 * ss(.45, 1, t)); ends = ss(.0110, .0160, X) * ss(.0630, .0520, X); r = (Z - mid) / np.maximum(half, 1e-4); body = np.exp(-np.abs(r) ** 2.6) * ends * (Y < -.10)
    s_ = X * .82 + (Z - mid) * 1.5; hairs = noise(np.c_[s_ * 1.0, (Z - mid) * .28 + X * .05, 0 * X], 900., 71); brow = np.clip(body * (K['brow'][1] * (.45 + 1.0 * hairs)), 0, .92)
    # 5 the hairline: a round arch, strands of different length
    st = noise(np.c_[p[:, 0] * 1.0, 0 * X, Z * .10], 420., 72); arc = K['hairline'][0] - K['hairline'][1] * np.minimum(X, .062) ** 2; strand = noise(np.c_[p[:, 0], 0 * X, Z * .06], 700., 73); fr = ss(-.0035, .0040, Z - arc + (st - .5) * .010) * (Y < -.04) * ss(1.6935, 1.7120, Z + (st - .5) * .012); fr = fr * ss(.15, .75, strand + 1.1 * ss(-.002, .008, Z - arc));
    for i, (x0, ln_, sl) in enumerate(((.006, .010, .55), (.013, .016, .42), (.0215, .009, .75), (.030, .019, .55), (.0375, .011, .85), (.044, .021, .60), (.051, .014, .8))):      # single strands that leave the hair and lie on the forehead
        d_ = K['hairline'][0] + .003 - K['hairline'][1] * x0 ** 2 - Z; u_ = np.clip(d_ / ln_, 0, 1.2); c_ = x0 + sl * d_ + 9 * d_ ** 2; fr = np.maximum(fr, .85 * np.exp(-((X - c_) / (.00085 * (1 - .55 * np.minimum(u_, 1)))) ** 2) * ss(1.0, .55, u_) * (d_ > -.004) * (Y < -.08))
    cover = np.maximum(brow, fr); lumt = np.where(fr >= brow, np.percentile(hairlum, 35) + (np.percentile(hairlum, 78) - np.percentile(hairlum, 35)) * strand, np.percentile(hairlum, 2) + (np.percentile(hairlum, 14) - np.percentile(hairlum, 2)) * hairs); tint = np.array(T['mats']['hair']['target']) / 255; lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    hc = tint[None] * (np.maximum(lumt, 1e-4) / (lin(tint) @ L))[:, None] ** (1 / 2.2); u_ = np.maximum(ss(.72, 1.0, fr), .32 * ss(.20, .75, brow))[:, None]; f = f * (1 - u_) + hc * u_;      # the tier's hair colour comes in through the mask, so half-covered skin stays skin underneath
    col[F] = f; m0 = mask[..., 0]; m0[F] = np.maximum(m0[F], cover); relief[F] *= (1 - .5 * cover); return dict(F=F, lid=(fold + lash), hollow=ss(1.655, 1.668, Z) * ss(1.690, 1.678, Z) * (X > .012), cover=cover)
def mirror_uv(q, names):
    """his left half of the face had 0.96 texels per mm against 2.19 on the right, so brow, eye corner and mouth corner were blurred on one side only: the left triangles read the right half's chart mirrored (above the jaw, only
    where both halves are exact mirror images). q: the first freeze's places, for finding the partners; returns the UVs"""
    f, v, uv = q['f'], q['v'], q['uv'].reshape(-1, 3, 2).copy(); s = np.flatnonzero(q['part'] == list(names).index('Skin')); c = v[f[s]].mean(1); L_, R_ = s[c[:, 0] > 0], s[c[:, 0] <= 0]; cl = v[f[L_]].mean(1); d, i = cKDTree(v[f[R_]].mean(1) * [-1, 1, 1]).query(cl); jaw = 1.555 + .25 * np.maximum(cl[:, 1] + .10, 0); n = 0
    for a, b in zip(L_[(d < 1e-4) & (cl[:, 2] > jaw)], R_[i][(d < 1e-4) & (cl[:, 2] > jaw)]):
        e = np.abs(v[f[a]][:, None] * [-1, 1, 1] - v[f[b]][None]).max(2)
        if e.min(1).max() < 1e-4 and len(set(e.argmin(1))) == 3: uv[a] = q['uv'].reshape(-1, 3, 2)[b][e.argmin(1)]; n += 1
    print('left face reads the right chart:', n, 'triangles'); return uv.reshape(q['uv'].shape)
def chest(col, nb, pos, sk, own):
    """body set. The detailed model ended across the stomach: its relief leans hard and then stops at an edge, seen as a tone step on the bare belly. The relief fades out softly above that edge. Blue and red marks of the clothes on
    bare skin take the skin beside them."""
    m = sk & (np.abs(pos[..., 0]) < .28) & (pos[..., 1] < .04) & (pos[..., 2] > .95) & (pos[..., 2] < 1.55); p = pos[m]; v = nb[m]; t = np.linalg.norm(v[:, :2], axis=1); front = (np.abs(p[:, 0]) < .10) & (p[:, 1] < -.05); b = np.arange(1.0, 1.45, .01); mean = np.array([t[front & (np.abs(p[:, 2] - z) < .005)].mean() if (front & (np.abs(p[:, 2] - z) < .005)).any() else 0 for z in b]); top = b[np.flatnonzero(mean < .06).max()] + .01 if (mean < .06).any() else 1.0
    k = np.maximum(ss(top + .015, top + .125, p[:, 2]), ss(.14, .18, np.abs(p[:, 0]))); v[:, :2] *= k[:, None]; nb[m] = v / np.linalg.norm(v, axis=1)[:, None]; c = col[m]; good = np.abs(c / np.maximum(c.sum(1), .05)[:, None] - np.median(c / np.maximum(c.sum(1), .05)[:, None], 0)).max(1); bad = good > .075; dn = cKDTree(p[bad]).query(p, workers=6)[0] if bad.any() else np.full(len(p), 9.); bad |= dn < .009; g = (good < .04) & own[m] & ~bad; d, i = cKDTree(p[g]).query(p[bad], 40, workers=6); w = 1 / (d + .003) ** 2; w[d > .03] *= 1e-3; c[bad] = (c[g][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; near = np.flatnonzero((dn < .075) & (p[:, 1] < -.03) & (p[:, 2] > 1.38)); src = np.flatnonzero(own[m] & (p[:, 1] < -.03) & (p[:, 2] > 1.33))
    if len(near):      # and the pale patch round them takes the tone of the chest beside it
        T_ = cKDTree(p[src]); mean = lambda q, r, n: (lambda d, i: (c[src][i] * np.exp(-(d / r) ** 2)[..., None]).sum(1) / np.exp(-(d / r) ** 2).sum(1)[:, None])(*T_.query(q, n, workers=6)); step = src[::25]; T2 = cKDTree(p[step]); d2, i2 = T2.query(p[near], 120, workers=6); w2 = np.exp(-(d2 / .035) ** 2); wide = (c[step][i2] * w2[..., None]).sum(1) / w2.sum(1)[:, None]; c[near] *= np.clip(wide / mean(p[near], .004, 60), .7, 1.4) ** (ss(.075, .040, dn[near]) * .9)[:, None]
    X = np.abs(p[:, 0]); z_ = ss(.064, .077, X) * ss(1.375, 1.405, p[:, 2]) * ss(1.515, 1.490, p[:, 2]) * (p[:, 1] < -.03); e = np.flatnonzero(z_ > .002); s_ = np.flatnonzero(own[m] & (X < .070) & (X > .025) & (p[:, 1] < -.03) & (p[:, 2] > 1.34))[::9]      # beside the lapel: a lighter patch with an edge takes tone and grain of the chest next to it
    if len(e): T_ = cKDTree(p[s_]); d, i = T_.query(p[e], 700, workers=6); j_ = T_.query(p[e] - np.c_[.030 * np.sign(p[e][:, 0]), 0 * X[e], 0 * X[e]], 40, workers=6)[1]; w = np.exp(-((d - d[:, :1]) / .016) ** 2); t_ = (c[s_][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; g_ = c[s_][j_[:, 0]] / np.maximum((c[s_][j_]).mean(1), .02); k_ = z_[e][:, None]; c[e] = c[e] * (1 - k_) + t_ * np.clip(g_, .93, 1.07) * k_; v = nb[m]; v[e, :2] *= 1 - .7 * k_; nb[m] = v / np.linalg.norm(v, axis=1)[:, None]
    col[m] = c; print('chest: relief ended at z', top.round(3), 'marks of the clothes', int(bad.sum()), 'texels of', len(p)); return mean
def fronthair(col, h, pos, hm, own, hairlum, T, noise):
    """the hair over the forehead lay in two flat bands: strands now leave the parting and run outwards, down and back across the bands, light and dark in locks of different width; gaps between the bands take the strands too"""
    q = NECK + 1.105 * (pos - NECK); m = hm & (q[..., 2] > 1.66) & (q[..., 1] < -.05); p = q[m]; X, Y, Z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; L = np.array([.2126, .7152, .0722]); k = ss(-.098, -.130, Y) * ss(1.682, 1.705, Z) * ss(1.812, 1.785, Z)
    s = Z + .62 * X + 7.5 * X ** 2 + .42 * (Y + .15); al = X * .9 + (Y + .15) * .5; sd = np.sign(p[:, 0]); wob = .0022 * (noise(np.c_[al, s * .4, sd * 3], 60., 81) - .5); s = s + wob; n = lambda f, a, i: noise(np.c_[s, al * a, sd * 5], f, i)
    lock, fine, hair_ = n(150., .10, 82), n(520., .06, 83), n(1300., .05, 84); g = .55 * lock + .55 * fine + .35 * hair_; g = np.clip(.58 + .30 * (g - g.mean()) / g.std(), 0, 1.1); lo, hi = np.percentile(hairlum, 14), np.percentile(hairlum, 90); t = lo * (hi / lo) ** g; part_ = np.exp(-(X / .0016) ** 2); t = t * (1 - .35 * part_)
    c = col[m]; l = np.maximum(c @ L, 1e-3); med = np.median(c, 0); want = med[None] * (t / max(luminance_(med), 1e-4))[:, None] ** (1 / 2.2); col[m] = c * (1 - k[:, None]) + np.clip(want, 0, 1) * k[:, None]; h[m] = h[m] * (1 - k) + (h[m].mean() + T['face']['strand'] * (.6 * lock + .4 * fine - .5)) * k; return m, k
def luminance_(c): c = np.asarray(c); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
