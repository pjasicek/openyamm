"""The axe as its own model: axe_glb.py -> work/axe/ (maps, 1024 and 512) and export/mm6_dwa1_axe_opus.glb with LOD0 to LOD3 (axe.build with fewer rows and sides, the same picture on all). Run with claude_shared/gltf_venv.
Atlas 1024: the haft unrolled along the top (each half shows the painted broad side), below it blade and star from the side, both faces on one chart. Paint: references_repaint/axe_front.png, no colour tiers (the native axe has none)."""
import json, os, struct
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import axe
P = axe.P; O = Path(os.environ.get('AXE_MAPS', P / 'work/axe')); O.mkdir(parents=True, exist_ok=True); S = 1254; N = 1024; nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
# ---- charts, pixels of the atlas. Haft: along x 1480 px per metre, half a turn on 118 rows. Blade: 2150 px per metre
HX, HY, HH, HK = 22, 14, 118, 1480; BK, BX, BY = 2150, 60 + .225 * 2150, 176 + .482 * 2150
def unwrap(v, f, m):
    p = v[f]; c = p.mean(1); n = nrm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])); r = np.hypot(p[..., 0], p[..., 2]); blade = (np.arange(len(f)) >= NH[0]); uv = np.zeros((len(f), 3, 2))
    a = np.arctan2(np.abs(p[..., 2]), p[..., 0]) / np.pi; a = np.where(r < 1e-6, .5, a); uv[..., 0] = HX + (p[..., 1] + .20) * HK; uv[..., 1] = HY + a * HH      # both halves of the haft on one strip: the seams lie at the edges of the picture
    cap = ~blade & (np.abs(n[:, 1]) > .95); uv[cap] = np.stack([p[..., 0], p[..., 2]], -1)[cap] / .064 * 9 + np.where((p[cap][:, :1, 1:2] > .43), HX + (.4445 + .20) * HK, HX + (-.178 + .20) * HK) * [1, 0] + [0, HY + HH / 2]      # each end cap a small clean spot of its own metal; the wider one before showed a half-moon of the ring
   
    uv[blade] = (np.stack([BX + p[..., 0] * BK, BY - p[..., 1] * BK], -1))[blade]
    rim = blade & (np.abs(n[:, 2]) < .30); q = p[rim]; d = nrm(np.stack([-n[rim][:, 0], n[rim][:, 1]], -1)); uv[rim] += (d[:, None] * ((np.abs(q[..., 2]).max(1)[:, None] - q[..., 2]) * BK)[..., None])      # the narrow inner rim: its depth laid into the plate beside it
    return uv / N
def corner_normals(v, f, deg):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fu = nrm(fn); o = np.empty((len(f), 3, 3)); at = {}; [at.setdefault(tuple(np.round(v[x], 6)), []).append(i) for i, t in enumerate(f) for x in t]
    for i, t in enumerate(f):
        for j, x in enumerate(t): o[i, j] = nrm(sum(fn[k] for k in at[tuple(np.round(v[x], 6))] if fu[k] @ fu[i] > np.cos(np.radians(deg))))
    return o
