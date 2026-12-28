"""far_seen.py [levels]: per part of a far level its triangles and how much of it is ever seen (pixels at the level's largest size, mean and most, over 96 pictures of all clips). Parts nobody sees can go. -> work/logs/far_seen_<l>.txt"""
from far_view import *
from multiprocessing import Pool
PX = {1: 550, 2: 220, 3: 88}
JOBS = [(k, f, az, el) for k, fs in (('Standing', (0, 45)), ('Walking', (0, 7, 15, 22)), ('Jog', (2, 5, 9, 13)), ('Attack', (8, 13, 19, 23, 32)), ('Fidget', (40,)), ('Death', (10, 16, 22, 30)), ('Dead', (0,))) for f in fs for az, el in ((0, 5), (75, 15), (150, 0), (200, 30), (285, -10), (330, 45))]
def one(a):
    l, (k, f, az, el) = a; m = level(l, grey=True)[0]; R, p = at(k, float(f)); lab = np.array([str(s) for s in m['lab']]); nm = np.unique(lab); S = 2.05; n = int(round(S * PX[l] / 1.9)); q = pose(m, R, p); c = centre(p, k == 'Dead'); zz = []
    for x in nm: s = lab == x; picture([dict(m, f=m['f'][s], n=m['n'][s], uv=None)], [(q[0], q[1][s])], az, el, c, S, n, 2, z=zz)
    z = np.stack([np.asarray(y).reshape(-1) for y in zz]); w = z.argmin(0); w[z.min(0) > 1e8] = -1; return np.bincount(w[w >= 0], minlength=len(nm)) / 4
if __name__ == '__main__':
    for l in [int(x) for x in sys.argv[1:]] or [1, 2, 3]:
        lab = np.array([str(s) for s in level(l, grey=True)[0]['lab']]); nm = np.unique(lab)
        with Pool(4) as po: r = np.array(po.map(one, [(l, j) for j in JOBS]))
        t = [f'{x:22s} {int((lab == x).sum()):4d} tri  mean {r[:, i].mean():8.1f}  most {r[:, i].max():8.1f}  {JOBS[r[:, i].argmax()]}' for i, x in enumerate(nm)]; (P / f'work/logs/far_seen_{l}.txt').write_text('\n'.join(t)); print('LEVEL', l, len(lab)); print('\n'.join(sorted(t, key=lambda s: float(s.split('mean')[1].split()[0]))[:26]))
