"""Textured pictures from a finished GLB, any LOD, no Blender (front faces only, tier ramps as in the game, the GLB's own clips): glbview.py <glb> <LOD0..3> <out.png> <tiers, e.g. abc> <spec> ... ;
spec = clip:frame(30 fps):azimuth:elevation:[Joint=]x,y,z:size, one row per tier; wrap=<n> as last word breaks long rows. Same light as tview.py."""
import io, json, struct, sys; from pathlib import Path
import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import fast
from fast import glb
wrap = int(sys.argv.pop()[5:]) if sys.argv[-1].startswith('wrap=') else 0; src, lod, out, tiers, specs = sys.argv[1], int(sys.argv[2][-1]), sys.argv[3], sys.argv[4], sys.argv[5:]; RES, SS = 800, 2
b_ = open(src, 'rb').read(); n_ = struct.unpack_from('<I', b_, 12)[0]; doc = json.loads(b_[20:20 + n_]); BB = b_[28 + n_:]; Ty = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; Kk = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16); Cz = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def acc(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; t = np.dtype(Ty[a['componentType']]); k = Kk[a['type']]; return np.ndarray((a['count'], k), t, BB, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def pic(i): v = doc['bufferViews'][doc['images'][doc['textures'][i]['source']]['bufferView']]; o = v.get('byteOffset', 0); return Image.open(io.BytesIO(BB[o:o + v['byteLength']]))
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def base_of(m):
    M = doc['materials'][m]; a = np.asarray(pic(M['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB'), 'f4') / 255; e = M['extras']
    if 'openyamm_region_mask' not in e: return a
    k = np.asarray(pic(e['openyamm_region_mask']['index']).resize(a.shape[1::-1], Image.NEAREST), 'f4')[..., :1] / 255; l = lin(a); y = l @ np.array([.2126, .7152, .0722]); r = e['openyamm_region_ramps'][0]; c = np.array(r['colors']); x = np.linspace(*r['range'], len(c)); return enc(l * (1 - k) + np.stack([np.interp(y, x, c[:, q]) for q in range(3)], -1) * k).astype('f4')
mesh = next(m for m in doc['meshes'] if m['name'] == ('M428' if not lod else f'M428_LOD{lod}')); prim = sorted(mesh['primitives'], key=lambda q: 'Head' not in doc['materials'][q['material']]['name']); vv, F_, U_, N_, J_, W_, st, o = [], [], [], [], [], [], [], 0
for s_, q in enumerate(prim):
    A = q['attributes']; x = acc(A['POSITION']); f = acc(q['indices']).reshape(-1, 3).astype(int); vv.append(x @ Cz); F_.append(f + o); U_.append(acc(A['TEXCOORD_0'])[f]); N_.append((acc(A['NORMAL']) @ Cz)[f]); J_.append(acc(A['JOINTS_0'])); w = acc(A['WEIGHTS_0']).astype(float); W_.append(w / w.sum(1)[:, None]); st += [min(s_, 1)] * len(f); o += len(x)
VV, F, uv, nr, JJ, WW, st = np.concatenate(vv), np.concatenate(F_), np.concatenate(U_).astype('f4') * [1, -1] + [0, 1], np.concatenate(N_), np.concatenate(J_).astype(int), np.concatenate(W_), np.array(st); uv = uv.astype('f4')
sk = doc['skins'][0]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); nm = [doc['nodes'][j]['name'] for j in sk['joints']]; par = {c: i for i, x in enumerate(doc['nodes']) for c in x.get('children', [])}; C4 = np.eye(4); C4[:3, :3] = Cz.T; dv, df = glb(P.parent / 'mm8_m424_opus/export/mm8_m424_dagger_opus.glb')
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def pose(clip, t):
    L = [[np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float)] for x in doc['nodes']]; an = next(a for a in doc['animations'] if a['name'] == clip); M = {}
    for c in an['channels']:
        z = an['samplers'][c['sampler']]; T, Y = acc(z['input'])[:, 0], acc(z['output']).astype(float); i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, max(len(T) - 2, 0))); h = min(i + 1, len(T) - 1); k = np.clip((t - T[i]) / max(T[h] - T[i], 1e-9), 0, 1); y0, y1 = Y[i], Y[h]
        if c['target']['path'] == 'rotation': y1 = y1 if y0 @ y1 >= 0 else -y1; L[c['target']['node']][1] = y0 * (1 - k) + y1 * k
        elif c['target']['path'] == 'translation': L[c['target']['node']][0] = y0 * (1 - k) + y1 * k
    def w(i):
        if i not in M: m = np.eye(4); m[:3, :3] = qm(L[i][1]); m[:3, 3] = L[i][0]; M[i] = w(par[i]) @ m if i in par else m
        return M[i]
    return np.array([w(j) for j in sk['joints']])
