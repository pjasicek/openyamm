from geo import *
S = json.loads((P / 'scripts/face.json').read_text()); k = S['k']; z = lambda py: S['z0'] - (py - 556) * k
A = {n: Mesh.load(P / p).p['Skin'] for n, p in (('old', 'work/tmp/bak1223/head.npz'), ('new', 'work/head.npz'))}; T = {n: Tree(a[0], tri(np.asarray(a[1]))) for n, a in A.items()}
tip = float(json.loads((P / 'work/face_tip.json').read_text())); py = np.arange(350, 446, 5)
for hw in (50, 70, 96, 122, 145):
    print('hw', hw)
    for n in T: y = T[n].ray(np.c_[np.full(len(py), hw * k), np.full(len(py), -.6), z(py)], [0, 1, 0])[0] - .6; print('  ', n, ((y - tip) * 1e3).round(1).tolist())
print(py.tolist())
import hair as HR
L = Mesh.load(P / 'work/low.npz').p['Hair']; n2 = json.loads((P / 'work/hem.json').read_text()); e = L[0][n2:2 * n2]; a = np.degrees(HR.sph(e)[0])
for i in range(n2):
    if 85 < abs(a[i]) < 135: print(i, 'tip' if i % 2 == 0 else 'valley', a[i].round(1), (e[i, 2] * 1e3).round(1))
