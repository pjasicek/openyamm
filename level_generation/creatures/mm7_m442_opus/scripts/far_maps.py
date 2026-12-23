"""Far models, step 3: far_maps.py: every texel of LOD2 and LOD3 reads base colour, roughness, region mask and the shaded normal from the nearest LOD0 texel that belongs to the same part, faces the same way and can be
seen (work/lod/open.npy). Reads work/maps/, writes work/maps/m442_lod<2|3>_*.png."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from geo import P, G, PT, load as geo, corner_normals
import raster
sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad
M = P / 'work/maps'; OP = np.load(P / 'work/lod/open.npy'); N = 2048; norm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1), 1e-9)[..., None]
def frames(v, f, uv, n, face):
    """tangent and bitangent (green up) of each texel of a triangle mesh"""
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; r = np.where(np.abs(r) < 1e-14, 1e-14, r); T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / r[:, None]; B = (e2 * d1[:, :1] - e1 * d2[:, :1]) / r[:, None]; t, b = norm(T)[face], norm(B)[face]; t = norm(t - n * (t * n).sum(-1)[:, None]); c = np.cross(n, t); return t, c * np.where((c * b).sum(-1) < 0, -1, 1)[:, None]
fam = lambda n: 'Sole' if n.endswith(('_sole', '_ball', '_heel')) else 'Trim' if n == 'BlouseHem' else next(x for x in ('Toggle', 'Ribbon', 'Boot', 'Skin', 'Eye', 'Hair', 'Tail', 'Hand', 'Sleeve', 'Blouse', 'Vest', 'Trim', 'Collar', 'Sash', 'Trousers', 'Hem') if n.startswith(x)); FA = np.array([fam(n) for n in PT]); S = {k: [] for k in ('pos', 'nor', 'nm', 'col', 'orm', 'mask', 'fam', 'see')}
for which, stem in (('Body', 'm442'), ('Head', 'm442_head')):
    q = geo(which); r = raster.load(which, N); own = r['part'] >= 0; own[1::2] = 0; own[:, 1::2] = 0; im = lambda f, m='RGB': np.asarray(Image.open(M / f).convert(m).resize((N, N), Image.BILINEAR if m == 'RGB' else Image.NEAREST), 'f4')[own] / 255; n = r['nor'][own]; face = r['face'][own]; t, b = frames(q['v'], q['f'], q['uv'], n, face); x = im(f'{stem}_normal.png') * 2 - 1
    p_ = r['pos'][own]; lips = (np.abs(p_[:, 0]) < .035) & (np.abs(p_[:, 2] - 1.413) < .022) & (p_[:, 1] < -.07) & (OP[q['fid']][face] < .33) & np.isin(FA[r['part'][own]], ['Skin']); S['pos'].append(p_); S['nor'].append(n); S['nm'].append(norm(t * x[:, :1] + b * x[:, 1:2] + n * x[:, 2:])); S['col'].append(im(f'{stem}_basecolor.png')); S['orm'].append(im(f'{stem}_orm.png')); S['mask'].append(im(f'{stem}_region_mask.png', 'RGBA')[:, :2] if which == 'Body' else np.zeros((own.sum(), 2), 'f4')); S['fam'].append(FA[r['part'][own]]); S['see'].append(np.where(lips, 0, OP[q['fid']][face]))
S = {k: np.concatenate(v) for k, v in S.items()}; ALSO = dict(Vest=('Vest', 'Trim', 'Toggle'), Blouse=('Blouse', 'Trim'), Trousers=('Trousers',), Sole=('Sole', 'Boot')); NEED = dict(Skin=.10, Vest=.10, Blouse=.10, Trousers=.08, Hair=.12, Sash=.05)
for lv, size in ((2, 1024), (3, 512)):
    q = np.load(P / f'work/lod/far{lv}.npz'); uv = np.load(P / f'work/lod/uv{lv}.npz'); assert (uv['f'] == q['f']).all(); uv = uv['uv']; K = size * 2; v, f = q['v'], q['f']; cn = corner_normals(v, f, 85); np.save(P / f'work/lod/n{lv}.npy', cn); names = q['fams'][q['fam']]; pos, nor = np.zeros((K, K, 3), 'f4'), np.zeros((K, K, 3), 'f4'); face = np.full((K, K), -1)
    for i, r, c, b in raster.tri((uv * [1, -1] + [0, 1]) * K, K, K): pos[r, c] = b @ v[f[i]]; nor[r, c] = b @ cn[i]; face[r, c] = i
    own = face >= 0; X, Nn, fc = pos[own], norm(nor[own]), face[own]; out = {k: np.zeros((len(X), n), 'f4') for k, n in (('col', 3), ('orm', 3), ('mask', 2), ('nm', 3))}
    for n in np.unique(names):
        m = names[fc] == n; src = np.nonzero(np.isin(S['fam'], ALSO.get(str(n), (n,))) & (S['see'] >= NEED.get(str(n), 0)))[0]
        d, i = cKDTree(np.c_[S['pos'][src], S['nor'][src] * .03]).query(np.c_[X[m], Nn[m] * .03], k=24, workers=4); i = src[i]; d = np.linalg.norm(S['pos'][i] - X[m][:, None], axis=2); turn = (S['nor'][i] * Nn[m][:, None]).sum(-1); cost = d + np.where(turn < .2, .05, 0) + .004 * (1 - turn); h = np.argsort(cost, axis=1)[:, :3]; j = np.take_along_axis(i, h, 1); w = 1 / (np.take_along_axis(cost, h, 1) + 2e-4) ** 2; w /= w.sum(1)[:, None]
        for k in out: out[k][m] = (S[k][j] * w[..., None]).sum(1) if k != 'mask' else S[k][j[:, 0]]
        if n == 'Skin':                                    # the face looks straight ahead: read it along that direction, or the coarse lips take the dark of the mouth to the skin above them
            fr = lambda p, q, w=.05: (np.abs(p[:, 0]) < w) & (p[:, 2] > 1.385) & (p[:, 2] < 1.53) & (p[:, 1] < -.075) & (q[:, 1] < -.25); g_ = np.nonzero(m)[0][fr(X[m], Nn[m])]; s_ = src[fr(S['pos'][src], S['nor'][src], .06)]; d2, i2 = cKDTree(S['pos'][s_][:, [0, 2]]).query(X[g_][:, [0, 2]], k=4, workers=4); w = 1 / (d2 + 2e-4) ** 2; w /= w.sum(1)[:, None]
            for k in ('col', 'orm', 'nm'): out[k][g_] = (S[k][s_[i2]] * w[..., None]).sum(1)
        print(f'LOD{lv} {n:9s} {int((names == n).sum()):4d} triangles, read from {np.median(d[:, 0]) * 1000:.1f} mm (95 %: {np.percentile(d[:, 0], 95) * 1000:.1f}), wrong side {100 * (cost.min(1) > .05).mean():.1f} %')
    t, b = frames(v, f, uv, Nn, fc); w = norm(out['nm']); fl = .25 if lv == 2 else .45; tn = np.stack([(w * t).sum(1), (w * b).sum(1), np.maximum((w * Nn).sum(1), .3)], 1); tn = norm(norm(tn) * (1 - fl) + np.array([0, 0, fl])); out['nm'] = tn * .5 + .5; cov = coverage(uv * [1, -1] + [0, 1], size, size); i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True))
    for k, name, mode in (('col', 'basecolor', 'RGB'), ('nm', 'normal', 'RGB'), ('orm', 'orm', 'RGB'), ('mask', 'region_mask', 'RGBA')):
        a = np.zeros((K, K, out[k].shape[1]), 'f4'); a[own] = out[k]; a = a[i]; a = a.reshape(size, 2, size, 2, -1).mean((1, 3)); a = np.concatenate([a, np.zeros((size, size, 2), 'f4')], -1) if k == 'mask' else a; Image.fromarray(pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov), mode).save(M / f'm442_lod{lv}_{name}.png')
