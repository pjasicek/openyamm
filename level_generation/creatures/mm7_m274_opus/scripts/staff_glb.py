"""Staff texture (from the 3D place of every texel) and GLB: work/maps/m274_staff_*.png, export/mm7_m274_staff_opus.glb. Same frame as the installed staff: y up the shaft, node 'Staff'."""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); M = P / 'work/maps'; M.mkdir(exist_ok=True); (P / 'export').mkdir(exist_ok=True); N = 1024; R = raster.load('Staff', N); q = np.load(P / 'work/geo_Staff.npz'); own = R['part'] >= 0; X, m, no = R['pos'][own], R['part'][own], R['nor'][own]
def noise(p, f, seed):                                     # smooth 3D value noise at the points p, f = cells per metre (per axis)
    r = np.random.default_rng(seed).random((32, 32, 32)); return ndimage.map_coordinates(r, (p * f % 32).T, order=1, mode='grid-wrap')
fb = lambda p, f, s: sum(noise(p, np.array(f) * 2 ** i, s + i) * .5 ** i for i in range(3)) / 1.75 - .5
c = np.zeros((len(X), 3)); h = np.zeros(len(X)); ro = np.zeros(len(X)); w = m == 0; p = X[w]; a = np.arctan2(p[:, 2], p[:, 0]); cyl = np.c_[np.cos(a) * .012, p[:, 1], np.sin(a) * .012]
gr = fb(cyl, (420, 9, 420), 3); br = fb(p, (60, 5, 60), 9); fine = fb(cyl, (900, 30, 900), 5); lum = 1 + 1.3 * gr + .7 * br + .5 * fine; c[w] = np.array([.40, .185, .105]) * np.clip(lum, .45, 1.7)[:, None]; h[w] = .5 * gr + .4 * fine; ro[w] = .62 - .2 * gr
w = m == 1; p = X[w]; ham = fb(p, (170, 170, 170), 21); wear = fb(p, (40, 40, 40), 33); fine = fb(p, (700, 700, 700), 44); c[w] = np.array([.70, .50, .20]) * np.clip(1 + .75 * ham + .55 * wear + .25 * fine, .5, 1.6)[:, None]; h[w] = ham + .3 * fine; ro[w] = .42 + .3 * wear
y = p[:, 1]; band = (np.abs((y * 32) % 1 - .5) < .07) & (np.hypot(p[:, 0], p[:, 2]) < .035); cw = c[w]; cw[band] *= .52; c[w] = cw; hw = h[w]; hw[band] -= .7; h[w] = hw      # engraved rings on the neck and butt
w = m == 2; n = no[w]; f = (n @ np.array([.35, .75, .56])) * .5 + .5; f2 = np.random.default_rng(5).random(4096)[(np.abs(n.round(2) @ [131, 517, 919]) * 10).astype(int) % 4096]; c[w] = np.array([.62, .035, .05]) * (.45 + .75 * f + .5 * f2)[:, None] + np.array([.30, .10, .10]) * np.clip(f2 - .75, 0, 1)[:, None] * 1.6; ro[w] = .16
ao = np.asarray(Image.open(P / 'work/Staff_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4')[own] / 255 if (P / 'work/Staff_ao.png').exists() else np.ones(len(X)); c *= (.45 + .55 * ao)[:, None]
def full(a, fill=0.): o = np.full((N, N) + a.shape[1:], fill, 'f4'); o[own] = a; return o[tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True))]
H = ndimage.gaussian_filter(full(h), 1.0); nx, ny = -ndimage.sobel(H, 1) / 8 * 2.2, ndimage.sobel(H, 0) / 8 * 2.2; nn = np.dstack([nx, ny, np.ones_like(nx)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); orm = np.dstack([full(np.where(m == 1, .55, np.where(m == 2, .9, .18))), full(np.clip(ro, .15, 1)), np.zeros((N, N), 'f4')])
for a, s in ((full(np.clip(c, 0, 1)), 'basecolor'), (orm, 'orm'), (nn * .5 + .5, 'normal')): Image.fromarray((a * 255 + .5).clip(0, 255).astype('u1')).resize((512, 512), Image.LANCZOS).save(M / f'm274_staff_{s}.png')
B = bytearray(); D = dict(asset=dict(version='2.0', generator='OpenYAMM mm7_m274_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Staff', mesh=0)], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
def view(b): B.extend(b'\0' * (-len(B) % 4)); D['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b))); B.extend(b); return len(D['bufferViews']) - 1
def acc(a, t, k, mm=False):
    a = np.ascontiguousarray(a, k); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123}[k], count=len(a), type=t)
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    D['accessors'].append(d); return len(D['accessors']) - 1
def tex(s): D['images'].append(dict(name=f'm274_staff_{s}', mimeType='image/png', bufferView=view((M / f'm274_staff_{s}.png').read_bytes()))); D['textures'].append(dict(source=len(D['images']) - 1, sampler=0)); return dict(index=len(D['textures']) - 1)
uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; key, inv = np.unique(np.c_[q['v'][q['f'].ravel()], q['n'].reshape(-1, 3).round(4), uv.round(6)], axis=0, return_inverse=True); n = key[:, 3:6] / np.linalg.norm(key[:, 3:6], axis=1)[:, None]
D['materials'] = [dict(name='M274StaffOpus', pbrMetallicRoughness=dict(baseColorTexture=tex('basecolor'), metallicRoughnessTexture=tex('orm'), metallicFactor=0), normalTexture=tex('normal'), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True))]
D['meshes'] = [dict(name='Staff', primitives=[dict(attributes=dict(POSITION=acc(key[:, :3], 'VEC3', 'f4', True), NORMAL=acc(n, 'VEC3', 'f4'), TEXCOORD_0=acc(key[:, 6:], 'VEC2', 'f4')), indices=acc(inv.ravel(), 'SCALAR', 'u2'), material=0)])]
B.extend(b'\0' * (-len(B) % 4)); D['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(D, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); o = P / 'export/mm7_m274_staff_opus.glb'; o.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B); print('STAFF', len(q['f']), 'tris', len(key), 'verts', o.stat().st_size)
