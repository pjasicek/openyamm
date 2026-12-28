"""backs.py <glb> <out.jpg> [clip key az el ...]: every surface seen from behind in red (the game leaves it out: a hole)"""
from ren import *
import ren
fig = Fig(sys.argv[1], club=False); V = [('Standing', 0, 0, -25), ('Standing', 0, 180, 15), ('Standing', 0, 0, 60), ('Standing', 0, 0, -60), ('Fidget', 25, 0, -60), ('Hit', 9, 180, 15), ('Attack', 15, 240, -25), ('Attack', 22, 0, 15), ('Walking', 12, 0, -25), ('Death', 24, 0, -25), ('Hit', 9, 0, -60), ('Attack', 22, 180, -25)]; im = []
for clip, k, az, el in V:
    M = fig.at(clip, k / (48 if clip in ('Walking', 'Jog') else 30)); X, N = fig.pose(M); c = cam(az, el, M['B_Spine2'][:3, 3] + [0, .1, 0], .8); D_ = -c['R'][:, 2]; tri = X[fig.F]; back = (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) @ D_) > 0
    F2 = fig.F.copy(); n = len(X); F2[back] = fig.F[back][:, ::-1] + n; X2 = np.r_[X, X + D_ * .003]; N2 = np.r_[N, N * 0 - D_]; col = np.r_[fig.col, np.tile([1., 0, 0], (n, 1))]; im.append(label(shot(X2, N2, F2, col, c, (480, 480), ss=2), f'{clip} {k} {az}/{el}'))
sheet([im[:4], im[4:8], im[8:]], sys.argv[2])
