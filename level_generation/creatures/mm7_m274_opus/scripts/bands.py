"""Gold borders and clean normals: bands.py -> work/Body_band.png (4096: 255 = brocade), work/Body_bd.npz (d = metres to the garment's border / width, along = metres along it) and work/Body_normal.png
(raw bake kept as Body_normal_raw.png; rays that hit a wrong surface replaced). The borders follow the garment's own open edges, so they are straight and equally wide."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; N = 4096; R = raster.load('Body', N); part, pos = R['part'], R['pos']; g = np.load(P / 'work/rig.npz'); names = [str(x) for x in g['parts']]; q = np.load(P / 'work/geo_Body.npz')
def border(name, keep):
    f = q['f'][q['part'] == names.index(name)]; w = np.unique(np.round(q['v'], 5), axis=0, return_inverse=True)[1].ravel()[f]; vv = np.zeros((w.max() + 1, 3)); vv[w.ravel()] = q['v'][f.ravel()]; e = np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]); u, c = np.unique(np.sort(e, 1), axis=0, return_counts=True); u = u[c == 1]; m = vv[u].mean(1); u = u[keep(m)]; adj = {}
    for a, b in u: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    pts, al, seen, run = [], [], set(), 0.     # walk every chain so that the scroll runs on without a jump
    for s in sorted(adj, key=lambda x: len(adj[x])):
        while True:
            nx = [b for b in adj[s] if (min(s, b), max(s, b)) not in seen]
            if not nx: break
            b = nx[0]; seen.add((min(s, b), max(s, b))); L = np.linalg.norm(vv[b] - vv[s]); k = max(2, int(L / .0008)); t = np.linspace(0, 1, k)[:, None]; pts.append(vv[s] * (1 - t) + vv[b] * t); al.append(run + t[:, 0] * L); run += L; s = b
    print(name, 'border', len(u), 'edges', round(run, 2), 'm'); return np.concatenate(pts), np.concatenate(al)
D = np.full((N, N), 9., 'f4'); A = np.zeros((N, N), 'f4'); Wd = np.full((N, N), 1., 'f4')
def put(target, src, keep, w):
    pt, al = border(src, keep); m = part == names.index(target); d, i = cKDTree(pt).query(pos[m], workers=6); ww = w(pt[i]) if callable(w) else np.full(len(d), w); D[m] = d; A[m] = al[i]; Wd[m] = ww
zt = lambda n: q['v'][q['f'][q['part'] == names.index(n)]][..., 2].max()
hem = lambda lo, hi, z: lambda p: np.where(p[:, 2] < z, hi, lo); low = lambda n, d=.03: (lambda t: lambda m: m[:, 2] < t - d)(zt(n))
put('Skirt', 'Skirt', low('Skirt'), .042); put('Cape', 'Cape', low('Cape'), hem(.030, .036, .13)); put('CapeIn', 'Cape', low('Cape'), .012); put('Inner', 'Inner', lambda m: m[:, 2] < .2, .022); put('Top', 'Top', lambda m: np.abs(m[:, 0]) > .33, .026)
m = (part == names.index('Top')) & (np.abs(pos[..., 0]) < .06) & (R['nor'][..., 1] < 0); D[m] = .019 - np.minimum(np.abs(np.abs(pos[..., 0][m])), .06) ; D[m] = np.where(D[m] > 0, .0095 - np.abs(D[m] - .0095), 9.); A[m] = pos[..., 2][m]; Wd[m] = .038      # strip on the chest: distance from its nearer edge
s = np.where(m, np.where(D < 9, 1., -1.), 0); px = np.linalg.norm(R['dx'], axis=2); sd = np.where(m, .019 - np.abs(pos[..., 0]), Wd - D); band = np.clip(sd / np.maximum(px, 1e-5) + .5, 0, 1) * (part >= 0); Image.fromarray((band * 255 + .5).astype('u1')).save(P / 'work/Body_band.png'); np.savez(P / 'work/Body_bd.npz', sd=sd.astype('f4'), d=np.where(m, .019 - np.abs(pos[..., 0]), D).astype('f4'), along=A, w=Wd, strip=m)
print('band share', round(float((band > .5).mean()), 4))
