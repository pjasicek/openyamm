"""bake.py <Body|Head>: from the detailed parts onto the frozen UVs, 2048: work/bake_<set>.npz (flat texel index, detailed normal, material number, open sky ao, cav = the same within 2.5 cm, band = the light of the sprite 0..1), work/<set>_normal.png, work/<set>_flat.png (colours that are painted over: gold with its light bands, stripes with their fine lines)."""
import numpy as np, sys
from PIL import Image
from scipy import ndimage
from nb import *
import raster
which = sys.argv[1]; N = 2048; F_ = W / 'frozen'; g = np.load(F_ / 'rig.npz'); q = np.load(F_ / f'geo_{which}.npz'); R = raster.load(which, N); own = R['part'] >= 0; idx = np.flatnonzero(own.ravel()); X, Ns, face, pt = (R[k][own] for k in ('pos', 'nor', 'face', 'part')); X = X.astype(float); Ns = unit(Ns.astype(float)); lin = q['lin'][face]; PN = [str(x) for x in g['parts']]; lowm = q['mat'].astype(str)[face]; print(which, 'texels', len(X), 'use', round(own.mean(), 3))
Nd = Ns.copy(); H = X.copy(); MN = ['gold', 'rimg', 'ivory', 'clothA', 'clothB', 'collar1', 'cuff', 'lining']; mat = np.full(len(X), 7); cls = lambda a: np.where(np.char.startswith(a.astype(str), 'cloth'), 'cloth', a.astype(str))
class P_:
    def __init__(s, n): d = np.load(F_ / f'parts/{n}.npz'); s.v, s.f, s.m = d['v'].astype(float), d['f'], d['m'].astype(str)
allV, allT, soft, o = [], [], [], 0
for k in range(31):
    n = PN[k]; p = P_(n); T_, src_ = tris(p.f); allV.append(p.v); allT.append(T_ + o); soft.append(np.full(len(T_), n in ('Collar', 'HeadCloth', 'ApronFront', 'ApronBack'))); o += len(p.v); mine = (pt == k) & ~lin
    if not mine.any(): continue
    vn = normals(p.v, T_); groups = np.unique(cls(lowm[mine])) if n == 'Crown' else [None]
    for gr in groups:                                      # the rims of the crown take only from rims, the cloth only from cloth
        kp = np.ones(len(T_), bool) if gr is None else cls(p.m[src_]) == gr; T, src = T_[kp], src_[kp]; m = np.flatnonzero(mine & (True if gr is None else cls(lowm) == gr)); t = Tree(p.v, T); hit, j, dist = t.near(X[m]); fn = unit(np.cross(p.v[T[:, 1]] - p.v[T[:, 0]], p.v[T[:, 2]] - p.v[T[:, 0]]))
        if n in ('Collar', 'HeadCloth', 'ApronFront', 'ApronBack', 'ShoulderCap.L', 'ShoulderCap.R', 'LegHem.L', 'LegHem.R', 'Belt'):       # sheets, and what was set lower under the collar: a texel takes from the outer side
            for dr in (.004, .008, .014, .022):
                bad = np.flatnonzero((fn[j] * Ns[m]).sum(1) < .3)
                if len(bad): hit[bad], j[bad], _ = t.near(X[m[bad]] + Ns[m[bad]] * dr)
        if n in ('HeadCloth', 'Collar', 'LegHem.L', 'LegHem.R', 'Belt'):                       # a fold over a fold: a texel that lies open on the low mesh never takes from a layer under another one
            LT = g['f'][g['skin'][g['f'][:, 0]] == k]; tl = Tree(g['v'], LT); lo_ = tl.rays(X[m] + Ns[m] * 6e-4, Ns[m], .03)[1] < 0; o_ = hit + Ns[m] * 5e-4; th, jh, _ = t.rays(o_, Ns[m], .02); bad = lo_ & (jh >= 0)
            t2, j2, _ = t.rays(o_ + Ns[m] * .021, -Ns[m], .021); fix = np.flatnonzero(bad & (j2 >= 0) & ((fn[np.maximum(j2, 0)] * Ns[m]).sum(1) > .2)); hit[fix] = (o_ + Ns[m] * .021)[fix] - Ns[m][fix] * t2[fix][:, None]; j[fix] = j2[fix]; print(n, 'texels lifted to the outer fold', len(fix), 'of', len(m))
        tri = p.v[T[j]]; v0, v1, v2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0], hit - tri[:, 0]; d00, d01, d11, d20, d21 = [(a * c).sum(1) for a, c in ((v0, v0), (v0, v1), (v1, v1), (v2, v0), (v2, v1))]; de = d00 * d11 - d01 ** 2 + 1e-20; u1, u2 = (d11 * d20 - d01 * d21) / de, (d00 * d21 - d01 * d20) / de; bn = np.stack([1 - u1 - u2, u1, u2], 1)
        nd = unit((vn[T[j]] * bn[..., None]).sum(1)); ok = (nd * Ns[m]).sum(1) > .25; Nd[m[ok]] = nd[ok]; H[m] = hit; mat[m] = [MN.index(x) for x in p.m[src[j]]]
