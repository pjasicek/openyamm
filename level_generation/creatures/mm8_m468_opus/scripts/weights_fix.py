"""weights_fix.py <in.npz> <out.npz> [left knee, webbing, right knee, each 0..1; used: .5 1 0, the right one opened a gap at the slit (see_through 53 -> 189)]: weights only, vertices, UVs and triangles stay. Cloth behind the knee takes the weights of the skin under it (it went into the leg when the knee folds); the root of the webbing takes those of the vest beside it."""
import sys
from geo import *
import rt
src, dst = sys.argv[1:3]; kk, kw, kr = (float(x) for x in (sys.argv[3:6] or (.5, 1, 0))); z = dict(np.load(src)); r = rt.Rig(Path(src)); PN = [str(x) for x in z['parts']]; F, V, W, pv = z['f'], z['v'].astype(float), z['w'].astype(float).copy(), z['part']; pt = pv[F[:, 0]]; fc = lambda *n: F[np.isin(pt, [PN.index(x) for x in n if x in PN])]
def near_w(f, x): d, i, q, b, n = Tree(V, f).near(x); return d, (W[f[i]] * b[..., None]).sum(1)
tr = np.nonzero(np.isin(pv, [PN.index('Trousers'), PN.index('TrousersIn')]))[0]; wn = W.copy(); arm = W[:, [i for n, i in r.ix.items() if any(q in n for q in ('Arm', 'Hand', 'Finger'))]].sum(1); sk = fc('Skin'); sk = sk[arm[sk].max(1) < .1]
for s in 'LR':
    k = r.ix[f'B_{s}_Calf']; J = z['pos']; kn, hp, an = (J[r.ix[f'B_{s}_{x}']] for x in ('Calf', 'Thigh', 'Foot')); v = V[tr]; side = np.sign(v[:, 0]) == np.sign(kn[0]); t = np.clip((v[:, 2] - an[2]) / (hp[2] - an[2]), 0, 1); ax = an + (hp - an) * t[:, None]; back = ss(-.010, .025, v[:, 1] - ax[:, 1]); band = ss(kn[2] - .22, kn[2] - .15, v[:, 2]) * ss(kn[2] + .20, kn[2] + .12, v[:, 2]); m = back * band * side * (kk if s == 'L' else kr); d, w = near_w(sk, v); wn[tr] = wn[tr] * (1 - m[:, None]) + w * m[:, None]; print(s, 'cloth points moved', int((m > .02).sum()), 'gap mm median', np.median(d[m > .5] * 1e3).round(1) if (m > .5).any() else None)
if kw > 0:
    we = np.nonzero(np.isin(pv, [i for i, x in enumerate(PN) if x.startswith('Web')]))[0]; d, w = near_w(fc('Vest'), V[we]); m = ss(.020, .004, d) * ss(1.44, 1.50, V[we][:, 2]) * kw; wn[we] = wn[we] * (1 - m[:, None]) + w * m[:, None]; print('web points moved', int((m > .02).sum()), 'of', len(we))
top = np.sort(wn, 1)[:, -4][:, None]; wn[wn < top] = 0; wn /= wn.sum(1, keepdims=True); z['w'] = wn.astype(z['w'].dtype); np.savez(dst, **z)
