"""Outline of the torso and the legs, bind of round 6 beside the new body: half width and front / back per height (mm)."""
import json; from mh import *; import joints as R
import sys
def cut(v, f, z, side=None):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); a, b = v[e[:, 0]], v[e[:, 1]]; k = (a[:, 2] - z) * (b[:, 2] - z) < 0; a, b = a[k], b[k]; t = ((z - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None]; return a + (b - a) * t
if __name__ == '__main__':
    b = np.load(P / 'work/cr/body.npz' if len(sys.argv) > 1 else P / 'work/cr/fit.npz', allow_pickle=True); V, F = b['V'], tris(b['F']); W, n = b['W'], [str(x) for x in b['names']]; arm = W[:, [i for i, q in enumerate(n) if q.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metac'))]].sum(1) > .5; F = F[~arm[F].any(1)]
    g = R.g0; m = g['mats'][g['mat']]; T = g['f'][np.isin(m, ['Vest', 'Skin', 'Trousers'])]; at = ~((np.abs(g['v'][:, 0]) > .165) & (g['v'][:, 2] > 1.0)); T = T[at[T].all(1)]
    for z in (1.45, 1.40, 1.35, 1.30, 1.25, 1.20, 1.15, 1.10, 1.05, 1.0, .95, .90, .85, .8, .7, .6, .5, .45, .4, .35, .3, .25, .2, .15):
        o = []
        for v, f in ((g['v'], T), (V, F)): p = cut(v, f, z); p = p[p[:, 0] > 0]; p = p[p[:, 0] < .165] if z > 1 else p; o += [p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()] if len(p) else [0] * 4
        print(z, *(int(round(1000 * q)) for q in o))