LOW = Tree(g['v'], g['f'][g['skin'][g['f'][:, 0]] < 31]); open_ = np.flatnonzero(~lin & (LOW.rays(X + Ns * 6e-4, Ns, .03)[1] < 0))
for a_, b_ in [(f'Arm.{s}', f'ShoulderCap.{s}') for s in 'LR'] + [(x, f'LegHem.{s}') for s in 'LR' for x in ('Pelvis', f'Leg.{s}')] + [(x, 'Belt') for x in ('Pelvis', 'Trunk')]:      # where the thinned mesh lets a lower part look out a few mm through the one above, it wears that one's skin
    if which == 'Head': break
    m = open_[pt[open_] == PN.index(a_)]; p = P_(b_); T, src = tris(p.f); vn = normals(p.v, T); t = Tree(p.v, T); m = m[t.rays(H[m] - Ns[m] * 1e-3, Ns[m], .016)[1] >= 0]; o_ = X[m] + Ns[m] * .02; t2, j, bc = t.rays(o_, -Ns[m], .04); ok = (j >= 0) & ((t.N[np.maximum(j, 0)] * Ns[m]).sum(1) > .15); m, o_, t2, j, bc = m[ok], o_[ok], t2[ok], j[ok], bc[ok]
    if len(m): H[m] = o_ - Ns[m] * t2[:, None]; nd = unit(vn[T[j, 0]] * (1 - bc.sum(1))[:, None] + vn[T[j, 1]] * bc[:, :1] + vn[T[j, 2]] * bc[:, 1:]); ok = (nd * Ns[m]).sum(1) > .25; Nd[m[ok]] = nd[ok]; mat[m] = [MN.index(x) for x in p.m[src[j]]]
    print(a_, 'wears', b_, len(m))
own_of = np.concatenate([np.full(len(t_), i) for i, t_ in enumerate(allT)]); allV, allT, soft = np.vstack(allV), np.vstack(allT), np.concatenate(soft); beard = np.concatenate([np.full(len(tris(P_(PN[k]).f)[0]), PN[k] == 'Beard') for k in range(31)]); tr = Tree(allV, allT[~soft & ~beard]); ts = Tree(allV, allT[soft]); hard = ~np.isin(pt, [PN.index(n) for n in ('Collar', 'HeadCloth', 'ApronFront', 'ApronBack', 'Beard')])
num = lambda *a: [PN.index(x) for x in a]; TR, AR, CO = num('Trunk'), num('Arm.L', 'Arm.R', 'ShoulderCap.L', 'ShoulderCap.R'), num('Collar', 'Studs')      # what moves apart leaves no line of contact on the other: arm and trunk, head cloth and collar
notr, noar, onlyco = (Tree(allV, allT[k_]) for k_ in (~soft & ~beard & ~np.isin(own_of, TR), ~soft & ~beard & ~np.isin(own_of, AR), np.isin(own_of, CO))); isT, isA, isC = np.isin(pt, TR), np.isin(pt, AR), np.isin(pt, CO); rest = hard & ~isT & ~isA & ~isC
rg = np.random.default_rng(1); K = 40; D = unit(rg.normal(size=(K, 3))); ao, cav = np.zeros(len(X)), np.zeros(len(X))      # what hangs and moves shades itself, and the body only half
for d in D:
    d_ = np.where(((Nd @ d) < 0)[:, None], -d, d); d_ = unit(d_ + Nd * .6); t = ts.rays(H + Nd * 8e-4, d_, .15)[0]; t = np.where(hard, .5 * t + .5 * .15, t)
    for k_, T_ in ((rest, tr), (isT, noar), (isA, notr)):
        if k_.any(): t[k_] = np.minimum(t[k_], T_.rays(H[k_] + Nd[k_] * 6e-4, d_[k_], .15)[0])
    if isC.any(): t[isC] = onlyco.rays(H[isC] + Nd[isC] * 8e-4, d_[isC], .15)[0]
    ao += np.clip(t / .15, 0, 1) / K; cav += np.clip(t / .025, 0, 1) / K
