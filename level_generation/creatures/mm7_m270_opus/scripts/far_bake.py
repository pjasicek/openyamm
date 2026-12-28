"""far_bake.py [levels]: the textures of the far levels, read from LOD0's: from every texel a ray along the normal finds the first LOD0 surface of the same part seen from outside (so eyes and dark sockets come through a flat face), averaged over the texel
-> work/reduce/maps/<level>_basecolor/orm/mask(/glow/normal).png. LOD1 gets a normal map (SPEC normal), the others do without."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; M = P / 'work/maps'; D = O / 'maps'; D.mkdir(exist_ok=True); SS = {'1': 2, '2': 4, '3': 4, 'w1': 3, 'w2': 4, 'w3': 6}; NM = ('1',); import os; SS = {'1': 1, '2': 2, '3': 2, 'w1': 2, 'w2': 2, 'w3': 3} if os.environ.get('DRAFT') else SS
un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
im = lambda f: np.asarray(Image.open(M / f), 'f4') / 255
SS.update({k + 'b': SS[k] for k in '123'}); NM = ('1', '1b'); TEETH = 97          # which brightness of LOD0's teeth (percentile) the flat paint of LOD1's teeth takes
def sources(sw):
    s = []
    for g, st in ([('Staff', 'm270_staff')] if sw else [('Body', 'm270'), ('Head', 'm270_head')]):
        z = np.load(P / f'work/frozen/geo_{g}.npz'); t = z['v'][z['f']]; b = im(f'{st}_basecolor.png')[..., :3]; o = im(f'{st}_orm.png')[..., :3]; m = im('m270_region_mask.png')[..., :3] if g == 'Body' else im('m270_head_region_mask.png')[..., :3] if g == 'Head' else np.zeros((4, 4, 3), 'f4'); gl = im('m270_crystal_glow.png')[..., :3] if sw else np.zeros((4, 4, 3), 'f4'); pn = np.array([str(x) for x in z['parts']])[z['part']]; ey = pn == 'Eye'
        s.append(dict(tri=t, uv=z['uv'], n=z['n'], part=z['part'], eye=ey, dark=np.zeros(len(t)), maps=[lin(b), o, m, lin(gl), im(f'{st}_normal.png')[..., :3] * 2 - 1]))
    return s
def take(a, uv): S = a.shape[0]; return a[np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1), np.clip((uv[:, 0] * S).astype(int), 0, a.shape[1] - 1)]
def frame(tri, uv):
    """T along +u, B along +v up, as the shader makes them"""
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]; a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; d = a[:, :1] * b[:, 1:] - a[:, 1:] * b[:, :1]; d = np.where(np.abs(d) < 1e-12, 1e-12, d); return un((e1 * b[:, 1:] - e2 * a[:, 1:]) / d), un((e2 * a[:, :1] - e1 * b[:, :1]) / d)
for l in sys.argv[1:] or list(SS):
    z = np.load(O / f'geo_{l}.npz'); q = np.load(O / f'uv_{l}.npz'); uv, N = q['uv'], int(q['size']); s = SS[l]; W = N * s; SRC = sources(l[0] == 'w'); f = z['f']; tri = z['v'][f]; st = z['src'][f]; fid = np.full((W, W), -1, 'i4'); bc = np.zeros((W, W, 3), 'f4'); T = uv * [W, -W] + [0, W]
    for i in range(len(f)):      # every sample of a chart, and a rim of one sample round it
        t = T[i]; lo, hi = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0), np.minimum(np.ceil(t.max(0)).astype(int) + 1, W); gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); a, b, c = t; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        w1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / d; w = np.stack([1 - w1 - w2, w1, w2], -1); ok = (w > -1e-6).all(-1); y, x = gy[ok].astype(int), gx[ok].astype(int); fid[y, x] = i; bc[y, x] = w[ok]
    on = np.flatnonzero(fid.ravel() >= 0); F = fid.ravel()[on]; w = bc.reshape(-1, 3)[on]; p = np.einsum('nk,nkc->nc', w, st[F]); n = un(np.einsum('nk,nkc->nc', w, z['n'][F])); fn = un(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); out = [np.zeros((len(on), c), 'f4') for c in (3, 3, SRC[0]['maps'][2].shape[2], 3, 3)]; miss = 0
    allT = np.concatenate([a['tri'] for a in SRC]); allU = np.concatenate([a['uv'] for a in SRC]); allN = np.concatenate([a['n'] for a in SRC]); allP = np.concatenate([a['part'] for a in SRC]); which = np.concatenate([np.full(len(a['tri']), i) for i, a in enumerate(SRC)]); aF = un(np.cross(allT[:, 1] - allT[:, 0], allT[:, 2] - allT[:, 0])); TT, BB = frame(allT, allU); t2, b2 = frame(tri, uv)
    G, gi = np.unique(z['grp'], axis=0, return_inverse=True); gi = gi.reshape(-1); face_ray = np.isin(np.array([x.split('.')[0] for x in z['lab'].astype(str)]), ['Skull', 'Jaw', 'Teeth', 'Crown', 'Knot'])
    for g in range(len(G)):
        k = np.flatnonzero(np.isin(allP, G[g][G[g] >= 0])); sel = np.flatnonzero(gi[F] == g); head = l[0] != 'w' and len(k) and face_ray[F[sel[0]]] if len(sel) else False
        if head and l[0] in '23' and z['lab'].astype(str)[F[sel[0]]] == 'Skull': k = np.flatnonzero(np.isin(allP, [i for i, nn in enumerate(np.load(P / 'work/rig.npz')['parts'].astype(str)) if nn.split('.')[0] in ('Skull', 'Teeth')]))
        # HF: how far in front the ray starts; long at skull and jaw, it would start behind the far wall of a socket and paint light bone into it
        A, e1, e2, fnk = allT[k, 0], allT[k, 1] - allT[k, 0], allT[k, 2] - allT[k, 0], aF[k]; H = .045 if head else .03; HF = {'1': .004, '2': .012, '3': .02}.get(l[0], H) if head and z['lab'].astype(str)[F[sel[0]]].split('.')[0] in ('Skull', 'Jaw', 'Teeth') else H; spine = False; rng = np.random.default_rng(1); r = rng.random((60 * len(k), 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]; ar = np.linalg.norm(np.cross(e1, e2), axis=1); pick = rng.choice(len(k), 60 * len(k), p=ar / ar.sum()); pts = A[pick] + e1[pick] * r[:, :1] + e2[pick] * r[:, 1:]; kd = cKDTree(pts)
        for a in range(0, len(sel), 20000):
            i = sel[a:a + 20000]; d = -n[i]; o = p[i] - d * HF; pv = np.cross(d[:, None], e2[None]); det = np.einsum('kc,nkc->nk', e1, pv); inv = 1 / np.where(np.abs(det) < 1e-14, 1e-14, det); tv = o[:, None] - A; u = np.einsum('nkc,nkc->nk', tv, pv) * inv; qv = np.cross(tv, e1[None]); v = np.einsum('nc,nkc->nk', d, qv) * inv; t = np.einsum('kc,nkc->nk', e2, qv) * inv
            hit = (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (t > 0) & (t < HF + H) & (-(d @ fnk.T) > (.05 if head and not spine else .35)); t = np.where(hit, t if head else np.abs(t - H), 9); j = t.argmin(1); r = np.arange(len(i)); got = t[r, j] < 9; uu, vv = u[r, j], v[r, j]
            if not got.all():
                m = np.flatnonzero(~got); miss += len(m); near = kd.query(p[i[m]], k=24)[1]; ok = np.einsum('mkc,mc->mk', fnk[pick[near]], fn[F[i[m]]]) > (.1 if head and not spine else .4); c = np.where(ok.any(1), ok.argmax(1), 0); c = near[np.arange(len(m)), c]; j[m] = pick[c]; x = pts[c] - A[j[m]]; E1, E2 = e1[j[m]], e2[j[m]]; d11, d12, d22 = (E1 * E1).sum(1), (E1 * E2).sum(1), (E2 * E2).sum(1); r1, r2 = (x * E1).sum(1), (x * E2).sum(1); dd = np.maximum(d11 * d22 - d12 ** 2, 1e-20); uu[m] = (d22 * r1 - d12 * r2) / dd; vv[m] = (d11 * r2 - d12 * r1) / dd
            b = np.clip(np.c_[1 - uu - vv, uu, vv], 0, 1); b /= b.sum(1, keepdims=True); jj = k[j]; UV = np.einsum('nk,nkc->nc', b, allU[jj])
            for w_ in range(len(SRC)):
                m = which[jj] == w_
                if not m.any(): continue
                for c in range(4): out[c][i[m]] = take(SRC[w_]['maps'][c], UV[m])
                if l in NM: nm = take(SRC[w_]['maps'][4], UV[m]); ns = un(np.einsum('nk,nkc->nc', b[m], allN[jj[m]])); out[4][i[m]] = un(TT[jj[m]] * nm[:, :1] + BB[jj[m]] * nm[:, 1:2] + ns * nm[:, 2:])
    if l[0] != 'w':              # the red discs have a picture of their own: dark, with the glow
        eg = lin(im('m270_eye_glow.png')[..., :3]); eu = np.concatenate([a['uv'] for a in SRC]); isE = np.concatenate([a['eye'] for a in SRC]); m = np.flatnonzero(z['lab'].astype(str)[F] == 'Eye')
        k = np.flatnonzero(isE); kd = cKDTree(allT[k].mean(1)); q_ = p[m]; j = k[kd.query(q_)[1]]; A, E1, E2 = allT[j, 0], allT[j, 1] - allT[j, 0], allT[j, 2] - allT[j, 0]; x = q_ - A; d11, d12, d22 = (E1 * E1).sum(1), (E1 * E2).sum(1), (E2 * E2).sum(1); r1, r2 = (x * E1).sum(1), (x * E2).sum(1); dd = d11 * d22 - d12 ** 2; b = np.clip(np.c_[1 - (d22 * r1 - d12 * r2) / dd - (d11 * r2 - d12 * r1) / dd, (d22 * r1 - d12 * r2) / dd, (d11 * r2 - d12 * r1) / dd], 0, 1); b /= b.sum(1, keepdims=True); out[3][m] = take(eg, np.einsum('nk,nkc->nc', b, eu[j])); out[0][m] = [.02, 0, 0]; out[1][m] = [1, 1, 0]; out[2][m] = 0; out[4][m] = n[m]
    if l[0] == '1':              # teeth: flat light paint in the tone of LOD0's lit teeth, so that they stand out of the dark mouth at the switch
        lb = z['lab'].astype(str)[F]
        for tn in ('Teeth.up', 'Teeth.low'):
            m = lb == tn
            if not m.any(): continue
            pj = [i for i, nn in enumerate(np.load(P / 'work/rig.npz')['parts'].astype(str)) if nn == tn]; k = np.flatnonzero(np.isin(allP, pj)); w_ = np.random.default_rng(2).dirichlet((1, 1, 1), 40 * len(k)); c = take(SRC[which[k[0]]]['maps'][0], np.einsum('nk,nkc->nc', w_, np.repeat(allU[k], 40, 0))); q_ = c.sum(1); c = c[(q_ > np.percentile(q_, TEETH - 15)) & (q_ < np.percentile(q_, min(TEETH + 15, 100)))].mean(0); out[0][m] = c * .68 + out[0][m] * .32; print(tn, 'flat paint', (enc(c) * 255).round())
    GF = P / 'scripts/far_gain.json'
    if GF.exists() and l[0] != 'w':
        import json; gn = json.loads(GF.read_text()).get(l, {}); out[0] = np.minimum(out[0] * np.array([gn.get(x, gn.get(x.split('.')[0], 1.)) for x in z['lab'].astype(str)], 'f4')[F][:, None], .95)
    cnt = np.zeros(W * W, 'f4'); cnt[on] = 1; box = lambda a: a.reshape(N, s, N, s, -1).sum((1, 3)); cv = box(cnt)[..., 0]; idx = tuple(ndimage.distance_transform_edt(cv == 0, return_distances=False, return_indices=True))
    def lay(a): b = np.zeros((W * W, a.shape[1]), 'f4'); b[on] = a; return (box(b) / np.maximum(cv, 1)[..., None])[idx]
    if l in NM:                  # world normal of LOD0 against this level's own frame
        w_ = out[4]; tb = np.stack([(w_ * t2[F]).sum(1), (w_ * b2[F]).sum(1), np.maximum((w_ * n).sum(1), .2)], 1); out[4] = un(tb)
    sv = lambda a, x: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1').squeeze()).save(D / f'{l}_{x}.png', optimize=True)
    sv(enc(lay(out[0])), 'basecolor'); sv(lay(out[1]), 'orm'); mk = lay(out[2]); sv(mk, 'mask') if l[0] != 'w' else None; g_ = lay(out[3])
    sv(enc(g_), 'glow')
    if l in NM: sv(un(lay(out[4])) * .5 + .5, 'normal')
    print(l, N, 'samples', len(on), 'without a ray', miss, 'glow texels', int((g_.max(-1) > .05).sum()), flush=True)
