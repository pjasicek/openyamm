"""Own UVs and own maps of the far models, from the finished maps of the near one: unwrap.py, then maps.py [1 2 3]. work/lod/lod<i>.npz gets uv (v up) and head; work/maps/far<i>[_head]_{basecolor,normal,orm,region_mask}.png.
A texel asks two rays along its normal for the near surface: first from 26 mm outside for the pieces this level left out (cords, pins, locks, at level 3 the fur), so they stay in the picture and still cover the skin; then for its own
piece, nearest face that looks the same way. Four samples per texel; the near maps are read at the size the far map can hold; the normal map is turned into the far model's own frame."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts/pt'), str(P / 'scripts/lod'), str(P.parent / 'claude_shared')]
from PIL import Image
from scipy import ndimage
import raster
from bvh import Tree
from gutter_fill import coverage, pad
M, D, FR = P / 'work/maps', P / 'work/lod', P / 'work/frozen'; nrm = raster.nrm; SIZE = {1: (1024, 512), 2: (512, 256), 3: (256, 256)}; KIND = ('basecolor', 'region_mask', 'normal', 'orm')
g = np.load(FR / 'rig.npz', allow_pickle=True); V, F = g['v'], g['f']; UV, NC, SET, FRM = np.zeros((len(F), 3, 2)), np.zeros((len(F), 3, 3)), np.zeros(len(F), int), np.zeros((len(F), 3, 3, 2))
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
CP = connected_components(coo_matrix((np.ones(2 * len(F)), np.r_[F[:, :2], F[:, 1:]].T), (len(V),) * 2), False)[1][F[:, 0]]
for k, s in enumerate(('Body', 'Head')): q = np.load(FR / f'geo_{s}.npz'); UV[q['tri']] = q['uv'] * [1, -1] + [0, 1]; NC[q['tri']] = nrm(q['n']); SET[q['tri']] = k
for i in range(len(F)): FRM[i, :, :, 0], FRM[i, :, :, 1] = raster.frame(V[F[i]], UV[i], NC[i])
SRC = {}
def near_map(kind, k, px):
    """near map as float, brought down to about px texels in colour that is linear for the base colour"""
    if (kind, k, px) not in SRC:
        a = np.asarray(Image.open(M / f"{('m214', 'm214_head')[k]}_{kind}.png")); a = a[..., None] if a.ndim == 2 else a; a = a.astype('f4') / 255; a = a ** 2.2 if kind == 'basecolor' else a; n = max(1, a.shape[0] // max(px, 1)); n = 2 ** int(np.log2(n)); a = a.reshape(a.shape[0] // n, n, a.shape[1] // n, n, -1).mean((1, 3)); SRC[kind, k, px] = a
    return SRC[kind, k, px]
def read(a, uv): return np.stack([ndimage.map_coordinates(a[..., c], [uv[:, 1] * a.shape[0] - .5, uv[:, 0] * a.shape[1] - .5], order=1, mode='nearest') for c in range(a.shape[2])], -1)
def bake(level):
    z = dict(np.load(D / f'lod{level}.npz')); px = SIZE[level]
    assert 'uv' in z, 'unwrap.py first'
    gone = np.isin(CP, z['drop'])
    for h in (0, 1):
        k = z['head'] == h; f = z['f'][k]; uv = z['uv'][k] * [1, -1] + [0, 1]; cp = z['comp'][k]; S = px[h]; N = S * 4 if S < 1024 else 2048; own = np.zeros((N, N), bool); x = np.zeros((N, N, 3)); n = np.zeros((N, N, 3)); tu, tv, cm = np.zeros((N, N, 3)), np.zeros((N, N, 3)), np.full((N, N), -1)
        for i, r, c, b in raster.tris2d(uv * N, N, N): b = np.clip(b, 0, 1); b /= b.sum(1)[:, None]; m = nrm(b @ z['n'][f[i]]); own[r, c] = True; x[r, c] = b @ z['v'][f[i]]; n[r, c] = m; cm[r, c] = cp[i]; tu[r, c], tv[r, c] = raster.frame(z['v'][f[i]], uv[i], m)
        p, q, w = x[own], n[own], cm[own]; face = np.full(len(p), -1); bar = np.zeros((len(p), 3))
        for c_ in np.unique(w):                            # its own piece: the nearer of the two hits in and out that look the same way, else the nearest corner
            m = np.flatnonzero(w == c_); t = np.flatnonzero(CP == c_); T_ = Tree(V, F[t]); best = np.full(len(m), 9.)
            for sg in (1, -1):
                s_, h_, b_ = T_.trace(p[m] - sg * q[m] * 4e-4, sg * q[m], .05, 0); ok = h_ >= 0; fn = np.zeros((len(m), 3)); e = V[F[t[h_[ok]]]]; fn[ok] = nrm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])); u = ok & ((fn * q[m]).sum(1) > .15) & (s_ < best); face[m[u]] = t[h_[u]]; bar[m[u]] = b_[u]; best[u] = s_[u]
            l = m[face[m] < 0]
            if len(l): from scipy.spatial import cKDTree; cn = V[F[t]].mean(1); B_ = np.array([[.98, .01, .01], [.01, .98, .01], [.01, .01, .98], [1/3] * 3, [.5, .48, .02], [.02, .5, .48], [.48, .02, .5]]); S_ = np.einsum('ab,tbc->tac', B_, V[F[t]]).reshape(-1, 3); j = cKDTree(S_).query(p[l])[1]; face[l] = t[j // 7]; bar[l] = B_[j % 7]
        nd = 0
        if gone.any():
            t = np.flatnonzero(gone); T_ = Tree(V, F[t]); o = p + q * .026; s_, h_, b_ = T_.trace(o, -q, .034, 1); u = h_ >= 0; u &= np.isin(w, SKINS[level]); e = V[F[t[np.maximum(h_, 0)]]]; fn = nrm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])); u &= (fn * q).sum(1) > .1; face[u] = t[h_[u]]; bar[u] = b_[u]; nd = int(u.sum())
        t = np.flatnonzero(CLOTH); T_ = Tree(V, F[t]); u = np.isin(w, SKIN_)      # skin that lies under cloth carries the cloth's picture: where a coarse skin comes through a coarse vest nothing shows
        if u.any():
            i_ = np.flatnonzero(u); s_, h_, b_ = T_.trace(p[i_] + q[i_] * .030, -q[i_], .0295, 1); e = V[F[t[np.maximum(h_, 0)]]]; fn = nrm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])); k_ = (h_ >= 0) & ((fn * q[i_]).sum(1) > .3); face[i_[k_]] = t[h_[k_]]; bar[i_[k_]] = b_[k_]; print('   skin under cloth', int(k_.sum()), 'of', len(i_))
        bar = np.clip(bar, 0, 1); bar /= bar.sum(1)[:, None]; u2 = np.einsum('nk,nkc->nc', bar, UV[face]); st = SET[face]; A = np.einsum('nk,nkab->nab', bar, FRM[face]); N0 = nrm(np.einsum('nk,nkc->nc', bar, NC[face])); cov = coverage(uv, S, S)
        idx = (np.arange(N)[:, None] // (N // S) * S + np.arange(N)[None] // (N // S))[own]; cnt = np.bincount(idx, minlength=S * S); near = tuple(ndimage.distance_transform_edt((cnt == 0).reshape(S, S), return_distances=False, return_indices=True))
        for kind in KIND:
            v = None
            for s in (0, 1):
                m = st == s
                if m.any(): r = read(near_map(kind, s, {1: 2048, 2: 1024, 3: 512}[level] // (1 if s == 0 else 2) if kind == 'basecolor' else 1024), u2[m]); v = np.zeros((len(p), r.shape[1])) if v is None else v; v[m] = r
            if kind == 'normal': t_ = v[:, :3] * 2 - 1; wn = nrm(A[..., 0] * t_[:, :1] - A[..., 1] * t_[:, 1:2] + N0 * t_[:, 2:]); R = dict(tu=tu, tv=tv, nor=n); v = raster.encode(wn, R, own)
            a = np.stack([np.bincount(idx, v[:, j], S * S) for j in range(v.shape[1])], -1) / np.maximum(cnt, 1)[:, None]; a = a.reshape(S, S, -1)[near]
            if kind == 'normal': a = nrm(a); a[..., 2] = np.maximum(a[..., 2], .35); a = nrm(a) * .5 + .5
            if kind == 'basecolor': a = np.clip(a, 0, 1) ** (1 / 2.2)
            im = pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov); Image.fromarray(im, 'RGBA' if im.shape[2] == 4 else 'RGB').save(M / f"far{level}{'_head' if h else ''}_{kind}.png")
        print(f"  far{level}{'_head' if h else ''}", S, 'samples', len(p), 'from left-out pieces', nd, flush=True)
def skins(level):
    """pieces that may show a left-out piece in their texture: body, clothes and hair shell, never the bow, the arrows or the hands' own guards"""
    PV = np.array([str(x) for x in g['parts']])[g['part']]; MT = np.array([str(x) for x in g['mats']])[g['mat']]; return [int(c) for c in np.unique(CP) if (lambda m, p, n: (m in ('Skin', 'Eye') and n > 1000) or m == 'Trousers' or (m == 'Vest') or (m == 'Hair' and n > 300) or p in ('Quiver', 'Bow') or m in ('Pocket', 'Pouch'))(MT[CP == c][0], PV[F[CP == c][0, 0]], int((CP == c).sum()))]
MT_ = np.array([str(x) for x in g['mats']])[g['mat']]; CLOTH = np.isin(MT_, ['Vest', 'Trousers', 'Guard', 'Edge']); SKIN_ = [int(c) for c in np.unique(CP) if 'Skin' in MT_[CP == c]]
SKINS = {i: skins(i) for i in (1, 2, 3)}
if __name__ == '__main__': a = sys.argv[1:]; [bake(int(i)) for i in ([x for x in a if x.isdigit()] or '123')]
