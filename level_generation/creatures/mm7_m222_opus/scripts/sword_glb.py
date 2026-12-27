"""The scimitar as its own model: sword_glb.py -> work/sword/ (maps) and export/mm7_m222_sword_opus.glb, node `Sword` with LOD0 to LOD3, the attachment frame of `Sword` in the rig (origin in the grip, blade up, edge ahead). Run with
lod_repair_claude/venv/bin/python (xatlas). Every level has its own small unwrap; the detailed mesh (sword.sword(True)) is baked by rays; steel blade with a dark hollow, brass hilt, steel guard with a brass edge, dark leather grip with wire."""
import json, os, sys
import xatlas
import bvh, raster, sword, low
from glbw import *
from shapes import *
from PIL import Image
from scipy import ndimage
O = P / os.environ.get('SWORDW', 'work/sword'); O.mkdir(parents=True, exist_ok=True); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20); KN = ('blade', 'shell', 'hilt', 'grip')
def noise3(p, mm, seed, sc=(1, 1, 1)): r = ndimage.gaussian_filter(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p * np.array(sc) / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.3, 1.3)
def weld(v, f): u, i = np.unique(np.round(v, 6), axis=0, return_inverse=True); f = i.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; return u, f
def corner_normals(v, f, deg):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fu = nrm(fn); o = np.empty((len(f), 3, 3)); at = {}; [at.setdefault(int(x), []).append((i, j)) for i, t in enumerate(f) for j, x in enumerate(t)]
    for q in at.values():
        for i, j in q: o[i, j] = nrm(sum(fn[k] for k, _ in q if fu[k] @ fu[i] > np.cos(np.radians(deg)) or k == i))
    return o
# what has no number is built with few faces (sword.blade_far, shell_far, hilt_far, grip_far)
LV = [None, dict(blade=54, shell=30), {}, {}]; SIZE = [(1024, 512), (512, 256), (256, 128), (128, 64)]; DEG = dict(blade=40, shell=50, hilt=70, grip=80)
def level(l):
    V, F, Nn, K, m = [], [], [], [], 0; lo = sword.sword(False)
    for i, k in enumerate(KN):
        v, f = weld(*lo[k])
        if l and k not in LV[l]: v, f = weld(*dict(blade=sword.blade_far, shell=sword.shell_far, hilt=sword.hilt_far, grip=sword.grip_far)[k](l))
        elif l:
            wt = np.ones(len(v)); wt += 6 * (np.abs(v[:, 2]) > .45) if k == 'blade' else 0; lock = {int(np.linalg.norm(v - sword.tip(), axis=1).argmin())} if k == 'blade' else set(); lock |= set(np.flatnonzero(v[:, 2] < sword.S0 + .004).tolist()) if k == 'blade' and l == 3 else set(); f = np.array(low.thin(v, f.tolist(), lock, wt, LV[l][k], set())); u, j = np.unique(f, return_inverse=True); v, f = v[u], j.reshape(-1, 3)
        a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f = f[a > 1e-10]; V.append(v); F.append(f + m); Nn.append(corner_normals(v, f, DEG[k])); K.append(np.full(len(f), i)); m += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(Nn), np.concatenate(K)
def unwrap(v, f, W, H, k):
    """the blade's two sides are laid flat, everything else by xatlas, one scale; the largest scale that fits W x H -> uv (F,3,2) in 0..1, v down"""
    u, i = np.unique(np.round(v, 6), axis=0, return_inverse=True); f = i.reshape(-1)[f]; co = xatlas.ChartOptions(); co.max_cost = 8.; co.normal_deviation_weight = 1.; co.max_iterations = 4; po = xatlas.PackOptions(); po.padding = 3 if W > 300 else 1; po.bruteForce = True; po.create_image = False; po.rotate_charts = True; lo, hi = 50., 6000.; best = None; po.resolution = 0
    for _ in range(14):
        po.texels_per_unit = (lo * hi) ** .5; A = xatlas.Atlas(); A.add_mesh(u.astype('f4'), f.astype('u4')); A.generate(chart_options=co, pack_options=po); tall = A.height > A.width; ok = A.atlas_count == 1 and max(A.width, A.height) <= W and min(A.width, A.height) <= H
        if ok: lo = po.texels_per_unit; best = (A[0], A.width, A.height, A.chart_count, tall)
        else: hi = po.texels_per_unit
    (vm, ix, uv), w, h, n, tall = best; uv = uv * [w, h]; uv = np.c_[uv[:, 1], w - uv[:, 0]] if tall else uv; assert (vm[ix] == f).all(); print('charts', n, 'texels per m', round(lo), 'used', w, h); return uv[ix] / [W, H]
