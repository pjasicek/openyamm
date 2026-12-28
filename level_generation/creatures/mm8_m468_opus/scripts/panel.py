"""panel.py [clips]: what the first review panel found although every gate was green (LEADG_NOTES.md), measured on this body at every frame: layers coming through each other, start frames, floor and rest on the ground, foot travel. Reads work/frozen rig and clips."""
import sys
from geo import *
import rt
r = rt.Rig(P / __import__('os').environ.get('RIG', 'work/frozen/rig.npz')); C = np.load(P / __import__('os').environ.get('CL', 'work/frozen/clips.npz')); PN = [str(x) for x in r.g['parts']]; F = r.g['f']; pv = r.g['part']; pt = pv[F[:, 0]]; fc = lambda *n: F[np.isin(pt, [i for i, x in enumerate(PN) if x.split('.')[0] in n])]; vs = lambda *n: np.unique(fc(*n)); W_ = lambda *q: r.W[:, [i for n, i in r.ix.items() if any(x in n for x in q)]].sum(1)
key = np.unique(np.round(r.V * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel()
def border(f): e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; _, i, c = np.unique(np.sort(key[e], 1), axis=0, return_index=True, return_counts=True); b = np.zeros(len(r.V), bool); b[np.isin(key, key[e[i[c == 1]]])] = 1; return b
arm = W_('Arm', 'Hand', 'Finger'); SK = fc('Skin'); TR, BE, VE, WE = fc('Trousers'), fc('Belt'), fc('Vest'), fc('Web'); LEGF = SK[arm[SK].max(1) < .2]; TRUNK = LEGF; ARMF = SK[arm[SK].min(1) > .6]
PTS = lambda f: np.vstack([np.c_[np.unique(f)] * [1, 1, 1], f])      # corners and middles, as three indices
place = lambda X, q: X[q].mean(1)
class Lay:
    """points q (index triples) against the layer f: want = +1 the points belong outside it, -1 inside (covered). Only points on that side in the stand count; edges of the layer do not."""
    def __init__(s, name, q, f, want, lim=.03, near=.05): s.n, s.f, s.w, s.lim = name, f, want, lim; s.bd = border(f); d, sg, ok = s.m(X0, q); s.q = q[ok & (sg * want > -.0005) & (d < near)]; s.worst = (0, 0, 0, None)
    def m(s, X, q): t = Tree(X, s.f); x = place(X, q); d, i, p_, b, n = t.near(x); sg = ((x - p_) * n).sum(1); return d, sg, ~s.bd[t.f[i]].any(1) & (np.abs(sg) > .5 * d)
    def run(s, X): d, sg, ok = s.m(X, s.q); bad = ok & (sg * s.w < -.002) & (d < s.lim); return int(bad.sum()), (float(d[bad].max()) * 1e3 if bad.any() else 0.), (place(r.V, s.q[bad])[d[bad].argmax()].round(2).tolist() if bad.any() else None)
S0 = C['Standing|R'][:1], C['Standing|p'][:1]; X0 = r.skin(*S0)[0]; hip = r.V[:, 2]
L = [Lay('trousers over the belt', PTS(TR[hip[TR].mean(1) > .80]), BE, -1), Lay('trunk skin through the vest', PTS(TRUNK[hip[TRUNK].mean(1) > .95]), VE, -1), Lay('arm skin through the sleeve cap', PTS(SK[arm[SK].min(1) > .2]), VE, -1), Lay('vest inside belt', PTS(VE), BE, 1), Lay('vest inside trousers', PTS(VE), TR, 1, near=9), Lay('vest inside arm', PTS(VE), ARMF, 1, near=9), Lay('web inside trunk', PTS(WE), TRUNK, 1, near=9), Lay('web inside vest', PTS(WE), VE, 1, near=9), Lay('web inside trousers', PTS(WE), TR, 1, near=9), Lay('trousers inside leg', PTS(TR), LEGF, 1, lim=.08), Lay('leg through trousers', PTS(LEGF[hip[LEGF].mean(1) < .9]), TR, -1, lim=.08)]
print('points watched', {l.n: len(l.q) for l in L})
for n in sys.argv[1:] or ['Standing', 'Fidget', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Death', 'Dead']:
    R, p = C[n + '|R'], C[n + '|p']; X = r.skin(R, p); w = {l.n: [] for l in L}; sub = range(0, len(X), 6) if n in ('Standing', 'Fidget', 'Dead') else range(len(X))
    for k in sub:
        for l in L: w[l.n].append((*l.run(X[k]), k))
    print(f'== {n} {len(X)} frames | floor: lowest {X[..., 2].min() * 1e3:.0f} mm at frame {int(X[..., 2].min(1).argmin())} | start against the stand {np.linalg.norm(X[0] - X0, axis=1).max() * 1e3:.1f} mm')
    for l in L:
        a = max(w[l.n], key=lambda y: y[1]); b = max(w[l.n], key=lambda y: y[0])
        if a[0]: print(f'   {l.n:32s} most points {b[0]:4d} (frame {b[3]}), frames with any {sum(y[0] > 0 for y in w[l.n])}/{len(w[l.n])}, deepest {a[1]:.0f} mm in frame {a[3]} at {a[2]}')
    if n in ('Walk2', 'Jog', 'Sprint'):
        v = float(C[n + '|v'][0]) / 30 * 100; [print(f'   foot over ground cm per frame {s} {j}:', (-(np.diff(p[:, r.ix[f"B_{s}_{j}"], 1])) * 100 + v).round(0).astype(int).tolist()) for s in 'LR' for j in ('Foot', 'Toe0')]
    if n == 'Dead':
        for s in 'LR':
            for part, q in (('hand', W_(f'B_{s}_Hand', f'B_{s}_Finger') > .5), ('forearm', W_(f'B_{s}_Forearm') > .5), ('upper arm', W_(f'B_{s}_UpperArm') > .5)): z = X[0][q & (pv == PN.index('Skin'))][:, 2]; print(f'   {s} {part:9s} lowest {z.min() * 1e3:.0f} mm, middle {np.median(z) * 1e3:.0f}')
        for q_ in ('Web.L', 'Web.R', 'Vest'): z = X[0][pv == PN.index(q_)][:, 2]; print('  ', q_, 'lowest', round(z.min() * 1e3), 'middle', round(np.median(z) * 1e3), 'highest', round(z.max() * 1e3))
