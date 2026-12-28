"""far_bake.py <1|2|3|club>: paint of a far level. Own charts (xatlas); every texel looks along its normal at the near model's same part (with the small things that lie on it) and takes colour, roughness, region and
relief from there -> work/claude/lod/uv_<name>.npy, work/tex/maps/far<i>_*.png (billfar_*.png for the three far clubs together)."""
import sys
WHAT = sys.argv[1]; sys.argv = sys.argv[:1]
from far_mesh import *
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
MP = P / 'work/tex/maps'; RAY = lib('far_ray', '-fopenmp'); RAY.tree.restype = ctypes.c_void_p; CLUB = WHAT == 'club'; N, SS = dict([('1', (1024, 3)), ('2', (512, 4)), ('3', (512, 4)), ('club', (512, 4))])[WHAT]; NAME = 'billfar' if CLUB else f'far{WHAT}'; TOOL = P.parent / 'claude_shared'
if CLUB:
    L = [np.load(LD / f'club{i}.npz') for i in (1, 2, 3)]; o = np.cumsum([0] + [len(l['v']) for l in L]); v = np.vstack([l['v'] for l in L]); f = np.vstack([l['f'] + a for l, a in zip(L, o)]); n = np.concatenate([l['n'] for l in L]); part = np.concatenate([l['part'] for l in L]).astype(str); big = v * np.repeat([1., .72, .5], [len(l['v']) for l in L])[:, None]
else:
    l = np.load(LD / f'lod{WHAT}.npz'); v, f, n, part = l['v'], l['f'], l['n'], l['part'].astype(str); big = v.copy(); face = np.zeros(len(v), bool); face[f[np.isin(part, ['Face', 'Eye'])]] = True; k = np.clip((v[:, 2] - 0) / 70, 0, 1) * face; big += (v - [0, 1620, 40]) * k[:, None] * .7
    hid = np.zeros(len(v), bool); low = np.isin(part, ['Lining', 'Sole.L', 'Sole.R']); hid[f[low]] = True; hid[f[~low]] = False; big[hid] = v[hid].mean(0) + (v[hid] - v[hid].mean(0)) * .8
def unwrap():
    s = str(LD / f'x_{WHAT}'); _, w_ = np.unique(np.round(big, 2), axis=0, return_inverse=True); np.savez(s + '_in.npz', positions=big * .001, triangles=f); py = str(TOOL / 'xatlas_venv/bin/python')
    for a in (['charts', s + '_in.npz', s + '_c.npz', '--max-cost', '3'], ['pack', s + '_p.npz', s + '_o.npz', '--size', str(N), '--padding', '4' if WHAT == '1' else '3']):
        if a[0] == 'pack': np.savez(s + '_p.npz', uv=np.load(s + '_c.npz')['uv'], vert=f)
        r = subprocess.run([py, str(TOOL / 'xatlas_charts.py'), *a], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    u = np.load(s + '_o.npz')['uv'].astype(float); u[..., 1] = 1 - u[..., 1]; return u
uv = unwrap(); np.save(LD / f'uv_{WHAT}.npy', uv.astype('f4')); TP, TU, TN, TS, TK = [], [], [], [], []
for i, s in enumerate(['Bill'] if CLUB else ['Body', 'Head']): g = np.load(P / f'work/tex/frozen/geo_{s}.npz'); TP.append(g['v'][g['f']] @ (np.eye(3) if CLUB else C).T * 1000); TU.append(g['uv'] * [1, -1] + [0, 1]); TN.append(g['n'] @ (np.eye(3) if CLUB else C).T); TS.append(np.full(len(g['f']), i)); TK.append(g['tag'].astype(str) if CLUB else PART[g['fid']])
TP, TU, TN, TS, TK = map(np.concatenate, (TP, TU, TN, TS, TK)); KEY = ['basecolor', 'orm', 'normal'] + ([] if CLUB else ['region_mask']); PIC = {(i, k): np.asarray(Image.open(MP / f'{s}_{k}.png').convert('RGBA' if k == 'region_mask' else 'RGB'), 'f4') / 255 for i, s in enumerate(['bill'] if CLUB else ['body', 'head']) for k in KEY}
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
R = N * SS; ys, xs, fc, bc = [], [], [], []
for i, t in enumerate(uv * R):
    lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), R); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
    if (hi <= lo).any() or abs(d) < 1e-9: continue
    y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; a = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; b = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (a >= -1e-4) & (b >= -1e-4) & (a + b <= 1.0001); r, c = np.nonzero(m); ys.append(r + lo[1]); xs.append(c + lo[0]); fc.append(np.full(len(r), i)); bc.append(np.c_[1 - a[m] - b[m], a[m], b[m]])
