"""toes.py [folder with rig.npz and clips.npz]: how far the loaded toe slides against the ground, by the reviewers' measure: the same point of the front of the sole, while it is within 6 mm of the floor. Game millimetres."""
import sys
from geo import *
np.set_printoptions(precision=0, suppress=True, linewidth=200); K = 1.41346857
STR = dict(Walking=2.24, Jog=4.1, Sprint=4.8166)
def load(fx): g = dict(np.load(P / fx / 'rig.npz')); return g, np.load(P / fx / 'clips.npz')
def soles(g, c, clip, s):
    nm = [str(x) for x in g['names']]; pn = [str(x) for x in g['parts']]; W, V = g['w'], g['v']; j = [nm.index(f'B_{s}_Foot'), nm.index(f'B_{s}_Toe0')]; q = np.flatnonzero((g['part'] == pn.index('Sole')) & (W[:, j].sum(1) > .5) & (V[:, 2] < .006)); R, p = c[clip + '|R'], c[clip + '|p']; o = np.zeros((len(R), len(q), 3))
    for k in range(len(R)): o[k] = np.einsum('vj,jab,vb->va', W[q], R[k] @ g['R'].transpose(0, 2, 1), V[q]) + W[q] @ (p[k] - np.einsum('jab,jbc,jc->ja', R[k], g['R'].transpose(0, 2, 1), g['pos']))
    return o, q
def slip(X, stride, near=.006):
    """worst backward and forward way of one front sole point over a stretch of contact"""
    n = len(X) - 1; fr = np.argsort(X[0][:, 1])[:max(4, len(X[0]) // 5)]; Y = np.concatenate([X[:-1], X[:-1]])[:, fr] * K; w = Y[..., 1] - np.arange(2 * n)[:, None] * stride / n; on = Y[..., 2] < near; best = (0, 0, 0, 0)
    for v in range(len(fr)):
        k = 0
        while k < 2 * n:
            if not on[k, v]: k += 1; continue
            e = k
            while e + 1 < 2 * n and on[e + 1, v]: e += 1
            if e > k and k > 0: a = w[k:e + 1, v]; m = a[len(a) // 3]; best = max(best, (round(1e3 * float(np.ptp(a))), k % n, e % n, int(fr[v])))
            k = e + 1
    return best
if __name__ == '__main__':
    g, c = load(sys.argv[1] if len(sys.argv) > 1 else 'work/fixed')
    for clip, st in STR.items():
        for s in 'LR':
            X, q = soles(g, c, clip, s); b = slip(X, st); print(clip, s, 'slides mm', b[0], 'frames', b[1:3], '| speed in the clip', c[clip + '|v'][:1] if clip + '|v' in c else '')
            if len(sys.argv) > 2: k = np.arange(len(X)); n = len(X) - 1; f = X[0][:, 1].argmin(); print('   tip y world', ((X[:, f, 1] * K - k * st / n) * 1e3), '\n   tip z', X[:, f, 2] * K * 1e3, '\n   lowest z', X[..., 2].min(1) * K * 1e3)
