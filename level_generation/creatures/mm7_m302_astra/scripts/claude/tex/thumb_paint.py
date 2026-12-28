"""thumb_paint.py: fills the new thumb's chart in the body maps from the old thumb's paint (nearest place that looks the same way); after compose.py, before ramps.py. Source: work/tex/thumb_src (maps and mesh before the cut)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[3]; WD = P / 'work/tex'; Q = WD / 'thumb_src'; M = WD / 'maps'; r = np.load(Q / 'rect.npz'); N = int(r['N']); x0, y0, w, h = (int(r[k]) for k in 'xywh'); g = np.load(WD / 'frozen/geo_Body.npz'); a = np.load(Q / 'geo_Body.npz'); rig = np.load(Q / 'rig.npz', allow_pickle=True); nm = [str(x) for x in rig['names']]; W = rig['w'].astype(float)
px = g['uv'] * [N, -N] + [0, N]; k = np.flatnonzero((px[..., 0].min(1) >= x0 - 1) & (px[..., 0].max(1) <= x0 + w + 1) & (px[..., 1].min(1) >= y0 - 1) & (px[..., 1].max(1) <= y0 + h + 1)); assert len(k) > 100, len(k)
pos = np.zeros((h, w, 3)); nor = np.zeros((h, w, 3)); own = np.zeros((h, w), bool); yy, xx = np.mgrid[0:h, 0:w] + .5
for i in k:
    t = px[i] - [x0, y0]; d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1]); b = ((xx - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (yy - t[0, 1])) / d; c = ((t[1, 0] - t[0, 0]) * (yy - t[0, 1]) - (xx - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (b >= -1e-3) & (c >= -1e-3) & (b + c <= 1.001); B = np.stack([1 - b[m] - c[m], b[m], c[m]], 1); pos[m] = B @ g['v'][g['f'][i]]; nor[m] = B @ g['n'][i]; own[m] = True
th = W[:, [nm.index(f'B_L_Finger4{j}') for j in (0, 1, 2)]].sum(1); ot = W[:, [nm.index(f'B_L_Finger{i}{j}') for i in range(4) for j in range(3)]].sum(1); f = np.flatnonzero(th[a['f']].sum(1) > ot[a['f']].sum(1) + .6); T = a['v'][a['f'][f]]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); rng = np.random.default_rng(1); j = rng.choice(len(f), 90000, p=ar / ar.sum()); b = rng.dirichlet((1, 1, 1), len(j)); p = np.einsum('ij,ijk->ik', b, T[j]); n = np.einsum('ij,ijk->ik', b, a['n'][f][j]); n /= np.linalg.norm(n, axis=1)[:, None]; uv = np.einsum('ij,ijk->ik', b, a['uv'][f][j]) * [N, -N] + [0, N]
# along the thumb the place counts, round it mostly the direction
L_ = np.asarray(Image.open(Q / 'm302_body_base.png').convert('L')).astype(float); lu = L_[np.clip(uv[:, 1].astype(int), 0, N - 1), np.clip(uv[:, 0].astype(int), 0, N - 1)]; ok = lu > .62 * np.median(lu); p, n, uv = p[ok], n[ok], uv[ok]      # no contact shadow
ax = np.linalg.svd(p - p.mean(0), full_matrices=False)[2][0]; key = lambda p, n: np.c_[(p @ ax) * 1000, (n - np.outer(n @ ax, ax)) * 16, n @ ax * 5]; nn = nor[own] / np.linalg.norm(nor[own], axis=1)[:, None]; dd, q = cKDTree(key(p, n)).query(key(pos[own], nn), 4); wt = 1 / (dd + .8); wt /= wt.sum(1, keepdims=True)
from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
ii = distance_transform_edt(~own, return_distances=False, return_indices=True)
C3 = np.asarray(Image.open(Q / 'm302_body_base.png').convert('RGB')).astype(float); col = C3[np.clip(uv[:, 1].astype(int), 0, N - 1), np.clip(uv[:, 0].astype(int), 0, N - 1)]; sat = (col[:, 0] - col[:, 2]) / col[:, 0]; gr = col[:, 1] / col[:, 0]; jt = np.array([rig['pos'][nm.index(f'B_L_Finger4{i}')] for i in (1, 2)]); ax2 = jt[1] - jt[0]; ax2 /= np.linalg.norm(ax2); al = (p - jt[1]) @ ax2 * 1000; end = al > 4; nail = end & (gr > np.quantile(gr[end], .85)) & (col.sum(1) > np.quantile(col[end].sum(1), .5)); nd = n[nail].mean(0); nd -= ax2 * (nd @ ax2); nd /= np.linalg.norm(nd); nc = np.median(col[nail], 0); print('nail', int(nail.sum()), 'points, colour', nc.round(), 'direction', nd.round(2))
A2 = np.full((h, w), -99.); A2[own] = (pos[own] - jt[1]) @ ax2 * 1000; tn = pos[own] - (jt[1] + np.outer((pos[own] - jt[1]) @ ax2, ax2)); nw_ = nor[own] - np.outer(nor[own] @ ax2, ax2); nw_ /= np.maximum(np.linalg.norm(nw_, axis=1), 1e-9)[:, None]; ac = np.zeros((h, w)) + 9; ac[own] = np.arccos(np.clip(nw_ @ nd, -1, 1)); top = A2[own].max(); e_ = np.sqrt((ac / .62) ** 2 + ((A2 - (top - 12)) / 8.5) ** 2); NAIL = np.clip((1.05 - e_) / .16, 0, 1); RIM = np.exp(-((e_ - 1.05) / .13) ** 2)
for name in ('base', 'orm', 'normal', 'mask'):
    s = np.asarray(Image.open(Q / f'm302_body_{name}.png')).astype(float); o = Image.open(M / f'm302_body_{name}.png'); mode = o.mode; o = np.array(o); K = s.shape[0] / N; s = s[..., None] if s.ndim == 2 else s; o = o[..., None] if o.ndim == 2 else o; k_ = N // s.shape[0]; assert s.shape == o.shape and x0 % 2 == y0 % 2 == 0
    e = np.zeros((h, w, s.shape[2]))
    if name == 'normal': e[...] = [128, 128, 255][:s.shape[2]] if s.shape[2] == 3 else 128
    else:
        c = np.stack([map_coordinates(s[..., z], [uv[q, 1] / k_ - .5, uv[q, 0] / k_ - .5], order=1, mode='nearest') for z in range(s.shape[2])], -1); e[own] = (c * wt[..., None]).sum(1)
        if name == 'base': e = (e * (1 - NAIL[..., None]) + nc * NAIL[..., None]) * (1 - .3 * RIM[..., None])
        e = e[ii[0], ii[1]]
    if k_ > 1: e = e[:h // k_ * k_, :w // k_ * k_].reshape(h // k_, k_, w // k_, k_, -1).mean((1, 3))
    o[y0 // k_:y0 // k_ + e.shape[0], x0 // k_:x0 // k_ + e.shape[1]] = np.clip(e + .5, 0, 255).astype('u1'); Image.fromarray(o[..., 0] if o.shape[2] == 1 else o, mode).save(M / f'm302_body_{name}.png')
print('thumb painted', int(own.sum()), 'texels', len(k), 'faces from', len(f))
