"""The spear as its own model: spear_glb.py -> work/spear/ (maps 1024 x 512) and export/mm7_m218_spear_opus.glb with LOD0 to LOD3. Shaft in two halves along the picture, lashing with rings, blade; the detailed mesh (gear.spear) is baked by rays; olive-brown branch, pale cord, steel."""
import bvh, gear, raster
from glbw import *
from shapes import *
from compose import noise3
from PIL import Image
from film import HOLD
import json, os; O = P / os.environ.get('SPEARW', 'work/spear'); O.mkdir(parents=True, exist_ok=True); W, H = 1024, 512; nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
def clean(v, f): f = tri(f); a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); return v, f[a > 1e-9]
def corner_normals(v, f, deg):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fu = nrm(fn); o = np.empty((len(f), 3, 3)); at = {}; [at.setdefault(tuple(np.round(v[x], 6)), []).append((i, j)) for i, t in enumerate(f) for j, x in enumerate(t)]
    for q in at.values():
        for i, j in q: o[i, j] = nrm(sum(fn[k] for k, _ in q if fu[k] @ fu[i] > np.cos(np.radians(deg))))
    return o
def unwrap(v, f, k):
    """k 0 shaft, 1 lashing, 2 blade -> uv in pixels (F,3,2)"""
    p = v[f]; z = p[..., 2]; c = z.mean(1); n = nrm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]))
    if k == 2: s = n[:, 1] > 0; return np.stack([600 + (z - .655) / .25 * 400, np.where(s[:, None], 392, 452) + (p[..., 0] + .015) / .044 * 50], -1)
    ctr = np.array([[np.interp(q, A[:, 2], A[:, 0]), np.interp(q, A[:, 2], A[:, 1])] for q in z.ravel()]).reshape(-1, 3, 2) if (A := CEN) is not None and k == 0 else np.zeros((*z.shape, 2)); a = np.arctan2(p[..., 1] - ctr[..., 1], p[..., 0] - ctr[..., 0]) / (2 * np.pi); am = a[:, :1]; a = a - np.round(a - am); a = a - np.floor(a.mean(1))[:, None]; cap = np.abs(n[:, 2]) > .8
    if k == 0: lo = c < -.05; x = np.where(lo[:, None], (z + .73) / .68, (z + .05) / .69) * 1000 + 12; y = np.where(lo[:, None], 20, 190) + a * 120
    else: x = 12 + (z - .55) / .125 * 500; y = 372 + a * 100
    q = np.stack([x, y], -1); q[cap] = (np.stack([p[..., 0], p[..., 1]], -1)[cap] / .05 + .5) * 24 + [990 if k == 0 else 540, 340 if k == 0 else 480]; return q
