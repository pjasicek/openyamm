from geo import *
m = Mesh.load(P / 'work/low.npz')
for k in 'LR':
    v, f, _ = m.p['Sole.' + k]; f = np.asarray(f); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); print(k, len(v), len(f), [(i, f[i].tolist(), (un(c[i])).round(2).tolist(), (np.linalg.norm(c[i]) * 1e6).round(1)) for i in range(len(f)) if 27 in f[i] or 45 in f[i]]); print((v[[8, 9, 10, 26, 27, 28, 44, 45, 46]] * 1e3).round(1).tolist())
    b, bf, _ = m.p['Boot.' + k]; T = Tree(b, bf); s, sf, _ = m.p['Studs.' + k]; sf = np.asarray(sf); o = []
    for j in range(len(s) // 7):
        q = s[j * 7:j * 7 + 7]; mid = np.vstack([(q[:6] * .5 + np.roll(q[:6], 1, 0) * .5), q[:6]]); dd, _, nq, _, nn = T.near(mid); h = ((mid - nq) * nn).sum(1); o.append((j, round(q[:, 2].mean() * 1e3), (h * 1e3).round(1).min(), (h * 1e3).round(1).max(), round(np.linalg.norm(q[0] - q[3]) * 1e3, 1)))
    print(o)
