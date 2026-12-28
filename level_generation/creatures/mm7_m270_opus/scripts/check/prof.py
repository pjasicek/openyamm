import sys; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/work/tmp'); sys.dont_write_bytecode = True
from lab1 import *; from PIL import Image; from scipy.spatial import ConvexHull
Nn = P.parent / 'mm7_m270/native'; px = 1.703 / 199
def nat(n): A = np.array(Image.open(Nn / n).convert('RGBA'))[..., 3] > 0; return A, np.nonzero(A.any(1))[0][-1] + 1
A, ba = nat('m270sa2.png'); F0, bf = nat('m270sa0.png')
def runs(row): return np.nonzero(np.diff(np.r_[0, row.astype(int), 0]))[0].reshape(-1, 2).tolist()
def cut(X, names, z):
    f_ = X[F[np.isin(part[F[:, 0]], [i for i, n in enumerate(PARTS) if n.startswith(names)])]]; q = f_[(f_[..., 2].min(1) < z) & (f_[..., 2].max(1) > z)]; P_ = [np.zeros((0, 3))]
    for a, b in ((0, 1), (1, 2), (2, 0)): d = q[:, b, 2] - q[:, a, 2]; t = (z - q[:, a, 2]) / np.where(np.abs(d) < 1e-9, 1e-9, d); m = (t >= 0) & (t <= 1); P_.append(q[m, a] + (q[m, b] - q[m, a]) * t[m, None])
    return np.concatenate(P_)
def table(X, names=('Skirt', 'Belt', 'Knot', 'Shoe'), ys=range(95, 199, 5)):
    for y in ys:
        c_ = cut(X, names, (199 - y - .5) * px); s = [x for x in runs(A[ba - 199 + y])]; f = runs(F0[bf - 199 + y]); print(y, 'side native', s, 'ours', (c_[:, 1].min() / px).round(1), (c_[:, 1].max() / px).round(1), 'deep', (np.ptp(c_[:, 1]) / px).round(1), '| front native', f, 'ours', (c_[:, 0].min() / px).round(1), (c_[:, 0].max() / px).round(1), 'wide', (np.ptp(c_[:, 0]) / px).round(1))
if __name__ == '__main__':
    X = skin(c['Standing|R'][:1], c['Standing|p'][:1])[0]; table(X); S = X[np.nonzero(part == PARTS.index('Skirt'))[0]].reshape(N, 10, 3)
    for k in range(10): h = ConvexHull(S[:, k, :2]); print('row', k, 'z', S[:, k, 2].mean().round(3), 'hull', round(h.area, 2), 'arc', per(S)[k].round(2), 'rest arc', per(G)[k].round(2))