def main():
    global CEN; z = np.array([-.72, -.55, -.36, -.18, 0, .18, .36, .52, .63]); x = np.array([.014, -.007, .010, -.004, 0, .003, -.007, .003, 0]); y = np.array([-.004, .007, -.003, .005, 0, -.002, .006, -.002, 0]); from scipy.interpolate import CubicSpline; CEN = curve(np.c_[x, y, z], 160); lo = [clean(*q) for q in gear.spear(False)]; hi = [clean(*q) for q in gear.spear(True)]
    V, F, U, Nn, K = [], [], [], [], []; m = 0
    for k, (v, f) in enumerate(lo): V.append(v); F.append(f + m); U.append(unwrap(v, f, k)); Nn.append(corner_normals(v, f, (75, 50, 40)[k])); K.append(np.full(len(f), k)); m += len(v)
    V, F, U, Nn, K = np.vstack(V), np.vstack(F), np.vstack(U), np.vstack(Nn), np.concatenate(K); nor = np.zeros((H, W, 3)); pos = np.zeros((H, W, 3)); kk = np.full((H, W), -1); fr = np.zeros((H, W, 2, 3)); uv = U / [W, H]
    for i, r, c, b in raster.tris2d(U, H, W, .06): b = np.clip(b, 0, 1); b /= b.sum(1)[:, None]; n = nrm(b @ Nn[i]); nor[r, c] = n; pos[r, c] = b @ V[F[i]]; kk[r, c] = K[i]; tu, tv = raster.frame(V[F[i]], uv[i], n); fr[r, c, 0], fr[r, c, 1] = tu, tv
    own = kk >= 0; dn = nor.copy(); hp = pos.copy(); ao = np.ones((H, W))
    for k, (v, f) in enumerate(hi): t = kk == k; N = normals(v, f) if k < 2 else None; T = bvh.Tree(v, f); d, h, b = T.trace(pos[t] + .004 * nor[t], -nor[t], .012, 1); g = h >= 0; fn = corner_normals(v, f, 45 if k == 2 else 80); q = nor[t].copy(); q[g] = nrm((fn[h[g]] * b[g][..., None]).sum(1)); q[(q * nor[t]).sum(1) < .2] = nor[t][(q * nor[t]).sum(1) < .2]; dn[t] = q; ao[t] = T.open(np.where(g[:, None], pos[t] + (.004 - d)[:, None] * nor[t], pos[t] + .002 * nor[t]) + .0002 * q, q, .008, 64); print('spear part', k, 'met', round(float(g.mean()), 3), int(t.sum()), 'texels')
    X = pos[own]; k = kk[own]; g = noise3(X, 2.4, 7, (1, 1, .07)); g2 = noise3(X, 1.0, 8, (1, 1, .10)); sp = noise3(X, 14, 9, (1, 1, .5)); t = ss(-.8, 1.0, g * .65 + g2 * .35)[:, None]; wood = np.array([62, 50, 24]) / 255 * (1 - t) + np.array([138, 118, 62]) / 255 * t; wood = wood * (1 + .16 * sp)[:, None]; worn = (np.exp(-((X[:, 2] + .02) / .11) ** 2) * .35)[:, None]; wood = wood * (1 - worn) + np.array([112, 86, 54]) / 255 * (1 + .2 * g)[:, None] * worn
    cord = np.array([150, 138, 108]) / 255 * (1 + .22 * noise3(X, 1.2, 10))[:, None]; ring = (np.abs(X[:, 2, None] - [.560, .612, .664]).min(1) < .0062)[:, None]; pale = np.array([188, 180, 160]) / 255 * (1 + .12 * noise3(X, 3, 11))[:, None]; steel = np.array([132, 137, 144]) / 255 * (1 + .14 * noise3(X, 2, 12, (1, 1, .15)) + .07 * noise3(X, 18, 13))[:, None]; edge = ss(.35, .9, (X[:, 0] - np.interp(X[:, 2], [.655, .74, .80, .85, .905], [-.011, -.015, -.013, -.006, .012])) / np.interp(X[:, 2], [.655, .74, .80, .85, .905], [.021, .042, .042, .03, .004]))[:, None]; steel = steel * (1 + .40 * edge)
    col = np.where((k == 0)[:, None], wood, np.where((k == 1)[:, None], np.where(ring, pale, cord), steel)) * (1 - .55 * (1 - ao[own]))[:, None]; orm = np.where((k == 0)[:, None], [.20, .62, 0], np.where((k == 1)[:, None], np.where(ring, [.7, .34, 0], [.08, .85, 0]), [.85, .28, 0])); C_ = np.zeros((H, W, 3)); R_ = np.zeros((H, W, 3)); Z = np.zeros((H, W, 3)); Z[..., 2] = 1; C_[own] = col; R_[own] = orm; A = np.stack([fr[own][:, 0], -fr[own][:, 1], nor[own]], -1); bad = np.abs(np.linalg.det(A)) < 1e-6; A[bad] = np.eye(3); q = np.linalg.solve(A, dn[own][..., None])[..., 0]; q[bad] = [0, 0, 1]; q[:, 2] = np.maximum(q[:, 2], .05); Z[own] = nrm(q)
    from scipy import ndimage; i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); [Image.fromarray((np.clip(a[i], 0, 1) * 255 + .5).astype('u1')).save(O / f'm218_spear_{n}.png') for a, n in ((C_, 'basecolor'), (Z * .5 + .5, 'normal'), (R_, 'orm'))]
    G = Glb(); mt = G.mat('SpearOpus', O, 'm218_spear', 1.); V = V - [0, 0, HOLD]; G.d['meshes'].append(dict(name='Spear', primitives=[G.prim(V, F, Nn, uv, mt)], extras=dict(openyamm_lods=[1, 2, 3]))); print('Spear', len(F), 'triangles')
    for l, (nz, k_, nb) in enumerate(json.loads(os.environ.get('SPEARSET', '[[7, 5, 4], [4, 4, 3], [3, 3, 2]]')), 1):      # far levels: the same picture on coarser tubes and a flat blade
        zs = np.interp(np.linspace(0, 1, nz), [0, 1], [-.72, .63 if l < 3 else .665]); zs = np.sort(np.r_[zs, [-.05]] if l < 3 else zs); cen = np.stack([np.interp(zs, CEN[:, 2], CEN[:, 0]), np.interp(zs, CEN[:, 2], CEN[:, 1]), zs], -1); v1, f1 = clean(*tube(cen, .0165 if l < 3 else .019, k_)); v2, f2 = clean(*tube(np.array([[0, 0, .553], [0, 0, .672]]), .0205, k_)); pr = gear.spear(False)[2][0].reshape(-1, 4, 3); pick = np.round(np.linspace(0, len(pr) - 1, nb + 1)).astype(int); q = pr[pick]; v3 = np.concatenate([q[:, 0], q[:, 2]]); m_ = nb + 1; f3 = np.array([t for i in range(nb) for t in ((i, i + 1, m_ + i), (i + 1, m_ + i + 1, m_ + i))]); f3 = clean(v3, f3)[1]; f3 = np.vstack([f3, f3[:, ::-1]]); vv, ff, uu, nn = [], [], [], []; m = 0
        for k, (v, f) in enumerate(((v1, f1), (v2, f2), (v3, f3))):
            if l == 3 and k == 1: continue
            vv.append(v); ff.append(f + m); uu.append(unwrap(v, f, k) / [W, H]); nn.append(corner_normals(v, f, 75)); m += len(v)
        vv, ff, uu, nn = map(np.vstack, (vv, ff, uu, nn)); G.d['meshes'].append(dict(name=f'Spear_LOD{l}', primitives=[G.prim(vv - [0, 0, HOLD], ff, nn, uu, mt)])); print(f'Spear_LOD{l}', len(ff), 'triangles')
    G.d['nodes'].append(dict(name='Spear', mesh=0)); G.d['scenes'].append(dict(name='Scene', nodes=[0])); (P / 'export').mkdir(exist_ok=True); G.write(os.environ.get('SPEAROUT', P / 'export/mm7_m218_spear_opus.glb'))
if __name__ == '__main__': main()
