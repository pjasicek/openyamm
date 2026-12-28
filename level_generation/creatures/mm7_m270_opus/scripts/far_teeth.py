"""far_teeth.py [levels] : the mouth at the switches: head cut out at the level's largest size, enlarged without smoothing, level above over level below; and the brightness of the teeth (pixels where the teeth of the level above are in front). -> review/far/teeth.png"""
from far_view import *
PX = {1: 550, 2: 220, 3: 88}; V = [('Standing', 0, 0, 0), ('Standing', 0, 40, 0), ('Attack', 8, 15, 5), ('Attack', 13, 30, 5), ('Attack', 19, 10, -10), ('Fidget', 40, 0, 0), ('Death', 14, 0, 10)]
if __name__ == '__main__':
    HB = list(np.load(P / 'work/rig.npz')['names'].astype(str)).index('B_Head'); rows = []
    for l in [int(a) for a in sys.argv[1:]] or [1, 2, 3]:
        up, dn = level(l - 1), level(l); S = .5; n = int(round(S * PX[l] / 1.9)); z = 230 // n; a_, b_ = [], []
        for k, f, az, el in V:
            R, p = at(k, float(f)); c = p[HB] + [0, 0, .07]; (a, _), (b, _) = (picture(m, [pose(x, R, p) for x in m], az, el, c, S, n, 6) for m in (up, dn))
            g = [m for m in level(0, grey=True) if m['w'] is not None]; q = [pose(x, R, p) for x in g]; zz = []
            for w in (True, False):
                ms = []
                for m, o in zip(g, q):
                    t = np.char.startswith(np.array([str(x) for x in m['lab']]), 'Teeth') == w
                    if t.any(): ms.append((dict(m, f=m['f'][t], n=m['n'][t], uv=None), (o[0], o[1][t])))
                picture([a_1 for a_1, _ in ms], [b_1 for _, b_1 in ms], az, el, c, S, n, 6, z=zz)
            d = (np.asarray(zz[0]).reshape(6 * n, 6 * n) < np.asarray(zz[1]).reshape(6 * n, 6 * n)).reshape(n, 6, n, 6).mean((1, 3)); L = [float((enc(np.clip(i, 0, 1)).mean(-1) * d).sum() / max(d.sum(), 1e-6) * 255) for i in (a, b)]; print(f'LOD{l} {k} f{f} teeth {d.sum():.1f} px, brightness above {L[0]:.0f} here {L[1]:.0f}')
            for i, o in ((a, a_), (b, b_)): o.append(np.asarray(Image.fromarray((enc(np.clip(i, 0, 1)) * 255).astype('u1')).resize((230, 230), 0)))
        rows += [np.hstack(a_), np.hstack(b_)]
    Image.fromarray(np.vstack(rows)).save(P / 'review/far/teeth.png')
