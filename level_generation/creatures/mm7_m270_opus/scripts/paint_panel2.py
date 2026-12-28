"""Panel round 2, point 16: paint of the new jaw branches. The bone of the jaw's own sides runs up the branch (its height along the jaw's length), at the foot it is the very colour of the chin beside it, the inner side and the top lie in the
shadow of mouth and cheekbone. Only the texels of the branches change; always from work/accepted_panel2/maps, so it can run again. Writes work/maps/m270_head_{basecolor,normal,orm}.png."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; import sys; ARG = dict(a.split('=', 1) for a in sys.argv[1:]); OUT = Path(ARG.get('out', P / 'work/maps')); SH = float(ARG.get('shade', .20))          # SH: shade of the inner side and the top; .50 until 28 Dec, a second darkening on top of the paint's own AO
q = np.load(ARG.get('geo', P / 'work/frozen/geo_Head.npz'), allow_pickle=True); PN = [str(x) for x in q['parts']]; V, f, uv, n, part = q['v'], q['f'], q['uv'], q['n'], q['part']; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
load = lambda k: np.asarray(Image.open(P / f'work/accepted_panel2/maps/m270_head_{k}.png').convert('RGB')).astype(float); C = load('basecolor'); H = len(C); tri = np.full((H, H), -1); pos = np.zeros((H, H, 3)); nor = np.zeros((H, H, 3))
for t in np.nonzero(part != PN.index('Eye'))[0]:          # the eyes have their own picture
    p = uv[t] * [H, -H] + [0, H] - .5; lo, hi = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int); x, y = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0] + 1, H)), np.arange(max(lo[1], 0), min(hi[1] + 1, H))); d = np.array([p[1] - p[0], p[2] - p[0]]).T
    if abs(np.linalg.det(d)) < 1e-9: continue
    b = np.einsum('ab,yxb->yxa', np.linalg.inv(d), np.stack([x, y], -1) - p[0]); w = np.stack([1 - b.sum(-1), b[..., 0], b[..., 1]], -1); m = w.min(-1) > -1e-6; yy, xx = y[m], x[m]; tri[yy, xx] = t; pos[yy, xx] = w[m] @ V[f[t]]; nor[yy, xx] = w[m] @ n[t]
nor /= np.linalg.norm(nor, axis=2, keepdims=True) + 1e-9; pt = np.where(tri >= 0, part[tri], -1); jaw = pt == PN.index('Jaw'); lab = np.zeros((H, H), bool); nh = 0
maps = {k: np.asarray(Image.open(P / f'work/accepted_panel2/maps/m270_head_{k}.png')).copy() for k in ('basecolor', 'normal', 'orm')}; out = {k: v.astype(float) for k, v in maps.items()}
for s, k in (('L', 1), ('R', -1)):
    o = pt == PN.index(f'Jaw.ramus.{s}'); a = pos[o]; src = np.argwhere(jaw & (nor[..., 0] * k > .55) & (pos[..., 0] * k > .012)); Q = pos[tuple(src.T)]; T = cKDTree(Q[:, 1:]); y0, y1 = np.percentile(Q[:, 1], [6, 94]); z0, z1 = np.percentile(Q[:, 2], [12, 88]); lo, hi = a.min(0), a.max(0); u = (a[:, 2] - lo[2]) / (hi[2] - lo[2]); w = (a[:, 1] - lo[1]) / (hi[1] - lo[1])
    i = tuple(src[T.query(np.c_[y1 + (y0 - y1) * u, z0 + (z1 - z0) * w])[1]].T); c = C[i]; near = np.argwhere(jaw); nq = cKDTree(pos[tuple(near.T)]); dd, ii = nq.query(a, k=12); wn = 1 / (dd + 1e-3); foot = (np.maximum(C, 40 * C / np.maximum(C.mean(-1, keepdims=True), 1))[tuple(near[ii].reshape(-1, 2).T)].reshape(len(a), 12, 3) * wn[..., None]).sum(1) / wn.sum(1)[:, None]; grain = c / np.maximum(c.mean(0), 1); g = (1 - ss(.010, .030, dd[:, 0]))[:, None]; md = np.percentile(C[jaw & (nor[..., 0] * k > .3) & (C.mean(-1) > 45)], 55, axis=0)
    col = g * foot * (.75 + .25 * grain) + (1 - g) * (.55 * c + .45 * md * grain); inn = ss(.05, .60, -nor[o][:, 0] * k); up = ss(.55, 1., u); col = col * (1 - SH * inn)[:, None] * (1 - SH * up)[:, None] * (1 - .25 * (1 - ss(0, .22, w)) * (1 - g[:, 0]))[:, None]; out['basecolor'][o, :3] = col; print(s, 'texels', int(o.sum()), 'colour', col.mean(0).round(), 'jaw', md.round())
    K = maps['normal'].shape[0] // H; big = np.kron(o, np.ones((K, K), bool)); out['normal'][big, :3] = [128, 128, 255]; Ko = maps['orm'].shape[0]; oo = o if Ko == H else np.kron(o, np.ones((Ko // H, Ko // H), bool)) if Ko > H else o[::H // Ko, ::H // Ko]; orm = out['orm']; jj = jaw if Ko == H else np.kron(jaw, np.ones((Ko // H, Ko // H), bool)) if Ko > H else jaw[::H // Ko, ::H // Ko]; orm[oo, 1:3] = np.median(orm[jj], 0)[1:3]
    if Ko == H: orm[o, 0] = np.median(orm[jaw][:, 0]) * (1 - .45 * up) * (1 - .35 * inn)
    lab |= o
for k, v in out.items():          # gutter: nearest texel, only where no triangle lies and a branch is the nearest
    Z = v.shape[0]; r = lambda m: m if Z == H else np.kron(m, np.ones((Z // H, Z // H), bool)) if Z > H else m[::H // Z, ::H // Z]; own, l = r(tri >= 0), r(lab); d, i = distance_transform_edt(~own, return_indices=True); g = ~own & (d < 12 * Z / H) & l[tuple(i)]; v[g] = v[tuple(i[:, g])]; x = np.clip(np.round(v), 0, 255).astype(np.uint8); t = OUT / f'm270_head_{k}.new.png'; Image.fromarray(x).save(t); t.replace(OUT / f'm270_head_{k}.png'); print(k, maps[k].shape, 'texels changed', int((x != maps[k]).any(-1).sum()))