def paint(X, k, h):
    """colour and ORM of points X of the detailed parts k (h: open share 0..1)"""
    c = np.zeros((len(X), 3)); o = np.zeros((len(X), 3)); g = noise3(X, 2.2, 3); g2 = noise3(X, 9, 4); m = k == 0
    if m.any():
        q = np.linspace(0, 1, 500); C, d = sword.middle(q); n = np.c_[d[:, 2], 0 * q, -d[:, 0]]; from scipy.spatial import cKDTree; j = cKDTree(C).query(X[m] * [1, 0, 1])[1]; e = ((X[m] - C[j]) * n[j]).sum(1); E = np.interp(q[j], [0, .10, .35, .62, .76, .88, .95, 1], [.0155, .0165, .0195, .0245, .0265, .0225, .0150, .0010]); edge = ss(.45, .85, e / E); along = noise3(np.c_[e, 0 * e, q[j] * .625], 1.1, 7, (1, 1, .06)); s = np.array([124, 129, 140]) / 255 * (1 + .16 * along + .10 * g2[m])[:, None]; s = s * (1 - .30 * np.exp(-((e / E + .10) / .12) ** 2))[:, None]; s = s * (1 - edge)[:, None] + np.array([196, 202, 212]) / 255 * (1 + .08 * along)[:, None] * edge[:, None]; s = s * (1 - .30 * ss(.06, .0, q[j]))[:, None]; c[m] = s; o[m] = np.c_[np.full(m.sum(), .95), .30 + .06 * g[m], 0 * e]
    m = k == 1
    if m.any(): a = np.abs(X[m][:, 1]); w = np.interp(X[m][:, 2], sword.SH[::-1, 1], sword.SH[::-1, 2]); r = ss(.80, .88, a / w)[:, None]; c[m] = (np.array([112, 116, 126]) / 255 * (1 - r) + np.array([170, 130, 58]) / 255 * r) * (1 + .18 * g2[m] + .08 * g[m])[:, None]; o[m] = [.95, .34, 0]
    m = k == 2; c[m] = np.array([168, 128, 56]) / 255 * (1 + .16 * g2[m] + .10 * g[m])[:, None]; o[m] = [.95, .34, 0]
    m = k == 3; wire = np.exp(-((np.abs(np.sin(X[m][:, 2] * np.pi / .0085)) - 0.) / .22) ** 2)[:, None]; c[m] = np.array([58, 38, 28]) / 255 * (1 + .25 * g[m])[:, None] * (1 - wire) + np.array([146, 116, 60]) / 255 * wire; o[m] = np.where(wire > .5, [.8, .4, 0], [.25, .6, 0]); return c * (1 - .65 * (1 - h))[:, None], o
def main():
    hi = {k: weld(*sword.sword(True)[k]) for k in KN}; HN = [corner_normals(*hi[k], 45) for k in KN]; allv, allf, m = [], [], 0
    for k in KN: allv.append(hi[k][0]); allf.append(hi[k][1] + m); m += len(hi[k][0])
    G = Glb(); lods = []
    for l in range(4):
        W, H = SIZE[l]; v, f, n, k = level(l); uv = unwrap(v, f, W, H, k); s = 2 if l == 0 else 4; w, h = W * s, H * s; col, orm, nz = np.zeros((h, w, 3)), np.zeros((h, w, 3)), np.zeros((h, w, 3)); nz[..., 2] = 1; own = np.zeros((h, w), bool); met = []
        R_, C_, X, N, K_, TU, TV = [], [], [], [], [], [], []
        for i, r, c, b in raster.tris2d(uv * [w, h], h, w, .04): b = np.clip(b, 0, 1); b /= b.sum(1)[:, None]; q = nrm(b @ n[i]); R_.append(r); C_.append(c); N.append(q); X.append(b @ v[f[i]]); K_.append(np.full(len(r), k[i])); tu, tv = raster.frame(v[f[i]], uv[i], q); TU.append(tu); TV.append(tv)
        r, c, X, N, K_, TU, TV = map(np.concatenate, (R_, C_, X, N, K_, TU, TV)); Y, D = X.copy(), N.copy(); e = .006 if l < 2 else .012
        for j, x in enumerate(KN):      # one search tree at a time
            m = np.flatnonzero(K_ == j)
            if not len(m): continue
            T = bvh.Tree(*hi[x]); _, q, a = T.trace(X[m] + e * N[m], -N[m], 2.6 * e, 1); g = q >= 0; met.append(round(float(g.mean()), 2)); m, q, a = m[g], q[g], a[g][..., None]; Y[m] = (hi[x][0][hi[x][1][q]] * a).sum(1); D[m] = nrm((HN[j][q] * a).sum(1))
        bad = (D * N).sum(1) < .25; D[bad] = N[bad]; op = bvh.Tree(np.vstack(allv), np.vstack(allf)).open(Y + 3e-4 * D, D, .010, 48); col[r, c], orm[r, c] = paint(Y, K_, op); own[r, c] = 1; A = np.stack([TU, -TV, N], -1).astype(float); z = np.abs(np.linalg.det(A)) < 1e-6; A[z] = np.eye(3); q = np.linalg.solve(A, D[..., None])[..., 0]; q[z] = [0, 0, 1]; q[:, 2] = np.maximum(q[:, 2], .1); nz[r, c] = nrm(q)
        near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); box = lambda a: a[near].reshape(H, s, W, s, 3).mean((1, 3)); st = 'm222_sword' + (f'_far{l}' if l else ''); [Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(O / f'{st}_{x}.png') for a, x in ((box(col), 'basecolor'), (box(orm), 'orm'), (nrm(box(nz)) * .5 + .5, 'normal'))]; mt = G.mat('SwordOpus' + (f'Far{l}' if l else ''), O, st); lods.append(len(G.d['meshes'])); G.d['meshes'].append(dict(name='Sword' + (f'_LOD{l}' if l else ''), primitives=[G.prim(v, f, n, uv, mt)])); print('level', l, len(f), 'triangles, rays met', met, 'volume cm3', round(float(np.einsum('ij,ij->i', v[f][:, 0], np.cross(v[f][:, 1], v[f][:, 2])).sum() / 6e-6), 1))
    G.d['meshes'][0]['extras'] = dict(openyamm_lods=lods[1:]); G.d['nodes'].append(dict(name='Sword', mesh=0)); G.d['scenes'].append(dict(name='Scene', nodes=[0])); (P / 'export').mkdir(exist_ok=True); G.write(Path(os.environ.get('SWORDOUT', P / 'export/mm7_m222_sword_opus.glb')))
if __name__ == '__main__': main()
