"""plug.py -> work/plug.npz: 16 triangles that close the roll collar's inner lower ring under the neck (from 45 degrees above one looked past the chin through the body). They are added at the export (export.py, lod.py) to
the frozen Body: same vertices and weights as the ring, UVs of one dark texel patch deep inside the collar; no frozen UV changes. body(): geo_Body with them."""
from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]
def body(q, which):
    q = {k: q[k] for k in ('v', 'f', 'uv', 'n', 'part', 'mat', 'lin', 'ri', 'fid')}
    if which == 'Body': z = np.load(P / 'work/plug.npz'); q.update({k: np.concatenate([q[k], z[k]]) for k in ('f', 'uv', 'n', 'part', 'mat', 'lin', 'ri', 'fid')})
    return q
if __name__ == '__main__':
    g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / 'work/frozen/geo_Body.npz'); pn = [str(x) for x in g['parts']]; v = g['v']; c = pn.index('Cowl'); f = q['ri'][q['part'] == c]; w = np.unique(v.round(6), axis=0, return_inverse=True)[1].reshape(-1); e = f[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); _, i, n = np.unique(np.sort(w[e], 1), axis=0, return_index=True, return_counts=True); o = e[i[n == 1]]; o = o[(np.abs(v[o][..., 0]) < .06).all(1) & (v[o][..., 1] > -.09).all(1)]; to = {w[a]: (a, b) for a, b in o}; s = next(iter(to)); ring = []
    while len(ring) < len(o): a, b = to[s]; ring.append(a); s = w[b]
    ring = ring[::-1]; X = v[ring]; print('ring', len(ring), X.min(0).round(3), X.max(0).round(3)); T = []; r = list(range(len(ring)))
    while len(r) > 2:                                      # ears with the shortest diagonal first
        k = min(range(len(r)), key=lambda k: np.linalg.norm(X[r[k - 1]] - X[r[(k + 1) % len(r)]])); T.append([ring[r[k - 1]], ring[r[k]], ring[r[(k + 1) % len(r)]]]); r.pop(k)
    T = np.array(T); nn = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); print('up', (nn[:, 2] > 0).sum(), 'of', len(T)); T = T if (nn[:, 2] > 0).mean() > .5 else T[:, ::-1]; ao = np.asarray(__import__('PIL.Image', fromlist=['x']).open(P / 'work/Body_ao.png').convert('L'), float); k = np.flatnonzero(q['part'] == c); u = q['uv'][k].mean(1); a = ao[((1 - u[:, 1]) * len(ao)).astype(int), (u[:, 0] * len(ao)).astype(int)]; t = q['uv'][k[a.argsort()[3]]]; t = t.mean(0) + (t - t.mean(0)) * .5; m = len(T); up = np.tile([0., 0, 1], (m, 3, 1))
    np.savez(P / 'work/plug.npz', f=T, ri=T, uv=np.tile(t, (m, 1, 1)), n=up, part=np.full(m, c), mat=np.full(m, q['mat'][k[0]]), lin=np.zeros(m, bool), fid=np.full(m, -1)); print('PLUG', m, 'ao there', a.min())
