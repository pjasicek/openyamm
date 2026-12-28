"""slide_where.py: Walking and Attack, right boot: per frame how many sole points are down, their fastest step (mm) and where on the boot it is (y from the heel, m)."""
from motion import *
c = np.load(P / 'work/clips.npz'); pn = np.array(PARTS)[part]
for name, stride in (('Walking', 1.5), ('Attack', 0)):
    A = skin(c[name + '|R'], c[name + '|p']); n = len(A); m = pn == 'Boot.R'; V = A[:, m].copy(); V[..., 1] -= stride * (np.arange(n) / (n - 1))[:, None]; rest = np.load(P / 'work/rig.npz', allow_pickle=True)
    for f in range(n - 1):
        on = (V[f, :, 2] < .006) & (V[f + 1, :, 2] < .006)
        if on.any():
            d = (V[f + 1] - V[f])[:, :2]; q = np.linalg.norm(d, axis=1) * on; k = q.argmax()
            if q[k] > .0008: print(name, f, 'points', int(on.sum()), 'step mm', round(q[k] * 1000, 1), 'dir', (d[k] * 1000).round(1), 'z mm', (V[f:f + 2, k, 2] * 1000).round(1), 'median step', round(float(np.median(q[on])) * 1000, 1))
