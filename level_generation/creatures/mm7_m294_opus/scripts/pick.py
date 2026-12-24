"""pick.py clip:frame:az/el:x,y,z|@Bone+x,y,z:size:px/py[,px/py ..] [res=800]: what a pixel of a view.py picture shows: part, rest place, texel of the 2K atlas, paint there."""
import sys, math; from geo import *; import rt
g = np.load(P / 'work/final.npz'); PT = [str(x) for x in g['parts']]; F = g['f']; r = rt.Rig('work/rig.npz'); r.V = g['v']; d = np.load(P / 'work/clips.npz'); res = float(next((x[4:] for x in sys.argv if x.startswith('res=')), 800)); from region_names import HEADS
hd = np.isin(np.array(PT)[g['part'][F[:, 0]]], HEADS); loc = np.zeros(len(F), int); loc[hd] = np.arange(hd.sum()); loc[~hd] = np.arange((~hd).sum()); GEO = {k: np.load(P / f'work/geo_{k}.npz')['uv'] for k in ('Body', 'Head')}
for s in [x for x in sys.argv[1:] if ':' in x]:
    c, f, a, at, size, px = s.split(':'); f = int(f); X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; z, e = (math.radians(float(x)) for x in a.split('/'))
    if at[0] == '@': n, _, o = at[1:].partition('+'); at = d[c + '|p'][f][r.ix[n]] + (np.array([float(x) for x in o.split(',')]) if o else 0)
    else: at = np.array([float(x) for x in at.split(',')])
    D = np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); rt_ = np.array([math.cos(z), math.sin(z), 0]); up = np.cross(D, rt_); T = X[F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); front = np.flatnonzero(fn @ D > (0 if 'back' not in sys.argv else -9))
    for q in px.split(','):
        x, y = (float(v) for v in q.split('/')); o = at + rt_ * (x / res - .5) * float(size) + up * (.5 - y / res) * float(size); A, B, C = (T[front][:, k] @ np.stack([rt_, up], 1) - [o @ rt_, o @ up] for k in range(3)); cr = lambda p, q: p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]; w = np.stack([cr(B, C), cr(C, A), cr(A, B)], 1); w = w / np.where(np.abs(w.sum(1)) < 1e-15, 1, w.sum(1))[:, None]; h = np.flatnonzero((w >= 0).all(1) & (np.abs(w.sum(1) - 1) < 1e-6))
        if not len(h): print(q, 'nothing'); continue
        dep = ((T[front][h] * w[h][..., None]).sum(1) @ D); j = h[dep.argsort()[::-1][:2]]
        for k in j: i = front[k]; m = 'Head' if hd[i] else 'Body'; uv = (GEO[m][loc[i]] * w[k][:, None]).sum(0) * [1, -1] + [0, 1]; print(q, PT[g['part'][F[i, 0]]], 'face', i, 'rest', (g['v'][F[i]] * w[k][:, None]).sum(0).round(3), 'texel', m, (uv * 2048).round().astype(int))
