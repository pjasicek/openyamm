"""feet.py <glb> <out.png> [LOD ...]: both feet of each LOD from six sides, front faces only as in the game, coloured by part (boot brown, sole red, greave gold, cloth blue); prints
triangles per foot part and the gap between the boot's lower border and the sole."""
import sys; from pathlib import Path; P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
from geo import *; from transfer_textures import floats, source_faces, read_glb; from scipy.spatial import cKDTree; from PIL import Image
d, B = read_glb(Path(sys.argv[1])); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); K = 110 / 92.8; tr = cKDTree(V[T].mean(1)); S = 420; rows = []
COL = {'Boot': (.45, .27, .15), 'Sole': (.75, .05, .05), 'Greave': (.6, .45, .12), 'Trousers': (.1, .15, .5)}
for l in sys.argv[3:] or ['LOD0', 'LOD1', 'LOD2', 'LOD3']:
    m = next(m for m in d['meshes'] if m['name'] == 'M246' + ('' if l == 'LOD0' else '_' + l)); X, F, N, o = [], [], [], 0
    for p in m['primitives']: x = floats(d, B, p['attributes']['POSITION']).astype(float) @ C * K; X.append(x); N.append(floats(d, B, p['attributes']['NORMAL']) @ C); F.append(source_faces(d, B, p) + o); o += len(x)
    X, F, N = np.vstack(X), np.vstack(F), np.vstack(N); q = PF[tr.query(X[F].mean(1))[1]]; k = X[F][:, :, 2].min(1) < .34; F, q = F[k], q[k]; b = np.array([x.split('.')[0].split('_')[0] for x in q]); print(l, {n: int((b == n).sum()) for n in sorted(set(b))}); cells = []
    for s in 'LR':
        i = np.array([x.endswith('.' + s) for x in q]) & np.isin(b, ['Boot', 'Sole']); c = (X[F[i]].reshape(-1, 3).min(0) + X[F[i]].reshape(-1, 3).max(0)) / 2; c[2] = .12
        for az, el in ((0, 10), (60, 10), (-60, 10), (20, -35), (180, 10), (0, 60)) if s == 'L' else ((0, 10), (60, 10), (-60, 10)):
            z, e = np.radians(az), np.radians(el); v = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); r = np.array([np.cos(z), np.sin(z), 0]); u = np.cross(d_ := v, r) * -1; u = u if u[2] >= 0 else -u; Q = X - c; n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); fr = n @ v > 0
            img = np.empty((S, S, 3), np.float32); img[:] = (.2, .9, .9); zb = np.full((S, S), 1e9, np.float32); cl = np.array([COL.get(x, (.3, .3, .3)) for x in b]); L.raster(F32(np.c_[S / 2 + Q @ r * S / .42, S / 2 - Q @ u * S / .42, -(Q @ v)]), F32(np.c_[N @ r, N @ u, N @ v]), I32(F[fr]), F32(cl[fr] ** (1 / 2.2)), int(fr.sum()), img, zb, S, S); cells.append(np.clip(img, 0, 1))
    rows.append(np.concatenate(cells, 1))
Image.fromarray((np.concatenate(rows) * 255).astype('u1')).save(sys.argv[2]); print(sys.argv[2])
