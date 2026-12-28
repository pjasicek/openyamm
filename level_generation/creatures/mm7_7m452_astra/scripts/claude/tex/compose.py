"""compose.py: work/tex/paint_*.npz + bake_*.npz -> work/tex/maps/{head,body,bill}_{basecolor,normal,orm,region_mask}.png. Always from the merged paint, never from an earlier result; settings in tune.json.
ORM: red = specular mask (openyamm_specular_mask), green roughness, blue metal. Mask: red tunic, green hose, blue topknot. Gutter fill last on every map."""
from tx import *
from PIL import Image
from scipy import ndimage
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad
G = ndimage.gaussian_filter; LU = np.array([.2126, .7152, .0722]); TN = json.loads((D / 'tune.json').read_text()); OUT = W / 'maps'; OUT.mkdir(exist_ok=True); FAM = lambda x: x[:-1] if x in ('FleeceL', 'FleeceR', 'BootL', 'BootR', 'SoleL', 'SoleR', 'CuffL', 'CuffR', 'StudL', 'StudR') else x
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space, so chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .006; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = np.ravel_multi_index(tuple(((pos[k] - lo) / h).astype(int).clip(0, sh - 1).T), sh); bl = lambda w: G(np.bincount(i, w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(bl(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(bl(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def wideP(c, p, q, sig):
    """mean colour round the points q over the points p"""
    lo = np.minimum(p.min(0), q.min(0)) - .03; h = min(.005, sig * .6); sh = np.ceil((np.maximum(p.max(0), q.max(0)) + .03 - lo) / h).astype(int); i = np.ravel_multi_index(tuple(((p - lo) / h).astype(int).clip(0, sh - 1).T), sh); bl = lambda w: G(np.bincount(i, w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(bl(np.ones(len(p))), 1e-6); u = ((q - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(bl(c[:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
SIZES = dict(Body=(2048, 2048, 1024, 1024), Head=(1024, 1024, 512, 1024), Bill=(1024, 1024, 512, 0)); ST = {}
data = {w: (texels(w), np.load(W / f'paint_{w}.npz'), np.load(W / f'bake_{w}.npz')) for w in ('Body', 'Head', 'Bill') if (W / f'paint_{w}.npz').exists()}
for which, ((g, t), z, bk) in data.items():
    N = SIZE[which]; own = t['face'] >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); pos = t['pos'][near].astype(float); nor = t['nor'][near]; tag = z['tag'][near]; lin = z['lin'][near]; col = z['col'].astype(float); fam = np.vectorize(FAM)(tag); ao = bk['ao'][near].astype(float); lum = col @ LU; hp = (lum / np.maximum(G(lum, 4), .03) - 1).clip(-.45, .45); orm = np.zeros((N, N, 3)); rel = np.zeros((N, N)); mask = np.zeros((N, N, 4))
    for n in np.unique(fam):
        m = (fam == n) & ~lin; k = m & own; q = {**TN['default'], **TN.get(n, {})}
        if not k.any(): continue
        c = col[m]; md = np.median(col[k], 0)
        if q['even']: b = wide3(col, m, k, pos, .03); c = c * np.clip((md / np.maximum(b, .02)) ** q['even'], .65, 1.55)
        o = own[m]; l = c @ LU; c = l[:, None] + q['sat'] * (c - l[:, None])
        if 'target' in q:
            med = np.median(c[o & ((pos[m][:, 2] > 1.5) if n == 'Skin' and which == 'Head' else True)], 0); c = c * (np.array(q['target']) / 255 / np.maximum(med, .02))
        l = c @ LU; mid = np.median(l[o]); new = mid * (np.maximum(l, 1e-4) / mid) ** q['contrast']; new = np.where(new > .85, .85 + (new - .85) * .35, new); c = c * (new / np.maximum(l, 1e-4))[:, None]
        if n == 'Blade': ed = ss(.40, .62, new); q_ = q['rough'] - .22 * ed
        else: q_ = q['rough']
        c = c * q.get('gain', 1.); col[m] = c; orm[m] = np.c_[np.full(m.sum(), q['spec']) * (.5 + .5 * ao[m]), np.clip(q_ - .30 * hp[m], .12, 1), np.full(m.sum(), q['metal'])]; rel[m] = q['relief']
        v = np.clip(col[k], 0, 1); lv = v @ LU; print(f'{which} {n:8s} median {(np.median(v, 0) * 255).round().astype(int).tolist()} luma {lv.mean():.3f} sd {lv.std():.3f} p5 {np.percentile(lv, 5):.2f} p95 {np.percentile(lv, 95):.2f}')
    ST[which] = dict(N=N, g=g, own=own, pos=pos, tag=tag, lin=lin, col=col, fam=fam, ao=ao, hp=hp, orm=orm, rel=rel, mask=mask, bn=bk['n'][near].astype(float))
# the skin of head and body meet in one tone: both take the common mean round the cut of the neck
if 'Head' in ST and 'Body' in ST:
    ms = {w: (ST[w]['fam'] == 'Skin') & ~ST[w]['lin'] for w in ('Head', 'Body')}; k = {w: ms[w] & ST[w]['own'] for w in ms}; near_ = lambda w: ST[w]['pos'][..., 2] > 1.36
    for sig in (.030, .012, .005):
        A = [(ST[w]['col'][k[w] & near_(w)], ST[w]['pos'][k[w] & near_(w)]) for w in ms]; new = {}
        for (c, p), w in zip(A, ms): m = ms[w] & near_(w); q = ST[w]['pos'][m]; dn = {'Head': len(A[1][0]) / len(A[0][0]) * .35, 'Body': 1}[w]; new[w] = (m, (wideP(np.r_[A[0][0], A[1][0]], np.r_[A[0][1], A[1][1]], q, sig) / np.maximum(wideP(c, p, q, sig), .02)).clip(.6, 1.6))
        for w, (m, f) in new.items(): ST[w]['col'][m] *= f; print('neck', w, 'sigma', sig, 'largest change', np.abs(f - 1).max().round(2))
    H = ST['Head']; g = H['g']; f = g['fid'] * 0; k_ = g['tag'] == 'Root'; F_ = g['f'][k_]; e_ = np.sort(np.vstack([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]), 1); u_, n_ = np.unique(e_, axis=0, return_counts=True); rim = g['v'][np.unique(u_[n_ == 1])]; ring = g['v'][np.unique(g['f'][g['tag'] == 'Ring'])].mean(0); rim = rim[np.linalg.norm(rim - ring, axis=1) > .020]
    from scipy.spatial import cKDTree
    m = H['fam'] == 'Root'; d = cKDTree(rim).query(H['pos'][m])[0] + .010 * H['hp'][m] * 2; w = ss(.000, .018, d); sk = k['Head'] & (H['pos'][..., 2] > 1.6); sc = wideP(H['col'][sk], H['pos'][sk], H['pos'][m], .012); H['col'][m] = H['col'][m] * w[:, None] + sc * .82 * (1 - w)[:, None]; H['fade'] = (m, w); print('topknot rim: texels fading into the scalp', round(float((w < .5).mean()), 2))
# belly of the tunic: the native hide lies as one softly curved piece. Broad shade of paint, bake and occlusion taken back; everything finer than 'fine' metres (the tooled pattern) stays
if 'Body' in ST and TN.get('belly'):
    B = ST['Body']; q = TN['belly']; m = (B['fam'] == 'Doublet') & ~B['lin']; k = m & B['own']; p = B['pos'][m]; a_ = np.degrees(np.abs(np.arctan2(p[:, 0], -(p[:, 1] - YC)))); w = ss(q['side'][1], q['side'][0], a_) * ss(q['top'][1], q['top'][0], p[:, 2]); hot = w > 0; pk = B['pos'][k]
    ck = B['col'][k]; fine = wideP(ck, pk, p, q['fine']) @ LU; wide = wideP(ck, pk, p, q['wide']) @ LU; f = (wide / np.maximum(fine, .01)) ** (q['paint'] * w); B['col'][m] *= f.clip(.6, 1.9)[:, None]
    g, t = data['Body'][0]; near = tuple(ndimage.distance_transform_edt(~B['own'], return_distances=False, return_indices=True)); F_ = t['face'][near][m]; A_ = np.stack([t['du'][F_], -t['dv'][F_], t['nor'][near][m]], 2).astype(float); hn = np.einsum('ijk,ik->ij', A_, B['bn'][m]); hn /= np.linalg.norm(hn, axis=1)[:, None]; kk = B['own'][m]; sm = wideP(hn[kk], p[kk], p, q['wide']); sm /= np.linalg.norm(sm, axis=1)[:, None]
    hn = hn * (1 - q['form'] * w)[:, None] + sm * (q['form'] * w)[:, None]; hn /= np.linalg.norm(hn, axis=1)[:, None]; tn = np.linalg.solve(A_ + 1e-9 * np.eye(3), hn[..., None])[..., 0]; tn /= np.linalg.norm(tn, axis=1)[:, None]; tn[:, 2] = np.maximum(tn[:, 2], .28); B['bn'][m] = tn / np.linalg.norm(tn, axis=1)[:, None]
    B['ao'][m] = 1 - (1 - B['ao'][m]) * (1 - q['paint'] * w); l2 = wideP(B['col'][k], pk, p[hot & kk], q['fine']) @ LU; print('belly: spread of the broad shade', round(float(np.std(np.log(fine[hot & kk] / wide[hot & kk]))), 3), '->', round(float(np.std(np.log(l2 / wide[hot & kk]))), 3))
for which, s_ in ST.items():
    globals().update(s_)
    for n in np.unique(fam): m = (fam == n) & ~lin; col[m] *= (1 - {**TN['default'], **TN.get(n, {})}['ao'] * (1 - ao[m]))[:, None]
    if lin.any(): r = G(np.random.default_rng(3).normal(size=(N, N)), 1.2); r /= r.std(); col[lin] = np.array(TN['lining']) / 255 * (1 + .12 * r[lin])[:, None] * (.35 + .65 * ao[lin])[:, None]; orm[lin] = [.02, .95, 0]
    mask[..., 0] = np.isin(fam, ('Doublet', 'Skirt', 'Lining')); mask[..., 1] = fam == 'Hose'; mask[..., 2] = np.isin(fam, ('Lock', 'Root'))
    if which == 'Body': mask[..., 1] *= ~lin
    if 'fade' in s_: mask[..., 2][fade[0]] = fade[1]
    nb = bn.copy(); nb[lin] = [0, 0, 1]; h = G(hp, .6); nb[..., :2] += np.stack([-ndimage.sobel(h, 1), ndimage.sobel(h, 0)], -1) / 8 * rel[..., None]; nb /= np.linalg.norm(nb, axis=2, keepdims=True)
    cov = coverage(g['uv'] * [1, -1] + [0, 1], N, N); st = which.lower()
    def save(a, f, size):
        if size: im = pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]) for c in range(im.shape[2])]; ch = ch if size == N else [c.resize((size, size), Image.BOX) for c in ch]; Image.merge('RGBA' if len(ch) == 4 else 'RGB', ch).save(OUT / f)
    a, b, c, d = SIZES[which]; save(col, st + '_basecolor.png', a); save(nb * .5 + .5, st + '_normal.png', b); save(orm, st + '_orm.png', c); save(mask, st + '_region_mask.png', d); np.savez_compressed(W / f'valid_{st}.npz', valid=own & ~lin)
print('COMPOSED')
