"""Own maps of the far models from the finished maps of the near one: maps.py [1 2 3] -> work/t/maps/far{,club}<i>_{color,normal,orm,mask}.png. A texel asks rays along its normal for the near surface: first from outside for the pieces this level
left out (studs, cords, nails), then its own piece, nearest face that looks the same way; skin under cloth carries the cloth's picture, so nothing shows where a coarse skin meets a coarse cloth. The normal map is turned into the far model's frame."""
import sys
from data import *
sys.path.insert(0, str(P.parent / 'claude_shared'))
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from bvh import Tree
from gutter_fill import coverage, pad
from unwrap_size import SIZE
M = P / 'work/t/maps'; STEM = dict(Skin='m440_skin', Gear='m440_gear', Head='m440_head', Club='m440_club')
def tris2d(p, H, W, grow=.02):
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H]); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if (hi <= lo).any() or abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def frame(v, uv, n):
    A = np.empty((len(n), 3, 3)); A[:, 0] = v[1] - v[0]; A[:, 1] = v[2] - v[0]; A[:, 2] = n; b = np.zeros((len(n), 3, 2)); b[:, 0] = uv[1] - uv[0]; b[:, 1] = uv[2] - uv[0]; A[np.abs(np.linalg.det(A)) < 1e-16] = np.eye(3); g = np.linalg.solve(A, b); return (g / np.maximum(np.linalg.norm(g, axis=1).max(1), 1e-9)[:, None, None]).transpose(2, 0, 1)
