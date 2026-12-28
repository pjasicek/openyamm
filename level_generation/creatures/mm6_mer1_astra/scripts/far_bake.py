"""Paint of a far level: own chart (xatlas), every texel looks along its normal at the near model and takes colour, roughness, region and relief from there.
far_bake.py <lod1|lod2|lod3|club1..3> -> work/lod/uv_<level>.npy, work/lod/maps/<level>_{basecolor,orm,normal,mask}.png"""
import sys, ctypes, subprocess, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; S_ = Path(__file__).parent; LV = sys.argv[1]; I = int(LV[-1]); CLUB = LV[0] == 'c'; RD = P / 'work/reduce'; LD = P / 'work/lod'; MP = LD / 'maps'; MP.mkdir(exist_ok=True); SH = P.parents[0] / 'claude_shared'; SO = RD / 'far_ray.so'
if not SO.exists() or SO.stat().st_mtime < (S_ / 'far_ray.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', '-o', str(SO), str(S_ / 'far_ray.c'), '-lm'], check=True)
RAY = ctypes.CDLL(str(SO)); RAY.tree.restype = ctypes.c_void_p; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); unit = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
N = {1: 256, 2: 128, 3: 64}[I] if CLUB else {1: 1024, 2: 512, 3: 256}[I]; SS = 4 if N <= 512 else 3; z = np.load(LD / f'{LV}.npz'); v, f, n, kind = z['v'] * 1000, z['f'], z['n'], z['ids']
def unwrap():                                              # the head gets more room
    big = v.copy()
    if not CLUB: k = ss(1440, 1500, v[:, 2]); big += (v - [0, -40, 1500]) * k[:, None] * {1: .9, 2: 1.2, 3: 1.4}[I]
    w = RD / f'uv_{LV}'; np.savez(f'{w}_in.npz', positions=big * .001, triangles=f); py, tool = str(SH / 'xatlas_venv/bin/python'), str(SH / 'xatlas_charts.py')
    for a in (['charts', f'{w}_in.npz', f'{w}_c.npz', '--max-cost', '3'], ['pack', f'{w}_p.npz', f'{w}_o.npz', '--size', str(N), '--padding', '4' if I == 1 else '3']):
        if a[0] == 'pack': np.savez(f'{w}_p.npz', uv=np.load(f'{w}_c.npz')['uv'], vert=f)
        r = subprocess.run([py, tool] + a, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    u = np.load(f'{w}_o.npz')['uv'].astype(float); u[..., 1] = 1 - u[..., 1]; return u
uv = unwrap(); np.save(LD / f'uv_{LV}.npy', uv.astype('f4'))
near = {}
if not CLUB:                                               # both surfaces in the pose of the stand: at rest the thumb lies inside the palm
    av = sys.argv; sys.argv = av[:1]; import motion as mo; sys.argv = av; m = np.load(P / 'work/tmp/new_M.npz')['Standing'][0].copy(); BP = np.array(list(mo.pos.values())); v = np.einsum('vj,jab,vjb->va', z['w'], m[:, :3, :3], v[:, None] - BP[None]) + z['w'] @ m[:, :3, 3]; n = unit(np.einsum('vj,jab,vb->va', z['w'], m[:, :3, :3], n)); m[:, :3, 3] -= np.einsum('iab,ib->ia', m[:, :3, :3], BP); Vp = mo.skin(m); HEAD = ['Face', 'Crop', 'Cap', 'LEye', 'REye']; at = 0
    for k, vv, *_ in mo.parts[:-1] if hasattr(mo, 'parts') else json.loads((P / 'work/mesh.json').read_text())[1][:-1]: near.setdefault('Head' if k in HEAD else 'Body', []).append(Vp[at:at + len(vv)]); at += len(vv)
import rast
TV, TN, TU, TL, TS = [], [], [], [], []; stems = ['Club'] if CLUB else ['Body', 'Head']
for s, k in enumerate(stems): q = dict(np.load(P / f'work/uv2/{k}.npz')); q['v'] = np.vstack(near[k]) * .001 if k in near else q['v']; nn = rast.vnorm(q['v'], q['f']); TV.append(q['v'][q['f']] * 1000); TN.append(nn[q['f']]); TU.append(q['uv']); TL.append(q['lab']); TS.append(np.full(len(q['f']), s))
TV, TN, TU, TL, TS = map(np.concatenate, (TV, TN, TU, TL, TS)); TN = unit(TN); have = set(kind.tolist())
extra = {'Purse': ['Purse', 'Flap', 'Latch', 'Stud'], 'Flap': ['Flap', 'Latch', 'Stud'], 'Belt': ['Belt', 'Loop'], 'Tail': ['Tail', 'Buckle'], 'Doublet': ['Doublet', 'Binding'], 'Face': ['Face', 'LEye', 'REye']}
R = N * SS; ys, xs, fc, bc = [], [], [], []
for i, t in enumerate(uv * R):
    lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), R); d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
    if (hi <= lo).any() or abs(d) < 1e-9: continue
    y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; a = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; b = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (a >= -1e-4) & (b >= -1e-4) & (a + b <= 1.0001); r, c = np.nonzero(m); ys.append(r + lo[1]); xs.append(c + lo[0]); fc.append(np.full(len(r), i)); bc.append(np.c_[1 - a[m] - b[m], a[m], b[m]])
