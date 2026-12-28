"""far_bake.py [levels]: the textures of the far levels, read from LOD0's: from every texel a ray along the normal finds the first LOD0 surface of the same part seen from outside (so eyes and dark sockets come through a flat face), averaged over the texel
-> work/reduce/maps/<level>_basecolor/orm/mask(/glow/normal).png. LOD1 gets a normal map (SPEC normal), the others do without."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; M = P / 'work/maps'; D = O / 'maps'; D.mkdir(exist_ok=True); SS = {'1': 2, '2': 4, '3': 4, '1b': 2, '2b': 4, '3b': 4}; NM = ('1', '1b')
un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
im = lambda f: np.asarray(Image.open(M / f), 'f4') / 255
_m = im('m628_region_mask.png'); MC = 1 if _m.ndim == 2 else _m.shape[2]; PARTS = np.load(P / 'work/frozen/rig.npz', allow_pickle=True)['parts'].astype(str)
def sources(sw):
    s = []
    for g, st in ([('Body', 'm628'), ('Head', 'm628_head'), ('Bow', 'm628_bow')]):
        z = np.load(P / f'work/frozen/geo_{g}.npz'); t = z['v'][z['f']]; b = im(f'{st}_basecolor.png')[..., :3]; o = im(f'{st}_orm.png')[..., :3]; m = im('m628_region_mask.png') if g == 'Body' else np.zeros((4, 4, MC), 'f4'); m = m[..., None] if m.ndim == 2 else m; gl = np.zeros((4, 4, 3), 'f4')
        s.append(dict(tri=t, uv=z['uv'], n=z['n'], part=z['part'], maps=[lin(b), o, m, lin(gl), im(f'{st}_normal.png')[..., :3] * 2 - 1]))
    return s
def take(a, uv): S = a.shape[0]; return a[np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1), np.clip((uv[:, 0] * S).astype(int), 0, a.shape[1] - 1)]
def frame(tri, uv):
    """T along +u, B along +v up, as the shader makes them"""
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]; a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; d = a[:, :1] * b[:, 1:] - a[:, 1:] * b[:, :1]; d = np.where(np.abs(d) < 1e-12, 1e-12, d); return un((e1 * b[:, 1:] - e2 * a[:, 1:]) / d), un((e2 * a[:, :1] - e1 * b[:, :1]) / d)
for l in sys.argv[1:] or list(SS):
    z = dict(np.load(O / f'geo_{l}.npz')); q = dict(np.load(O / f'uv_{l}.npz')); uv, N = q['uv'], int(q['size']); s = SS[l]; W = N * s; SRC = sources(l[0] == 'w'); f = z['f']; tri = z['v'][f]; st = z['src'][f]; fid = np.full((W, W), -1, 'i4'); bc = np.zeros((W, W, 3), 'f4'); T = uv * [W, -W] + [0, W]
    for i in range(len(f)):      # every sample of a chart, and a rim of one sample round it
        t = T[i]; lo, hi = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0), np.minimum(np.ceil(t.max(0)).astype(int) + 1, W); gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); a, b, c = t; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        w1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / d; w = np.stack([1 - w1 - w2, w1, w2], -1); ok = (w > -1e-6).all(-1); y, x = gy[ok].astype(int), gx[ok].astype(int); fid[y, x] = i; bc[y, x] = w[ok]
    on = np.flatnonzero(fid.ravel() >= 0); F = fid.ravel()[on]; w = bc.reshape(-1, 3)[on]; p = np.einsum('nk,nkc->nc', w, st[F]); n = un(np.einsum('nk,nkc->nc', w, z['n'][F])); fn = un(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); out = [np.zeros((len(on), c), 'f4') for c in (3, 3, SRC[0]['maps'][2].shape[2], 3, 3)]; miss = 0
    allT = np.concatenate([a['tri'] for a in SRC]); allU = np.concatenate([a['uv'] for a in SRC]); allN = np.concatenate([a['n'] for a in SRC]); allP = np.concatenate([a['part'] for a in SRC]); which = np.concatenate([np.full(len(a['tri']), i) for i, a in enumerate(SRC)]); aF = un(np.cross(allT[:, 1] - allT[:, 0], allT[:, 2] - allT[:, 0])); TT, BB = frame(allT, allU); t2, b2 = frame(tri, uv)
    vn_ = np.zeros_like(z['v']); fc_ = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); [np.add.at(vn_, f[:, q_], fc_) for q_ in range(3)]; own = un(np.einsum('nk,nkc->nc', w, un(vn_)[f[F]]))      # smooth normal of the thinned surface itself: direction of the rays where several parts are painted onto one
    G, gi = np.unique(z['grp'], axis=0, return_inverse=True); gi = gi.reshape(-1); ANY = np.isin(z['lab'].astype(str), z['first'].astype(str)) if 'first' in z else np.zeros(len(f), bool); face_ray = np.isin(np.array([x.split('.')[0].split('|')[0] for x in z['lab'].astype(str)]), ['Skull', 'Jaw'])
    def one(g):
        miss = 0; got_ = []
        k = np.flatnonzero(np.isin(allP, G[g][G[g] >= 0])); sel = np.flatnonzero(gi[F] == g); head = l[0] != 'w' and len(k) and face_ray[F[sel[0]]] if len(sel) else False
        if head and l[0] == '3' and z['lab'].astype(str)[F[sel[0]]].startswith('Skull'): k = np.flatnonzero(np.isin(allP, [i for i, nn in enumerate(PARTS) if nn.split('.')[0] in ('Skull', 'Teeth')]))
        A, e1, e2, fnk = allT[k, 0], allT[k, 1] - allT[k, 0], allT[k, 2] - allT[k, 0], aF[k]; H = .045 if head else .06 if len(sel) and ANY[F[sel[0]]] else .03; spine = z['lab'].astype(str)[F[sel[0]]] in ('Neck', 'Back') if len(sel) else False; rng = np.random.default_rng(1); r = rng.random((60 * len(k), 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]; ar = np.linalg.norm(np.cross(e1, e2), axis=1); pick = rng.choice(len(k), 60 * len(k), p=ar / ar.sum()); pts = A[pick] + e1[pick] * r[:, :1] + e2[pick] * r[:, 1:]; kd = cKDTree(pts)
        A0, E10, E20, FN0, K0 = A, e1, e2, fnk, k; lo_, hi_ = np.minimum(np.minimum(A, A + e1), A + e2), np.maximum(np.maximum(A, A + e1), A + e2); sel = sel[np.argsort(F[sel], kind='stable')]      # samples of one face lie together: only LOD0 triangles near the batch are tested
        for a in range(0, len(sel), 3000):
            i = sel[a:a + 3000]; d = -np.where(ANY[F[i]][:, None], own[i], n[i]); d = un(d + np.array([0, 1.6, 0]) * np.clip((-.045 - p[i][:, 1:2]) / .02, 0, 1) * (n[i][:, 1:2] < .1)) if head else d; o = p[i] - d * H; q0, q1 = np.minimum(o, o + 2 * H * d).min(0) - 1e-4, np.maximum(o, o + 2 * H * d).max(0) + 1e-4; c_ = np.flatnonzero((lo_ <= q1).all(1) & (hi_ >= q0).all(1)); c_ = c_ if len(c_) else np.arange(1); A, e1, e2, fnk = A0[c_], E10[c_], E20[c_], FN0[c_]; pv = np.cross(d[:, None], e2[None]); det = np.einsum('kc,nkc->nk', e1, pv); inv = 1 / np.where(np.abs(det) < 1e-14, 1e-14, det); tv = o[:, None] - A; u = np.einsum('nkc,nkc->nk', tv, pv) * inv; qv = np.cross(tv, e1[None]); v = np.einsum('nc,nkc->nk', d, qv) * inv; t = np.einsum('kc,nkc->nk', e2, qv) * inv
            hit = (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (t > 0) & (t < 2 * H) & (-(d @ fnk.T) > (.05 if head and not spine else .35)); t = np.where(hit, t if head or ANY[F[sel[0]]] else np.abs(t - H), 9); j = t.argmin(1); r = np.arange(len(i)); got = t[r, j] < 9; uu, vv = u[r, j], v[r, j]; j = c_[j]
            if not got.all():
                m = np.flatnonzero(~got); miss += len(m); near = kd.query(p[i[m]], k=24)[1]; ok = np.einsum('mkc,mc->mk', FN0[pick[near]], fn[F[i[m]]]) > (.1 if head and not spine else .4); c = np.where(ok.any(1), ok.argmax(1), 0); c = near[np.arange(len(m)), c]; j[m] = pick[c]; x = pts[c] - A0[j[m]]; E1, E2 = E10[j[m]], E20[j[m]]; d11, d12, d22 = (E1 * E1).sum(1), (E1 * E2).sum(1), (E2 * E2).sum(1); r1, r2 = (x * E1).sum(1), (x * E2).sum(1); dd = np.maximum(d11 * d22 - d12 ** 2, 1e-20); uu[m] = (d22 * r1 - d12 * r2) / dd; vv[m] = (d11 * r2 - d12 * r1) / dd
            b = np.clip(np.c_[1 - uu - vv, uu, vv], 0, 1); b /= b.sum(1, keepdims=True); jj = K0[j]; UV = np.einsum('nk,nkc->nc', b, allU[jj])
            for w_ in range(len(SRC)):
                m = which[jj] == w_
                if not m.any(): continue
                for c in range(4): out[c][i[m]] = take(SRC[w_]['maps'][c], UV[m])
                if l in NM: nm = take(SRC[w_]['maps'][4], UV[m]); ns = un(np.einsum('nk,nkc->nc', b[m], allN[jj[m]])); out[4][i[m]] = un(TT[jj[m]] * nm[:, :1] + BB[jj[m]] * nm[:, 1:2] + ns * nm[:, 2:])
        return sel, [o[sel] for o in out], miss
    from multiprocessing import get_context
    with get_context('fork').Pool(4) as pool:
        for sel, o_, m_ in pool.imap_unordered(one, sorted(range(len(G)), key=lambda g: -(gi[F] == g).sum())):
            miss += m_; [out[c].__setitem__(sel, o_[c]) for c in range(5)]
    if l[0] in '23' and np.any(z['lab'].astype(str) == 'Bow.Riser.a'):          # the riser is a closed box here: its three holes are painted
        from scipy.sparse.csgraph import connected_components; ln = z['lab'].astype(str)
        for nm_ in ('Bow.Riser.a', 'Bow.Riser.b'):
            m = np.flatnonzero(ln[F] == nm_); X = tri[ln == nm_].reshape(-1, 3); X0 = allT[allP == list(PARTS).index('Bow.Riser')].reshape(-1, 3); X = X0[cKDTree(X).query(X0)[0] < .08]; E = X - X.mean(0); E = E[np.linalg.norm(E, axis=1) < .115]; c = X.mean(0); ax = np.linalg.svd(np.unique(E.round(5), axis=0), full_matrices=False)[2]; y = (p[m] - c) @ ax.T; hole = np.min([np.hypot(y[:, 0] - q_, y[:, 2]) for q_ in (-.05, 0, .05)], axis=0) < .0175; out[0][m[hole]] = .05 if l[0] == '2' else .1;      # LOD3: grey, as the holes average over grass, stone and sky
            print(nm_, 'hole samples', int(hole.sum()), 'of', len(m), 'middle off by mm', np.round((X.mean(0) - tri[ln == nm_].reshape(-1, 3).mean(0)) * 1000, 1))
    GF = P / 'scripts/far_gain.json'
    if GF.exists() and l[0] != 'w':
        import json; gn = json.loads(GF.read_text()).get(l[0], {}); MP = dict(Chestbone='Spine', Lumbar='Spine', Neck='Spine', Back='Spine', Finger='Hand', Carpus='Hand', Palm='Hand', Mitt='Hand', Thumb='Hand', Toe='Foot', Ulna='Fore', Radius='Fore', Forearm='Fore', Tibia='Shin', Fibula='Shin')
        out[0] = np.minimum(out[0] * np.array([gn[x.split('|')[0]] if x.split('|')[0] in gn else gn.get(('Foot' if 'toe' in x else 'Hand') if x.startswith('Meta.') else MP.get(x.split('.')[0], x.split('.')[0]), 1.) for x in z['lab'].astype(str)], 'f4')[F][:, None], .95)
    cnt = np.zeros(W * W, 'f4'); cnt[on] = 1; box = lambda a: a.reshape(N, s, N, s, -1).sum((1, 3)); cv = box(cnt)[..., 0]; idx = tuple(ndimage.distance_transform_edt(cv == 0, return_distances=False, return_indices=True))
    def lay(a): b = np.zeros((W * W, a.shape[1]), 'f4'); b[on] = a; return (box(b) / np.maximum(cv, 1)[..., None])[idx]
    if l in NM:                  # world normal of LOD0 against this level's own frame
        w_ = out[4]; tb = np.stack([(w_ * t2[F]).sum(1), (w_ * b2[F]).sum(1), np.maximum((w_ * n).sum(1), .2)], 1); out[4] = un(tb)
    sv = lambda a, x: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1').squeeze()).save(D / f'{l}_{x}.png', optimize=True)
    sv(enc(lay(out[0])), 'basecolor'); sv(lay(out[1]), 'orm'); mk = lay(out[2]); sv(mk, 'mask'); g_ = lay(out[3])
    if l in NM: sv(un(lay(out[4])) * .5 + .5, 'normal')
    print(l, N, 'samples', len(on), 'without a ray', miss, 'glow texels', int((g_.max(-1) > .05).sum()), flush=True)