def encode(n, tu, tv, N): A = np.stack([tu, -tv, N], -1); bad = np.abs(np.linalg.det(A)) < 1e-6; A[bad] = np.eye(3); q = np.linalg.solve(A, n[..., None])[..., 0]; q[bad] = [0, 0, 1]; q[:, 2] = np.maximum(q[:, 2], .05); return unit(q)
SRC = {}
def near_map(kind, s, div):
    if (kind, s, div) not in SRC:
        a = np.asarray(Image.open(M / f'{STEM[s]}_{kind}.png').convert('RGB'), 'f4') / 255 if kind != 'mask' else (np.asarray(Image.open(M / 'm440_gear_mask.png'), 'f4') / 255 if s == 'Gear' else np.zeros((8, 8, 4), 'f4')); a = a ** 2.2 if kind == 'color' else a; n = div if a.shape[0] >= 512 else 1; SRC[kind, s, div] = a.reshape(a.shape[0] // n, n, a.shape[1] // n, n, -1).mean((1, 3))
    return SRC[kind, s, div]
def read(a, uv): return np.stack([ndimage.map_coordinates(a[..., c], [uv[:, 1] * a.shape[0] - .5, uv[:, 0] * a.shape[1] - .5], order=1, mode='nearest') for c in range(a.shape[2])], -1)
def bake(g, what, level):
    z = dict(np.load(D / f'{what}_lod{level}.npz')); S = SIZE[what][level]; N = S * 4 if S < 1024 else 2048; V, F = g['V'], g['F']; CP = g['CP']; f = z['f']; uv = z['uv'] * [1, -1] + [0, 1]; own = np.zeros((N, N), bool); x, n, tu, tv = (np.zeros((N, N, 3)) for _ in range(4)); cm = np.full((N, N), -1)
    for i, r, c, b in tris2d(uv * N, N, N): b = np.clip(b, 0, 1); b /= b.sum(1)[:, None]; m = unit(b @ z['n'][f[i]]); own[r, c] = True; x[r, c] = b @ z['v'][f[i]]; n[r, c] = m; cm[r, c] = z['comp'][i]; tu[r, c], tv[r, c] = frame(z['v'][f[i]], uv[i], m)
    p, q, w = x[own], n[own], cm[own]; face = np.full(len(p), -1); bar = np.zeros((len(p), 3)); nr = lambda e: unit(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]))
    for c_ in np.unique(w):
        m = np.flatnonzero(w == c_); t = np.flatnonzero(CP == c_); T = Tree(V, F[t]); best = np.full(len(m), 9.)
        for sg in (1, -1): s_, h_, b_ = T.trace(p[m] - sg * q[m] * 4e-4, sg * q[m], .05, 0); ok = h_ >= 0; fn = np.zeros((len(m), 3)); fn[ok] = nr(V[F[t[h_[ok]]]]); u = ok & ((fn * q[m]).sum(1) > .15) & (s_ < best); face[m[u]] = t[h_[u]]; bar[m[u]] = b_[u]; best[u] = s_[u]
        l = m[face[m] < 0]
        if len(l): B_ = np.array([[.98, .01, .01], [.01, .98, .01], [.01, .01, .98], [1 / 3] * 3, [.5, .48, .02], [.02, .5, .48], [.48, .02, .5]]); S_ = np.einsum('ab,tbc->tac', B_, V[F[t]]).reshape(-1, 3); fn = np.repeat(nr(V[F[t]]), 7, 0); j = cKDTree(np.c_[S_, fn * .02]).query(np.c_[p[l], q[l] * .02])[1]; face[l] = t[j // 7]; bar[l] = B_[j % 7]
    def cover(t, lift, reach, cond, dot):          # what lies over a texel takes its place
        if not len(t) or not cond.any(): return 0
        T = Tree(V, F[t]); i_ = np.flatnonzero(cond); s_, h_, b_ = T.trace(p[i_] + q[i_] * lift, -q[i_], reach, 1); k_ = (h_ >= 0) & ((nr(V[F[t[np.maximum(h_, 0)]]]) * q[i_]).sum(1) > dot); face[i_[k_]] = t[h_[k_]]; bar[i_[k_]] = b_[k_]; return int(k_.sum())
    if what == 'body':
        MT = g['MT']; PT = g['PT']; skin = np.isin(w, np.unique(CP[MT == 'Skin'])); near_head = p[:, 1] > 1.33; low = cover(np.flatnonzero(np.isin(PT, ['Vest', 'Belt', 'Wrap', 'Cuff', 'Greave']) | (PT == 'Helmet')), .028, .0275, skin, .3); tight = cover(np.flatnonzero(np.isin(PT, ['Skirt', 'Bicep pelt', 'Shin pelt'])), .016, .0155, skin & ~near_head, .3)
    gone = cover(np.flatnonzero(np.isin(CP, z['drop'])), .022, .030, np.ones(len(p), bool), .1)
    bar = np.clip(bar, 0, 1); bar /= bar.sum(1)[:, None]; u2 = np.einsum('nk,nkc->nc', bar, g['UV'][face]); st = g['SET'][face]; N0 = unit(np.einsum('nk,nkc->nc', bar, g['FN'][face])); A = np.zeros((len(p), 3, 2)); o = np.argsort(face, kind='stable'); cut = np.flatnonzero(np.diff(face[o])) + 1
    for s in np.split(o, cut): A[s, :, 0], A[s, :, 1] = frame(V[F[face[s[0]]]], g['UV'][face[s[0]]], N0[s])
    cov = coverage(uv, S, S); idx = (np.arange(N)[:, None] // (N // S) * S + np.arange(N)[None] // (N // S))[own]; cnt = np.bincount(idx, minlength=S * S); near = tuple(ndimage.distance_transform_edt((cnt == 0).reshape(S, S), return_distances=False, return_indices=True))
    for kind in ('color', 'normal', 'orm') + (('mask',) if what == 'body' else ()):
        v = np.zeros((len(p), 4 if kind == 'mask' else 3))
        for s in np.unique(st): m = st == s; v[m] = read(near_map(kind, s, {1: 1, 2: 2, 3: 4}[level]), u2[m])
        if kind == 'normal': t_ = v * 2 - 1; v = encode(unit(A[..., 0] * t_[:, :1] - A[..., 1] * t_[:, 1:2] + N0 * t_[:, 2:]), tu[own], tv[own], n[own])
        a = np.stack([np.bincount(idx, v[:, j], S * S) for j in range(v.shape[1])], -1) / np.maximum(cnt, 1)[:, None]; a = a.reshape(S, S, -1)[near]
        if kind == 'normal': a = unit(a); a[..., 2] = np.maximum(a[..., 2], .35); a = unit(a) * .5 + .5
        if kind == 'color': a = np.clip(a, 0, 1) ** (1 / 2.2)
        im = pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov); Image.fromarray(im, 'RGBA' if im.shape[2] == 4 else 'RGB').save(M / f"far{'club' if what == 'club' else ''}{level}_{kind}.png")
    print(what, level, S, 'samples', len(p), 'from left-out pieces', gone, *(['skin under cloth', low + tight] if what == 'body' else []), flush=True)
if __name__ == '__main__':
    B, K = body(False), club()
    for i in map(int, sys.argv[1:] or '123'): bake(B, 'body', i); bake(K, 'club', i)