def samp(t, u):
    h, w = t.shape[:2]; x, y = u[:, 0] % 1 * w - .5, u[:, 1] % 1 * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; T = lambda i, j: t[np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)]; return (T(x0, y0) * (1 - fx) + T(x0 + 1, y0) * fx) * (1 - fy) + (T(x0, y0 + 1) * (1 - fx) + T(x0 + 1, y0 + 1) * fx) * fy
def buffer(spec):
    clip, fr, az, el, at, size = spec.split(':'); G4 = pose(clip, float(fr) / 30); S4 = G4 @ IB; p = G4[:, :3, 3] @ Cz; M = np.einsum('vk,vkab->vab', WW, S4[JJ]); R3 = Cz.T @ M[:, :3, :3] @ Cz; v = np.einsum('vab,vb->va', M[:, :3, :3], VV @ Cz.T) + M[:, :3, 3]; v = v @ Cz; o = np.zeros(3); M = R3
    if '=' in at: j, at = at.split('='); o = p[nm.index(j)]
    at = o + np.array([float(x) for x in at.split(',')]); size = float(size); r, u, d = fast.view_axes(float(az), float(el)); j = nm.index('Dagger'); V = np.concatenate([v, (dv @ G4[j][:3, :3].T + G4[j][:3, 3]) @ Cz]); FF = np.concatenate([F, df + len(v)]); N = np.einsum('fkab,fkb->fka', M[F], nr); Z = RES * SS; q = V - at; X = np.c_[Z / 2 + q @ r * Z / size, Z / 2 - q @ u * Z / size, -(q @ d)].astype('f4')
    zb = np.full(Z * Z, 1e9, 'f4'); img = np.zeros((Z * Z, 3), 'f4'); idb = np.full(Z * Z, -1, 'i4'); tn = np.tile(np.float32([0, 0, 1]), (len(FF), 3)).astype('f4').copy(order='C'); col = np.ones((len(FF), 3), 'f4'); L = np.float32([0, 0, 1] * 3)
    fast.C.raster(len(FF), fast.pf(X[FF[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C')), fast.pf(tn), fast.pf(col), Z, Z, fast.pf(zb), fast.pf(img), fast.pi(idb), fast.pf(L), 1)
    k = np.flatnonzero(idb >= 0); f = idb[k]; x, y = k % Z + .5, k // Z + .5; a, b, e = (X[FF[f, i], :2].astype('f8') for i in range(3)); D = (b[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (e[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); D = np.where(abs(D) < 1e-9, 1e-9, D); wb = ((x - a[:, 0]) * (e[:, 1] - a[:, 1]) - (e[:, 0] - a[:, 0]) * (y - a[:, 1])) / D; we = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / D; W = np.clip(np.c_[1 - wb - we, wb, we], 0, 1); W /= W.sum(1)[:, None]
    dag = f >= len(F); h = ~dag; fh = f[h]; U = (uv[fh] * W[h][..., None]).sum(1) * [1, 1]; U = np.c_[U[:, 0], 1 - U[:, 1]]; n = (N[fh] * W[h][..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    P3 = V[F]; e1, e2 = P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(abs(det) < 1e-12, 1e-12, det)[:, None]; T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det; B = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; B /= np.linalg.norm(B, axis=1)[:, None] + 1e-9
    tb = np.where((st[fh] == 0)[:, None], samp(NB[0], U), samp(NB[1], U)); n = T[fh] * tb[:, :1] + B[fh] * tb[:, 1:2] + n * tb[:, 2:]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; sun = -.55 * r + .6 * u + .75 * d; sun /= np.linalg.norm(sun); lit = np.clip(n @ sun, 0, 1)[:, None] * np.float32([1.0, .97, .92]) * 1.35 + (.55 + .25 * n[:, 2:]) * np.float32([.52, .56, .66]); return Z, k, h, st[fh], U, lit
rows = []; NB = [np.asarray(pic(doc['materials'][q['material']]['normalTexture']['index']).convert('RGB'), 'f4') / 127.5 - 1 for q in prim]
bufs = [buffer(s) for s in specs]
for tier in tiers:
    base = [base_of(q['material'] if s_ == 0 else q['extensions']['KHR_materials_variants']['mappings']['abc'.index(tier)]['material']) for s_, q in enumerate(prim)]; row = []
    for Z, k, h, s, U, lit in bufs:
        cc = np.where((s == 0)[:, None], samp(base[0], U), samp(base[1], U)) ** 2.2 * lit; I = np.tile(np.float32([.17, .18, .20]), (Z * Z, 1)); I[k[~h]] = [.35, .36, .38]; I[k[h]] = cc; I = I.reshape(RES, SS, RES, SS, 3).mean((1, 3)); row.append(np.clip(I, 0, 1) ** (1 / 2.2))
    for i in range(0, len(row), wrap or len(row)): r_ = row[i:i + (wrap or len(row))]; r_ += [np.zeros_like(row[0])] * ((wrap or len(row)) - len(r_)); rows.append(np.concatenate(r_, 1))
Image.fromarray((np.concatenate(rows) * 255).astype('u1')).save(out); print('PICTURE', out)