L1, L2 = unit([.30, -.80, .50]), unit([-.30, .80, .50]); gl = np.maximum(Nd @ L1, Nd @ L2); v = ss(-.05, 1.05, gl) ** 1.3; HH = [unit(np.array(q_) + 0.) for q_ in ((.16, -.93, .33), (-.16, .93, .33))]; hi = np.maximum(Nd @ HH[0], Nd @ HH[1]).clip(0, 1) ** 26; band = (.08 + .80 * v + .38 * hi) * (.25 + .75 * np.clip((cav - .35) / .55, 0, 1)) * (.55 + .45 * ao)
np.savez(W / f'bake_{which}.npz', idx=idx, nd=Nd.astype('f4'), mat=mat.astype('i1'), names=MN, ao=ao.astype('f4'), cav=cav.astype('f4'), band=band.astype('f4'), lin=lin)
def out(name, a):
    im = np.zeros((N, N, a.shape[1]), 'f4'); im[own] = a; i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); im = im[tuple(i)]; Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('u1')).save(W / f'{which}_{name}.png')
RP = np.array([[34, 15, 5], [88, 42, 11], [152, 80, 20], [206, 122, 34], [240, 160, 56], [255, 200, 96], [255, 232, 150], [255, 250, 214]]) / 255
FLAT = np.array([(200, 130, 50), (236, 180, 90), (232, 224, 206), (92, 146, 118), (38, 78, 66), (74, 58, 42), (66, 56, 48), (40, 36, 32)]) / 255; col = FLAT[mat] * (.62 + .38 * np.clip((cav - .3) / .6, 0, 1))[:, None]; m = mat == 0; col[m] = np.stack([np.interp(band[m], np.linspace(0, 1, 8), RP[:, i]) for i in range(3)], 1)
im = np.full((N, N), -1); im[own] = mat; A, B = im == 3, im == 4; mm = 1000 * np.linalg.norm(np.stack([R['dx'], R['dy']], 0), axis=-1).mean(0); near = np.minimum(np.where(A, ndimage.distance_transform_edt(~B), 99), np.where(B, ndimage.distance_transform_edt(~A), 99)); ln = np.where(A | B, near * mm, 99.)[own]; line = 1 - ss(.9, 1.7, ln); np.save(W / f'line_{which}.npy', line.astype('f4')); col = col * (1 - .75 * line)[:, None] + np.array([128, 122, 146]) / 255 * (.75 * line)[:, None]; out('flat', col)
v_, f, uv = q['v'], q['f'], q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; e1, e2 = v_[f[:, 1]] - v_[f[:, 0]], v_[f[:, 2]] - v_[f[:, 0]]; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; dt = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; dt = np.where(np.abs(dt) < 1e-12, 1e-12, dt); Tu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / dt[:, None]; Tv = (e2 * d1[:, :1] - e1 * d2[:, :1]) / dt[:, None]
t, bt = Tu[face], Tv[face]; t = unit(t - Ns * (t * Ns).sum(1)[:, None]); bt = unit(bt - Ns * (bt * Ns).sum(1)[:, None]); nm = unit(np.stack([(Nd * t).sum(1), -(Nd * bt).sum(1), np.maximum((Nd * Ns).sum(1), .1)], 1)); out('normal', nm * .5 + .5); print('done', which, {n: int((mat == i).sum()) for i, n in enumerate(MN)})