ys, xs, fc, bc = map(np.concatenate, (ys, xs, fc, bc)); X = np.einsum('ij,ijk->ik', bc, v[f[fc]]); XN = unit(np.einsum('ij,ijk->ik', bc, n[f[fc]])); fn = unit(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); D = unit(XN * .5 + fn[fc] * .5)
v_ = v; H_ = dict(Face=14, Doublet=16, Robe=16, Collar=8, Binding=9, Belt=9, Purse=22, Flap=12, Tail=12, Crop=16, Cap=9); h = np.array([H_.get(k, 6.) for k in kind.tolist()], float) * (1 if I == 1 else 1.4)
if not CLUB: fing = np.char.find(np.array(json.loads(json.dumps([str(x) for x in kind]))), 'Palm') >= 0; h[fing & (v[f][:, :, 2].mean(1) < 830)] = 5.
h = h[fc]; hit = np.full(len(X), -1); bar = np.zeros((len(X), 2)); miss = {}
for k in np.unique(kind):
    ix = np.flatnonzero(np.isin(TL, [x for x in extra.get(str(k), [str(k)]) if x == k or x not in have])); t = np.ascontiguousarray(TV[ix].reshape(-1, 9), 'f4'); tree = ctypes.c_void_p(RAY.tree(len(ix), ptr(t))); s = np.flatnonzero(kind[fc] == k); o = np.ascontiguousarray(X[s] + D[s] * h[s, None], 'f4'); d = np.ascontiguousarray(-D[s], 'f4'); tm = np.ascontiguousarray(h[s] * 2 + 10, 'f4'); hh = np.empty(len(s), 'i4'); u3 = np.zeros((len(s), 3), 'f4'); RAY.cast(tree, len(s), ptr(o), ptr(d), ptr(tm), 1, ptr(hh), ptr(u3)); RAY.drop(tree)
    ok = hh >= 0; hit[s[ok]] = ix[hh[ok]]; bar[s[ok]] = u3[ok, :2]; bad = s[~ok]; miss[str(k)] = round(100 * len(bad) / len(s), 1)
    if len(bad): rng = np.random.default_rng(2); tv = TV[ix]; a = np.cross(tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]); ar = np.linalg.norm(a, axis=1); pk = rng.choice(len(ix), 60000, p=ar / ar.sum()); b = rng.dirichlet((1, 1, 1), 60000); j = cKDTree(np.c_[np.einsum('ij,ijk->ik', b, tv[pk]), a[pk] / ar[pk, None] * 12]).query(np.c_[X[bad], D[bad] * 12])[1]; hit[bad] = ix[pk[j]]; bar[bad] = b[j, 1:]
B3 = np.c_[1 - bar.sum(1), bar]; suv = np.einsum('ij,ijk->ik', B3, TU[hit]); st = TS[hit]
def take(im, u):
    q = im.shape[0]; x = np.clip(u * q - .5, 0, q - 1.001); i0 = x.astype(int); a = x - i0; g = lambda dx, dy: im[np.minimum(i0[:, 1] + dy, q - 1), np.minimum(i0[:, 0] + dx, q - 1)]; return g(0, 0) * ((1 - a[:, 0]) * (1 - a[:, 1]))[:, None] + g(1, 0) * (a[:, 0] * (1 - a[:, 1]))[:, None] + g(0, 1) * ((1 - a[:, 0]) * a[:, 1])[:, None] + g(1, 1) * (a[:, 0] * a[:, 1])[:, None]
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); val = {k: np.zeros((len(X), 3)) for k in ('basecolor', 'orm', 'normal') + (() if CLUB else ('mask',))}
for i, s in enumerate(stems):
    for k in val:
        p = P / f'work/maps2/{s}_{k}.png'
        if p.exists(): val[k][st == i] = take(np.asarray(Image.open(p).convert('RGB'), 'f4') / 255, suv[st == i])
def frame(tv, tu, nn):                                     # tangent and bitangent as the game takes them: along u and along -v
    e1, e2, d1, d2 = tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0], tu[:, 1] - tu[:, 0], tu[:, 2] - tu[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(abs(det) < 1e-12, 1e-12, det)[:, None]; t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det; b = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det; return unit(t - nn * (t * nn).sum(1)[:, None]), -unit(b - nn * (b * nn).sum(1)[:, None])
sn = unit(np.einsum('ij,ijk->ik', B3, TN[hit])); a, b = frame(TV[hit], TU[hit], sn); m = val['normal'] * 2 - 1; world = unit(a * m[:, :1] + b * m[:, 1:2] + sn * m[:, 2:]); a, b = frame(v[f[fc]], uv[fc], XN); l = np.c_[(world * a).sum(1), (world * b).sum(1), np.maximum((world * XN).sum(1), .25)]; s = np.linalg.norm(l[:, :2], axis=1); l[:, :2] *= np.minimum(1, .8 / np.maximum(s, 1e-6))[:, None]; val['normal'] = unit(l)
for k, x in val.items():
    im = np.zeros((R, R, 3)); c = np.zeros((R, R)); im[ys, xs] = lin(x) if k == 'basecolor' else x; c[ys, xs] = 1; im = im.reshape(N, SS, N, SS, 3).sum((1, 3)); c = c.reshape(N, SS, N, SS).sum((1, 3)); own = c > 0; im /= np.maximum(c, 1)[..., None]; im = srgb(im) if k == 'basecolor' else unit(im) * .5 + .5 if k == 'normal' else im; ii = distance_transform_edt(~own, return_distances=False, return_indices=True); Image.fromarray((np.clip(im[ii[0], ii[1]], 0, 1) * 255 + .5).astype('u1')).save(MP / f'{LV}_{k}.png')
print('BAKE', LV, N, 'fill %.1f %%' % (own.mean() * 100), 'no ray %', miss)
