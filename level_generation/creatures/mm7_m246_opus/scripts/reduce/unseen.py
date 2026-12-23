"""unseen.py <cand.glb> <out.npz> [levels] [every]: how many pixels each triangle ever gets (front faces only, hidden ones left out), over every clip (every n-th 24th of a second), 34 directions, the weapon left out.
drop.py takes the triangles out that no picture shows. Picture scale: 270 px per metre at LOD0 and LOD1, half of that at LOD2 and LOD3, which is still more than the level is shown at."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]; import json; import numpy as np; import glb; from geo import L, F32, I32; from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1:3]; lev = sys.argv[3] if len(sys.argv) > 3 else '0123'; ev = float(sys.argv[4]) if len(sys.argv) > 4 else 3; d, B = glb.load(src); N = json.loads((Path(__import__('os').environ.get('REDUCE_PROJECT', H.parents[1])) / 'work/reduce/config.json').read_text())['node']; res = {}
G = [(a, e) for e in (-25, 10, 45) for a in range(0, 360, 36)] + [(0, 85), (0, -85), (45, -60), (225, -60)]; poses = []
for a in d['animations']:
    if a['name'] == 'Dead': poses.append((a['name'], 0.)); continue
    n = glb.Pose(d, B, a['name'], 0).length; poses += [(a['name'], t) for t in np.arange(0, n, ev / 24)]
P = [glb.Pose(d, B, *x) for x in poses]; print('poses', len(P), flush=True)
for m in d['meshes']:
    l = {N: 0, **{f'{N}_LOD{i}': i for i in (1, 2, 3)}}.get(m['name'])
    if l is None or str(l) not in lev: continue
    pr = m['primitives']; X = [glb.acc(d, B, p['attributes']['POSITION']) for p in pr]; o = np.cumsum([0] + [len(x) for x in X]); T = np.concatenate([glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int) + a for p, a in zip(pr, o)]); S = 700 if l < 2 else 350; size = 2.6
    def one(po):
        b = np.concatenate([glb.skin(d, B, p, po) for p in pr]); fn = np.cross(b[T[:, 1]] - b[T[:, 0]], b[T[:, 2]] - b[T[:, 0]]); at = (b.min(0) + b.max(0)) / 2; n = np.zeros(len(T), int)
        for az, el in G:
            z, e = np.radians(az), np.radians(el); w = np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); r = np.array([np.cos(z), 0, -np.sin(z)]); u = np.cross(w, r); fr = np.flatnonzero(fn @ w > 0); q = b - at; sc = F32(np.c_[S / 2 + q @ r * S / size, S / 2 - q @ u * S / size, -(q @ w)]); img = np.full((S, S, 3), -1, 'f4'); zb = np.full((S, S), 1e9, 'f4'); ids = np.arange(len(fr)); L.raster(sc, F32(np.zeros_like(b)), I32(T[fr]), F32(np.c_[ids & 255, ids >> 8, ids * 0] / .30), len(fr), img, zb, S, S); k = zb < 1e8; i = np.rint(img[..., 0][k]).astype(int) + 256 * np.rint(img[..., 1][k]).astype(int); np.add.at(n, fr[i], 1)
        return n
    with ThreadPoolExecutor(5) as ex: n = sum(ex.map(one, P))
    for i, p in enumerate(pr): c = d['accessors'][p['indices']]['count'] // 3; s = sum(d['accessors'][q['indices']]['count'] // 3 for q in pr[:i]); res[f'{l}_{i}'] = n[s:s + c]
    print(m['name'], len(T), 'never', int((n == 0).sum()), '< 1 px per 1000 pictures', int((n < len(P) * len(G) / 1000).sum()), 'of', len(P) * len(G), 'pictures', flush=True)
np.savez(out, **res)
