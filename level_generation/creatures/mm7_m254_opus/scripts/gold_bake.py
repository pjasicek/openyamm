"""Gold material test at STOP A: textures by formula from the detailed parts on throw-away UVs -> work/gold/*.png. Three candidates: round 4, deeper orange, narrow lights, darker troughs, all with the sprite's light and dark bands painted: A 38 % metal, B 50 %, C 22 % (round 1, in review/ingame/gold_r1_*: plain gold, full metal; bands, full metal; bands 55 %: all too dark and olive, the sky's blue and the dark ground are most of what full metal shows)."""
import numpy as np, sys
from PIL import Image
from scipy import ndimage
from nb import *
S_ = 2048; O = W / 'gold'; O.mkdir(exist_ok=True); g = np.load(W / 'rig.npz'); q = np.load(W / 'gold_uv.npz'); vm, F, uv = q['vm'], q['f'].astype(int), q['uv'] * S_; V, N_ = g['v'][vm], g['n'][vm]; part = g['part'][vm][F[:, 0]]; PN = [str(x) for x in g['parts']]
fid = np.full((S_, S_), -1); bar = np.zeros((S_, S_, 3), 'f4')
for i, t in enumerate(uv[F]):
    lo = np.floor(t.min(0)).astype(int); hi = np.ceil(t.max(0)).astype(int) + 1; lo = np.maximum(lo, 0); hi = np.minimum(hi, S_); X_, Y_ = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); a, b, c = t; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(d) < 1e-9: continue
    w1 = ((X_ - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y_ - a[1])) / d; w2 = ((b[0] - a[0]) * (Y_ - a[1]) - (X_ - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2; m = (w0 > -.02) & (w1 > -.02) & (w2 > -.02); y, x = np.nonzero(m); fid[lo[1] + y, lo[0] + x] = i; bar[lo[1] + y, lo[0] + x] = np.stack([w0[m], w1[m], w2[m]], -1)
own = fid >= 0; f = fid[own]; b = bar[own][..., None]; X = (V[F[f]] * b).sum(1); Ns = unit((N_[F[f]] * b).sum(1)); pt = part[f]; print('texels', len(f), round(own.mean(), 3)); Nd = Ns.copy(); mat = np.zeros(len(f), 'U12'); H = X.copy(); allV, allF, o = [], [], 0
for k, n in enumerate(PN):
  p = load(n); T_, src_ = tris(p.f); vn = normals(p.v, T_); lowm = g['mat'][f]; cls = lambda a: np.where(np.char.startswith(a.astype(str), 'cloth'), 'cloth', a.astype(str)); groups = np.unique(cls(lowm[pt == k])) if n == 'Crown' else [None]; allV.append(p.v); allF.append(T_ + o); o += len(p.v)
  for gr in groups:                                         # the rims of the crown take only from rims, the cloth only from cloth
    kp = np.ones(len(T_), bool) if gr is None else cls(p.m[src_]) == gr; T, src = T_[kp], src_[kp]; m = np.flatnonzero((pt == k) & (True if gr is None else cls(lowm) == gr)); t = Tree(p.v, T); hit, j, dist = t.near(X[m]); fn = unit(np.cross(p.v[T[:, 1]] - p.v[T[:, 0]], p.v[T[:, 2]] - p.v[T[:, 0]]))
    if n in ('Collar', 'HeadCloth', 'ApronFront', 'ApronBack'):       # thin sheets: a texel of the outer side does not take from the lining
        for dr in (.004, .008, .014, .022):
            bad = np.flatnonzero((fn[j] * Ns[m]).sum(1) < .3)
            if len(bad): hit[bad], j[bad], _ = t.near(X[m[bad]] + Ns[m[bad]] * dr)
    tri = p.v[T[j]]; v0, v1, v2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0], hit - tri[:, 0]; d00, d01, d11, d20, d21 = [(a * c).sum(1) for a, c in ((v0, v0), (v0, v1), (v1, v1), (v2, v0), (v2, v1))]; de = d00 * d11 - d01 ** 2 + 1e-20; u1, u2 = (d11 * d20 - d01 * d21) / de, (d00 * d21 - d01 * d20) / de; bn = np.stack([1 - u1 - u2, u1, u2], 1)
    nd = unit((vn[T[j]] * bn[..., None]).sum(1)); ok = (nd * Ns[m]).sum(1) > .25; Nd[m[ok]] = nd[ok]; H[m] = hit; mat[m] = p.m[src[j]]
tr = Tree(np.vstack(allV), np.vstack(allF)); SO = [i for i, n in enumerate(PN) if n in ('Collar', 'HeadCloth', 'ApronFront', 'ApronBack', 'Beard')]; soft = np.isin(pt, SO); off = np.cumsum([0] + [len(a) for a in allV]); trs = Tree(np.vstack(allV), np.vstack([allF[i] for i in SO if PN[i] != 'Beard'])); rg = np.random.default_rng(1); K = 40; D = unit(rg.normal(size=(K, 3))); ao, cav = np.zeros(len(X)), np.zeros(len(X))
for d in D:                                                # open sky within 15 cm, and the same within 2.5 cm: the grooves
    d_ = np.where(((Nd @ d) < 0)[:, None], -d, d); d_ = unit(d_ + Nd * .6); t = tr.rays(H + Nd * 6e-4, d_, .15)[0]; t[soft] = trs.rays(H[soft] + Nd[soft] * 6e-4, d_[soft], .15)[0]; ao += np.clip(t / .15, 0, 1) / K; cav += np.clip(t / .025, 0, 1) / K
L1, L2 = unit([.30, -.80, .50]), unit([-.30, .80, .50]); gl = np.maximum(Nd @ L1, Nd @ L2); v = ss(-.05, 1.05, gl) ** 1.3; HH = [unit(np.array(q_) + 0.) for q_ in ((.16, -.93, .33), (-.16, .93, .33))]; hi = np.maximum(Nd @ HH[0], Nd @ HH[1]).clip(0, 1) ** 26; v = (.08 + .80 * v + .38 * hi) * (.25 + .75 * np.clip((cav - .35) / .55, 0, 1)) * (.55 + .45 * ao)
RP = np.array([[46, 20, 6], [98, 48, 12], [160, 86, 22], [212, 126, 36], [244, 164, 58], [255, 200, 94], [255, 230, 145], [255, 250, 210]]) / 255; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
band = np.stack([np.interp(v, np.linspace(0, 1, 8), RP[:, i]) for i in range(3)], 1); flat = np.tile(np.array([214, 160, 78]) / 255, (len(X), 1)) * (.55 + .45 * np.clip((cav - .3) / .6, 0, 1))[:, None]
OTH = {'clothA': (98, 150, 120), 'clothB': (42, 84, 66), 'collar1': (74, 60, 46), 'cuff': (80, 68, 58), 'ivory': (228, 220, 205), 'rimg': (255, 196, 92)}; gold = np.isin(mat, ('gold',)); stud = mat == 'rimg'; print({str(k): int((mat == k).sum()) for k in np.unique(mat)})
def out(name, a, mode='RGB'):
    im = np.zeros((S_, S_, a.shape[1]), 'f4'); im[own] = a; i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); im = im[tuple(i)]; Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('u1'), mode).save(O / f'{name}.png')