LV = [dict(), dict(S=6, K=11, rings=[0, 2, 5, 7, 9, 11, 13, 15, 17, 19, 21], ka=3, kb=3), dict(S=5, K=8, rings=[0, 2, 5, 8, 12, 13, 18], ka=3, kb=3, bevel=False), dict(S=3, K=6, rings=[2, 5, 18], ka=3, kb=3, bevel=False)]      # until 24 Dec 460, 256 and 132 triangles
# ---- maps: the painted broad side, moved onto the render, then laid on the atlas
im = Image.open(P / 'references_repaint/axe_front.png').convert('RGB').resize((S, S), Image.LANCZOS); re = Image.open(P / 'work/repaint/axe_front.png').convert('RGB'); arr, ren = (np.asarray(x, 'f4') / 255 for x in (im, re)); fig = lambda a: ndimage.gaussian_filter((np.abs(a - np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)], 0)).max(2) > .09).astype('f4'), 1) > .5; A, B = fig(arr), fig(ren)
from scipy.optimize import minimize
def warp(x): c = S / 2; return np.diag([1 / x[2], 1 / x[3]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
sm = lambda m: ndimage.gaussian_filter(m.astype('f4'), 2); a_, b_ = sm(A), sm(B); cost = lambda x: ((ndimage.affine_transform(a_, *warp(x), order=1) - b_) ** 2).mean(); best = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [8, 0, 1, 1], [0, 8, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=160)).x; print('axe picture: shift', best[:2].round(1), 'scale', best[2:].round(4), 'outline', round(float((A & B).sum() / (A | B).sum()), 3))
al = np.stack([ndimage.affine_transform(arr[..., c], *warp(best), order=1, mode='nearest') for c in range(3)], -1); ok = ndimage.binary_erosion(B & (ndimage.affine_transform(A.astype('f4'), *warp(best), order=1) > .5), iterations=2); al = al[tuple(ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True))]
SS = 2 * N; gy, gx = np.mgrid[0:SS, 0:SS] * .5 + .25; haft = gy < 156; X = np.where(haft, 0, (gx - BX) / BK); Y = np.where(haft, (gx - HX) / HK - .20, (BY - gy) / BK); V0, F0, M0, _ = axe.build(); V0 = np.array(V0); F0 = np.array(F0)
rad = np.interp(Y, *zip(*sorted({y: r for y, r in [(-.198, .010), (-.196, .024), (-.186, .0315), (-.170, .0325), (-.160, .027), (-.156, .0225), (-.150, .02), (.165, .02), (.17, .0245), (.206, .0245), (.211, .0205), (.256, .0205), (.26, .029), (.356, .029), (.361, .0215), (.388, .0215), (.392, .027), (.404, .032), (.424, .032), (.436, .026), (.439, .0165), (.449, .0125)]}.items()))); X = np.where(haft, np.cos(np.clip((gy - HY) / HH, 0, 1) * np.pi) * rad * .80, X); Y = np.where(haft, np.clip(Y, -.196, .447), Y)
px, py = ((X + .02) / .70 + .5) * S - .5, (.5 - (Y - .141) / .70) * S - .5; col = np.stack([ndimage.map_coordinates(al[..., c], [py, px], order=1, mode='nearest') for c in range(3)], -1); box = lambda a: a.reshape(N, 2, N, 2, -1).mean((1, 3)); L = np.array([.2126, .7152, .0722]); lum = col @ L; sat = (col.max(2) - col.min(2)) / np.maximum(col.max(2), .02); steel = ndimage.gaussian_filter((sat < .22).astype('f4'), 2); gold = haft & (np.interp(Y, [-.157, -.156, .165, .17, .206, .211, .388, .392, .436, .439], [1, 0, 0, 1, 1, 0, 0, 1, 1, 0]) > .5)
fl = ndimage.gaussian_filter(lum, 24); lum2 = np.where(haft, lum, lum + .15 * (fl - lum)); col = col * (lum2 / np.maximum(lum, .02))[..., None]
orm = np.zeros((SS, SS, 3), 'f4'); orm[:] = [.14, .72, 0]; orm = orm * (1 - steel[..., None]) + np.array([.85, .30, 0]) * steel[..., None]; orm[gold] = [.75, .34, 0]; orm[..., 1] = np.clip(orm[..., 1] - .4 * (lum - ndimage.gaussian_filter(lum, 12)), .18, 1)
h = ndimage.gaussian_filter(lum, 1.2) - ndimage.gaussian_filter(lum, 9); nb = np.dstack([-ndimage.sobel(h, 1) * 1.1, ndimage.sobel(h, 0) * 1.1, np.ones((SS, SS))]); nb = nrm(nb); save = lambda a, f, s=N: Image.fromarray((np.clip(box(a), 0, 1) * 255 + .5).astype('u1')).resize((s, s), Image.BOX).save(O / f); save(col, 'dwa1_axe_basecolor.png'); save(nb * .5 + .5, 'dwa1_axe_normal.png'); save(orm, 'dwa1_axe_orm.png', 512)
# ---- model
bl = bytearray(); D = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_dwa1_opus'), scene=0, scenes=[dict(name='Scene', nodes=[0])], nodes=[dict(name='Axe', mesh=0)], meshes=[], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
def view(b): bl.extend(b'\0' * (-len(bl) % 4)); D['bufferViews'].append(dict(buffer=0, byteOffset=len(bl), byteLength=len(b))); bl.extend(b); return len(D['bufferViews']) - 1
def acc(a, ty, c='f4', mm=False):
    a = np.ascontiguousarray(a, c); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123}[c], count=len(a), type=ty)
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    D['accessors'].append(d); return len(D['accessors']) - 1
def tex(f): D['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=view((O / f).read_bytes()))); D['textures'].append(dict(source=len(D['images']) - 1, sampler=0)); return dict(index=len(D['textures']) - 1)
D['materials'] = [dict(name='Dwa1Axe', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex('dwa1_axe_basecolor.png'), metallicRoughnessTexture=tex('dwa1_axe_orm.png')), normalTexture=tex('dwa1_axe_normal.png'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))]
for l, k in enumerate(LV):
    v, f, m, _ = axe.build(**k); v, f, m = np.array(v), np.array(f), np.array(m); s = k.get('S', 12); pr = len(k['rings']) if 'rings' in k else 22; hv = pr * s + 2; NH = [int((f.max(1) < hv).sum())]; assert (f[:NH[0]] < hv).all() and (f[NH[0]:] >= hv).all()
    uv = unwrap(v, f, m); n = corner_normals(v, f, 38 if l == 0 else 50); key, inv = np.unique(np.c_[f.ravel(), n.reshape(-1, 3).round(4), uv.reshape(-1, 2).round(6)], axis=0, return_inverse=True); i = key[:, 0].astype(int); at = dict(POSITION=acc(v[i], 'VEC3', mm=True), NORMAL=acc(nrm(key[:, 1:4]), 'VEC3'), TEXCOORD_0=acc(key[:, 4:], 'VEC2')); D['meshes'].append(dict(name='Axe' + (f'_LOD{l}' if l else ''), primitives=[dict(attributes=at, indices=acc(inv.ravel(), 'SCALAR', 'u2'), material=0)])); print(D['meshes'][-1]['name'], len(f), 'triangles', len(i), 'vertices', 'uv', uv.min((0, 1)).round(3), uv.max((0, 1)).round(3))
D['meshes'][0]['extras'] = dict(openyamm_lods=[1, 2, 3]); bl.extend(b'\0' * (-len(bl) % 4)); D['buffers'] = [dict(byteLength=len(bl))]; js = json.dumps(D).encode(); js += b' ' * (-len(js) % 4); (P / 'export').mkdir(exist_ok=True); out = Path(os.environ.get('AXE_OUT', P / 'export/mm6_dwa1_axe_opus.glb')); out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bl)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bl), 0x004E4942) + bl); print('WROTE', out, out.stat().st_size)
