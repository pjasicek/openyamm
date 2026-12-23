"""Textured picture in seconds, no Blender: tview.py <out.png> <tiers, e.g. abc, or - for the shared colours> <spec> ... ; tier w = weak texels red (weak.py); spec = clip:frame:azimuth:elevation:[Joint=]x,y,z:size. One row per tier; front faces only,
normal map, sun and sky, no shadows. Reads work/{rig,clips,geo_*}.npz and work/maps. Missing maps are grey."""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import fast, ctypes
from fast import glb
out, tiers, specs = sys.argv[1], sys.argv[2], sys.argv[3:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); nm = [str(x) for x in g['names']]; RES, SS = 800, 2
G = [np.load(P / f'work/geo_{w}.npz') for w in ('Head', 'Body')]; F = np.concatenate([q['ri'] for q in G]); uv = np.concatenate([q['uv'] for q in G]).astype('f4'); nr = np.concatenate([q['n'] for q in G]); st = np.r_[np.zeros(len(G[0]['ri']), int), np.ones(len(G[1]['ri']), int)]; dv, df = glb(P.parent / 'mm8_m424_opus/export/mm8_m424_dagger_opus.glb')
def im(f, d=(150, 150, 150)):
    f = P / 'work/maps' / f; return np.asarray(Image.open(f).convert('RGB'), 'f4') / 255 if f.exists() else np.tile(np.array(d, 'f4') / 255, (64, 64, 1))
def samp(t, u):
    h, w = t.shape[:2]; x, y = u[:, 0] % 1 * w - .5, u[:, 1] % 1 * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; T = lambda i, j: t[np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)]; return (T(x0, y0) * (1 - fx) + T(x0 + 1, y0) * fx) * (1 - fy) + (T(x0, y0 + 1) * (1 - fx) + T(x0 + 1, y0 + 1) * fx) * fy
rows = []; NB = [im('m428_head_normal.png', (128, 128, 255)) * 2 - 1, im('m428_normal.png', (128, 128, 255)) * 2 - 1]
def buffer(spec):
    clip, fr, az, el, at, size = spec.split(':'); fr = min(int(fr), len(c[clip + '|R']) - 1); R, p = c[clip + '|R'][fr], c[clip + '|p'][fr]; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); M = np.einsum('vj,jab->vab', g['w'], A, optimize=True); v = np.einsum('vab,vb->va', M, g['v']) + g['w'] @ t; o = np.zeros(3)
    if '=' in at: j, at = at.split('='); o = p[nm.index(j)]
    at = o + np.array([float(x) for x in at.split(',')]); size = float(size); r, u, d = fast.view_axes(float(az), float(el)); j = nm.index('Dagger'); V = np.concatenate([v, dv @ R[j].T + p[j]]); FF = np.concatenate([F, df + len(v)]); N = np.einsum('fkab,fkb->fka', M[F], nr); Z = RES * SS; q = V - at; X = np.c_[Z / 2 + q @ r * Z / size, Z / 2 - q @ u * Z / size, -(q @ d)].astype('f4')
    zb = np.full(Z * Z, 1e9, 'f4'); img = np.zeros((Z * Z, 3), 'f4'); idb = np.full(Z * Z, -1, 'i4'); tn = np.tile(np.float32([0, 0, 1]), (len(FF), 3)).astype('f4').copy(order='C'); col = np.ones((len(FF), 3), 'f4'); L = np.float32([0, 0, 1] * 3)
    fast.C.raster(len(FF), fast.pf(X[FF[:, [0, 2, 1]]].reshape(-1, 9).copy(order='C')), fast.pf(tn), fast.pf(col), Z, Z, fast.pf(zb), fast.pf(img), fast.pi(idb), fast.pf(L), 1)
    k = np.flatnonzero(idb >= 0); f = idb[k]; x, y = k % Z + .5, k // Z + .5; a, b, e = (X[FF[f, i], :2].astype('f8') for i in range(3)); D = (b[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (e[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); D = np.where(abs(D) < 1e-9, 1e-9, D); wb = ((x - a[:, 0]) * (e[:, 1] - a[:, 1]) - (e[:, 0] - a[:, 0]) * (y - a[:, 1])) / D; we = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / D; W = np.clip(np.c_[1 - wb - we, wb, we], 0, 1); W /= W.sum(1)[:, None]
    dag = f >= len(F); h = ~dag; fh = f[h]; U = (uv[fh] * W[h][..., None]).sum(1) * [1, 1]; U = np.c_[U[:, 0], 1 - U[:, 1]]; n = (N[fh] * W[h][..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    P3 = V[F]; e1, e2 = P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(abs(det) < 1e-12, 1e-12, det)[:, None]; T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det; B = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; B /= np.linalg.norm(B, axis=1)[:, None] + 1e-9
    tb = np.where((st[fh] == 0)[:, None], samp(NB[0], U), samp(NB[1], U)); n = T[fh] * tb[:, :1] + B[fh] * tb[:, 1:2] + n * tb[:, 2:]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; sun = -.55 * r + .6 * u + .75 * d; sun /= np.linalg.norm(sun); lit = np.clip(n @ sun, 0, 1)[:, None] * np.float32([1.0, .97, .92]) * 1.35 + (.55 + .25 * n[:, 2:]) * np.float32([.52, .56, .66]); return Z, k, h, st[fh], U, lit
bufs = [buffer(s) for s in specs]
for tier in tiers:
    base = [im('m428_head_basecolor_weak.png' if tier == 'w' else 'm428_head_basecolor.png'), im('m428_basecolor.png' if tier == '-' else f'tier_m428_m428_{tier}.png')]; row = []
    for Z, k, h, s, U, lit in bufs:
        cc = np.where((s == 0)[:, None], samp(base[0], U), samp(base[1], U)) ** 2.2 * lit; I = np.tile(np.float32([.17, .18, .20]), (Z * Z, 1)); I[k[~h]] = [.35, .36, .38]; I[k[h]] = cc; I = I.reshape(RES, SS, RES, SS, 3).mean((1, 3)); row.append(np.clip(I, 0, 1) ** (1 / 2.2))
    rows.append(np.concatenate(row, 1))
Image.fromarray((np.concatenate(rows) * 255).astype('u1')).save(out); print('PICTURE', out)
