"""Trunk against the native bitmaps: width from the front (sa0, aa0, wa4, sa4) and depth from the side (aa2, sa2), arms, quiver, pockets and pouch left out. Read off by hand where shadow or an arm
hides an edge; rows are native rows, bottom row 255. trunk.py [rig.npz clips.npz]"""
from view import *
W = {104: (322, 'bust, sa0 101..139'), 116: (297, 'ribs under the bust, sa0 102..137, aa0'), 124: (263, 'hem of the vest, sa0 103..134, aa0 107..137'), 128: (254, 'waist, bare: sa0 103..133, aa0 106..135'), 133: (284, 'trouser edge: sa0 102..135, sa4, wa4'), 142: (318, 'hips: sa0 99..136, aa4'), 148: (330, 'widest hips: sa0 98..137, sa4 120..158')}
S_ = {104: (290, 'bust: sa2, wd2 (aa2, turned in the first frame of the shot: 318)'), 124: (192, 'hem: sa2, aa2 121..143'), 134: (212, 'trouser edge: aa2 116..141'), 148: (250, 'seat: sa2, ab2, ag2, wd2 242..254 (aa2: 276)')}
if __name__ == '__main__':
    a = sys.argv[1:] or [P / 'work/rig.npz', P / 'work/cr/clips.npz']; M = Model(a[0], face=False); c = np.load(a[1]); v, _ = M.pose(c['Standing|R'][0], c['Standing|p'][0]); ok = np.isin(M.p, ['Chest', 'Leg.L', 'Leg.R', 'Neck']); f = M.f[ok[M.f].all(1) & ~np.isin(M.m, ['Tooth', 'Tab', 'Pin', 'Cord'])]; top = v[M.p == 'Head'][:, 2].max(); mm = 1.7476 / 206
    def ext(z, ax):
        t = v[f]; s = []
        for i, j in ((0, 1), (1, 2), (2, 0)): p, q = t[:, i], t[:, j]; k = (p[:, 2] - z) * (q[:, 2] - z) < 0; u = (z - p[k, 2]) / (q[k, 2] - p[k, 2]); s.append(p[k, ax] + u * (q[k, ax] - p[k, ax]))
        s = np.concatenate(s); return 1000 * (s.max() - s.min())
    for nm, T, ax in (('front', W, 0), ('side', S_, 1)):
        for y, (w, t) in T.items(): z = (255.5 - y) * mm; m = np.mean([ext(z + d, ax) for d in (-.008, 0, .008)]); print(f'{nm:5s} row {y} z {z:.3f}: native {w}  model {m:.0f}  {100 * (m / w - 1):+.0f} %   {t}')