for k, c, metal, rough in (('A', band, .38, .25), ('B', band, .50, .24), ('C', band, .22, .24)):
    col = c.copy(); orm = np.stack([.35 + .65 * np.clip(ao * 1.15, 0, 1) * np.clip((cav - .2) / .7, 0, 1), np.full(len(X), rough), np.full(len(X), metal)], 1); orm[gold, 1] += .22 * (1 - np.clip((cav[gold] - .4) / .5, 0, 1))
    for n, q_ in OTH.items(): m = mat == n; col[m] = np.array(q_) / 255 * (.45 + .55 * np.clip((cav[m] - .3) / .6, 0, 1) * (.6 + .4 * ao[m]))[:, None]; orm[m, 1] = {'ivory': .45, 'collar1': .55, 'cuff': .38, 'rimg': .30}.get(n, .85); orm[m, 2] = {'cuff': .5, 'collar1': .25, 'rimg': .25}.get(n, 0.)
    out('base_' + k, col); out('orm_' + k, orm)
e1, e2 = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]; d1, d2 = uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]; dt = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; dt = np.where(np.abs(dt) < 1e-9, 1e-9, dt); Tu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / dt[:, None]; Tv = (e2 * d1[:, :1] - e1 * d2[:, :1]) / dt[:, None]
t, bt = Tu[f], Tv[f]; t = unit(t - Ns * (t * Ns).sum(1)[:, None]); bt = unit(bt - Ns * (bt * Ns).sum(1)[:, None]); nm = unit(np.stack([(Nd * t).sum(1), -(Nd * bt).sum(1), np.maximum((Nd * Ns).sum(1), .1)], 1)); out('normal', nm * .5 + .5); print('done')
