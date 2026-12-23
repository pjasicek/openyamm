"""Holes as the game shows them (front faces only), after mm8_m412_opus/scripts/see_through.py but on numpy meshes: a ray that meets a back face first
and no front face within 25 mm behind it looks through her. see(v, f, part) -> {part: count}."""
from geo import *
def see(v, f, part, names, step=.010, dirs=None):
    T = Tree(v, f); f = T.f; out = {}; tot = 0; pts = []
    for az, el in dirs or [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]:
        z, e = math.radians(az), math.radians(el); D_ = np.array([-math.sin(z) * math.cos(e), math.cos(z) * math.cos(e), -math.sin(e)]); u = un(np.cross(D_, [0, 0, 1])); w = np.cross(u, D_); U, V, S = v @ u, v @ w, v @ D_; a, b = np.meshgrid(np.arange(U.min(), U.max(), step), np.arange(V.min(), V.max(), step)); O_ = a.reshape(-1, 1) * u + b.reshape(-1, 1) * w + D_ * (S.min() - .1); tot += len(O_); t, i, _ = T.ray(O_, D_); k = np.where((i >= 0) & (T.fn[i] @ D_ > 0))[0]
        if not len(k): continue
        first = i[k]; d0 = t[k]; d = d0.copy(); live = np.ones(len(k), bool); ok = np.zeros(len(k), bool)
        for _ in range(8):
            if not live.any(): break
            j = np.where(live)[0]; t2, i2, _ = T.ray(O_[k[j]] + D_ * (d[j] + 1e-4)[:, None], D_); m = i2 >= 0; d[j] += np.nan_to_num(t2) + 1e-4; fr = m & (T.fn[i2] @ D_ <= 0); ok[j[fr]] = (d[j] - d0[j])[fr] < .025; live[j[~m | fr]] = 0
        for q, h in zip(first[~ok], np.where(~ok)[0]): n = names[part[f[q, 0]]]; out[n] = out.get(n, 0) + 1; pts.append((n, (O_[k[h]] + D_ * d0[h]).round(3).tolist(), (az, el)))
    return out, tot, pts
if __name__ == '__main__':
    M = Mesh.load(P / 'work/lo.npz'); v, f, _ = M.tris(); names = list(M.p); part = np.concatenate([np.full(len(x[0]), i) for i, x in enumerate(M.p.values())]); o, n, p = see(v, f, part, names); print('rays', n, 'holes', sum(o.values()), o)
    for k in o: q = [x for x in p if x[0] == k]; print(k, q[:: max(1, len(q) // 4)][:4])
