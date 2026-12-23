"""leaks.py <cand.glb> <out.glb> <level:share> ...: closes the places where the camera looks through a level. Over all clips and 34 directions: pixels whose nearest face is a back face with no front face within 25 mm behind it
(what see_through.py counts). The back faces that make up `share` of those pixels get a reversed twin (the project's lining, line.py), most seen first."""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]; import json; import numpy as np; import glb; from geo import L, F32, I32; from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1:3]; want = {int(a.split(':')[0]): float(a.split(':')[1]) for a in sys.argv[3:]}; d, B = glb.load(src); N = json.loads((Path(__import__('os').environ.get('REDUCE_PROJECT', H.parents[1])) / 'work/reduce/config.json').read_text())['node']
G = [(a, e) for e in (-25, 10, 45) for a in range(0, 360, 36)] + [(0, 85), (0, -85), (45, -60), (225, -60)]; P = []
for a in d['animations']:
    n = glb.Pose(d, B, a['name'], 0).length; P += [glb.Pose(d, B, a['name'], t) for t in (np.arange(0, n, 5 / 24) if a['name'] != 'Dead' else [0.])]
def draw(b, sc, T, S):
    img = np.full((S, S, 3), -1, 'f4'); zb = np.full((S, S), 1e9, 'f4'); i = np.arange(len(T)); L.raster(sc, F32(np.zeros_like(b)), I32(T), F32(np.c_[i & 255, i >> 8, i * 0] / .30), len(T), img, zb, S, S); return np.where(zb < 1e8, np.rint(img[..., 0]).astype(int) + 256 * np.rint(img[..., 1]).astype(int), -1), zb
for l, share in want.items():
    m = next(x for x in d['meshes'] if x['name'] == (f'{N}_LOD{l}' if l else N)); pr = m['primitives']; X = [glb.acc(d, B, p['attributes']['POSITION']) for p in pr]; o = np.cumsum([0] + [len(x) for x in X]); Ts = [glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int) for p in pr]; T = np.concatenate([t + a for t, a in zip(Ts, o)]); S, size = 500, 2.6
    def one(po):
        b = np.concatenate([glb.skin(d, B, p, po) for p in pr]); fn = np.cross(b[T[:, 1]] - b[T[:, 0]], b[T[:, 2]] - b[T[:, 0]]); at = (b.min(0) + b.max(0)) / 2; n = np.zeros(len(T), int)
        for az, el in G:
            z, e = np.radians(az), np.radians(el); w = np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); r = np.array([np.cos(z), 0, -np.sin(z)]); u = np.cross(w, r); q = b - at; sc = F32(np.c_[S / 2 + q @ r * S / size, S / 2 - q @ u * S / size, -(q @ w)]); f = fn @ w; fr, ba = np.flatnonzero(f > 0), np.flatnonzero(f < 0); _, zf = draw(b, sc, T[fr], S); ib, zb = draw(b, sc, T[ba][:, ::-1], S); k = (ib >= 0) & (zb < zf - .025) ; np.add.at(n, ba[ib[k]], 1)
            # a front face less than 1 mm in front covers it; those pixels have zf <= zb and are out already
        return n
    with ThreadPoolExecutor(5) as ex: n = sum(ex.map(one, P))
    od = np.argsort(-n); c = np.cumsum(n[od]) / max(n.sum(), 1); k = int(np.searchsorted(c, share)) + 1; pick = np.zeros(len(T), bool); pick[od[:k]] = n[od[:k]] > 0; print(m['name'], 'leak pixels', int(n.sum()), 'from', int((n > 0).sum()), 'faces; twins added', int(pick.sum()), 'for', share, flush=True); s = 0
    for p, t in zip(pr, Ts):
        J = t[pick[s:s + len(t)]]; s += len(t)
        if not len(J): continue
        u, inv = np.unique(J, return_inverse=True); nv = d['accessors'][p['attributes']['POSITION']]['count']
        for a, i in list(p['attributes'].items()):
            x = glb.acc(d, B, i); y = -x[u] if a == 'NORMAL' else x[u]; q = d['accessors'][i]; p['attributes'][a] = glb.add(d, B, np.r_[x, y], q['componentType'], q['type'], a == 'POSITION'); [d['accessors'][-1].update(normalized=True) for _ in [0] if q.get('normalized')]
        p['indices'] = glb.add(d, B, np.r_[t, inv.reshape(-1, 3)[:, ::-1] + nv].reshape(-1, 1), 5123, 'SCALAR')
glb.save(out, d, B)