ys, xs, fc, bc = map(np.concatenate, (ys, xs, fc, bc)); X = np.einsum('ij,ijk->ik', bc, v[f[fc]]); PN = np.einsum('ij,ijk->ik', bc, n[fc]); PN /= np.linalg.norm(PN, axis=1)[:, None] + 1e-9; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9; D = PN * .5 + fn[fc] * .5; D /= np.linalg.norm(D, axis=1)[:, None]
have = set(part.tolist()); own = {p: [p] + [o for o, t in ({} if CLUB else OVER).items() if p in t and (o not in have)] + (['Skin', 'Face', 'Hand.L', 'Hand.R'] if p in ('Skin', 'Face', 'Hand.L', 'Hand.R') else []) for p in have}; HGT = {'Face': 14, 'Skin': 16, 'Hand.L': 6, 'Hand.R': 6, 'Belt': 22, 'Haft': 12, 'Blade': 8, 'Iron': 8, 'Cuff.L': 22, 'Cuff.R': 22}; hit = np.full(len(X), -1); bar = np.zeros((len(X), 2)); miss = {}
for p in sorted(have):
    ix = np.flatnonzero(np.isin(TK, own[p])); t = np.ascontiguousarray(TP[ix].reshape(-1, 9), 'f4'); tree = ctypes.c_void_p(RAY.tree(len(ix), ptr(t))); s = np.flatnonzero(part[fc] == p); h = float(HGT.get(p, 16)); o = np.ascontiguousarray(X[s] + D[s] * h, 'f4'); d = np.ascontiguousarray(-D[s], 'f4'); tm = np.full(len(s), h * 2 + 12, 'f4'); hh = np.empty(len(s), 'i4'); z = np.zeros((len(s), 3), 'f4'); RAY.cast(tree, len(s), ptr(o), ptr(d), ptr(tm), 1, ptr(hh), ptr(z)); RAY.drop(tree); ok = hh >= 0; hit[s[ok]] = ix[hh[ok]]; bar[s[ok]] = z[ok, :2]; bad = s[~ok]; miss[p] = round(100 * len(bad) / max(1, len(s)), 1)
    if len(bad): rng = np.random.default_rng(2); tv = TP[ix]; nn = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]); ar = np.linalg.norm(nn, axis=1); pk = rng.choice(len(ix), 120000, p=ar / ar.sum()); b = rng.dirichlet((1, 1, 1), len(pk)); q = np.einsum('ij,ijk->ik', b, tv[pk]); j = cKDTree(np.c_[q, nn[pk] / ar[pk][:, None] * 12]).query(np.c_[X[bad], D[bad] * 12])[1]; hit[bad] = ix[pk[j]]; bar[bad] = b[j, 1:]
B3 = np.c_[1 - bar.sum(1), bar]; suv = np.einsum('ij,ijk->ik', B3, TU[hit]); src = TS[hit]
def take(im, u): H_ = im.shape[0]; x = np.clip(u * H_ - .5, 0, H_ - 1.001); i0 = x.astype(int); a = x - i0; g = lambda dx, dy: im[np.minimum(i0[:, 1] + dy, H_ - 1), np.minimum(i0[:, 0] + dx, H_ - 1)]; return g(0, 0) * ((1 - a[:, 0]) * (1 - a[:, 1]))[:, None] + g(1, 0) * (a[:, 0] * (1 - a[:, 1]))[:, None] + g(0, 1) * ((1 - a[:, 0]) * a[:, 1])[:, None] + g(1, 1) * (a[:, 0] * a[:, 1])[:, None]
val = {}
for k in KEY:
    val[k] = np.zeros((len(X), 4 if k == 'region_mask' else 3))
    for i in np.unique(src): m = src == i; val[k][m] = take(PIC[i, k], suv[m])
def frame(tv, tu, nn): e1, e2 = tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]; d1, d2 = tu[:, 1] - tu[:, 0], tu[:, 2] - tu[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(abs(det) < 1e-12, 1e-12, det)[:, None]; t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det; b = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det; t -= nn * (t * nn).sum(1)[:, None]; b -= nn * (b * nn).sum(1)[:, None]; return t / (np.linalg.norm(t, axis=1)[:, None] + 1e-9), -b / (np.linalg.norm(b, axis=1)[:, None] + 1e-9)
sn = np.einsum('ij,ijk->ik', B3, TN[hit]); sn /= np.linalg.norm(sn, axis=1)[:, None] + 1e-9; st, sb = frame(TP[hit], TU[hit], sn); m = val['normal'] * 2 - 1; w = st * m[:, :1] + sb * m[:, 1:2] + sn * m[:, 2:]; w /= np.linalg.norm(w, axis=1)[:, None] + 1e-9; ft, fb = frame(v[f[fc]], uv[fc], PN); q = np.c_[(w * ft).sum(1), (w * fb).sum(1), (w * PN).sum(1)]; q[:, 2] = np.maximum(q[:, 2], .25); q[:, :2] *= np.minimum(1, .8 / np.maximum(np.linalg.norm(q[:, :2], axis=1), 1e-6))[:, None]; val['normal'] = q / np.linalg.norm(q, axis=1)[:, None]
for k, x in val.items():
    ch = x.shape[1]; x = lin(x) if k == 'basecolor' else x; im = np.zeros((R, R, ch)); c = np.zeros((R, R)); im[ys, xs] = x; c[ys, xs] = 1; im = im.reshape(N, SS, N, SS, ch).sum((1, 3)); c = c.reshape(N, SS, N, SS).sum((1, 3)); im = im / np.maximum(c, 1)[..., None]; im = srgb(im) if k == 'basecolor' else im
    if k == 'normal': im = im / (np.linalg.norm(im, axis=2)[..., None] + 1e-9) * .5 + .5
    ii = distance_transform_edt(c == 0, return_distances=False, return_indices=True); Image.fromarray((np.clip(im[ii[0], ii[1]], 0, 1) * 255 + .5).astype('u1'), 'RGBA' if k == 'region_mask' else 'RGB').save(MP / f'{NAME}_{k}.png')
print('BAKE', NAME, N, 'filled %.1f %%' % ((c > 0).mean() * 100), 'no ray %', {k: x for k, x in miss.items() if x > .5}, flush=True)
