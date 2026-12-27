"""Step 6b: the fist round the spear shaft, solved on the skin of the base mesh in the bind pose of the left hand (the right one is its mirror). The shaft lies in the palm just
under the finger roots, slightly oblique; every finger closes joint by joint until its skin meets the shaft, the thumb closes over the fingers from the other side.
Solved twice: round the scimitar's grip (right) and round a thin stick (the empty left fist). Writes work/grip.npz: rotations of the 15 finger joints relative to the hand (L), shaft point and direction (towards the spear's point: the little finger's side), and the relaxed open hand."""
import sys
import numpy as np
from scipy.optimize import least_squares
import fast

from shapes import *
import weights as rigw
RAD = .0125                                                 # half thickness of the grip under the glove (sword.py)
CONV = {1: -.15, 2: .0, 3: .08, 4: .22}                      # turn of each finger about the palm's normal beyond 'square to the grip'
def setup():
    K = Skin(); N, Pa, H, T, ix, W = rigw.cage_weights(K); sel = (W[:, [i for i, n in enumerate(N) if n.startswith('B_L_Finger') or n == 'B_L_Hand']].sum(1) > .5); f = K.F[sel[K.F].all(1)]; vs = np.unique(f); inv = -np.ones(NB, int); inv[vs] = np.arange(len(vs)); return K, N, ix, H, T, K.B[vs], tris(inv[f]), W[vs]
def frame(H, ix):
    h = lambda n: H[ix['B_L_' + n]]; w = h('Hand'); along = unit(np.mean([h(f'Finger{i}') for i in (1, 2, 3, 4)], 0) - w); ax = h('Finger1') - h('Finger4'); ax = unit(ax - along * (ax @ along)); pn = np.cross(along, ax); pn = pn * np.sign(pn @ (h('Finger02') - w)); return w, along, ax, pn      # wrist, to the knuckles, to the index side, out of the palm
def hand_pose(Rl, N, ix, H, V, W):
    """Skin of the hand with joint turns Rl (name -> 3x3 in bind axes, relative to its parent)."""
    G = {ix['B_L_Hand']: (np.eye(3), np.zeros(3))}
    for f in range(5):
        p = ix['B_L_Hand']
        for k in range(3): n = f'B_L_Finger{f}' + (str(k) if k else ''); j = ix[n]; Rp, tp = G[p]; R = Rp @ Rl.get(n, np.eye(3)); o = Rp @ H[j] + tp; G[j] = (R, o - R @ H[j]); p = j
    o = np.zeros_like(V); s = np.zeros(len(V))
    for j, (R, t) in G.items(): o += W[:, j:j + 1] * (V @ R.T + t); s += W[:, j]
    return o / np.maximum(s, 1e-6)[:, None], G
def solve(RAD=RAD, soft=1., name=None):
    """soft: how much more flesh gives way than on bare skin (glove leather and pads close on the grip, no light between them)."""
    K, N, ix, H, T, V, F, W = setup(); w, al, ax, pn = frame(H, ix); mcp = np.mean([H[ix[f'B_L_Finger{i}']] for i in (1, 2, 3, 4)], 0)
    def mid(j, lo, hi):      # skin round the middle of one finger bone: the webs at the roots would count as contact
        b = T[j] - H[j]; t = (V - H[j]) @ b / (b @ b); return (W[:, j] > .5) & (t > lo) & (t < hi)
    q_ = (V - mcp) @ al; palm = (W[:, ix['B_L_Hand']] > .8) & (q_ > -.042) & (q_ < -.006) & ((V - mcp) @ pn > -.004); best = None      # the palm behind the finger roots; the ball of the thumb gives way
    for obl in (-.05,):
        d = unit(-ax + al * obl)
        for back in (.010, .015, .020):
            # seat: slide the shaft towards the palm until the skin of the palm (or a finger root) touches it, 1 mm into the flesh
            o = mcp - al * back; h = .06; near = lambda h: (np.linalg.norm((V[palm] - o - pn * h) - ((V[palm] - o - pn * h) @ d)[:, None] * d, axis=1) - RAD).min()
            while near(h) > -.0060 * soft and h > 0: h -= .0005
            C = o + pn * h; dist = lambda X, C=C, d=d: np.linalg.norm((X - C) - ((X - C) @ d)[:, None] * d, axis=1) - RAD; Rl = {}; cost = 0; rep = []
            axf = d if np.cross(d, al) @ pn > 0 else -d; perp = unit(np.cross(d, pn)); perp = perp * np.sign(perp @ al); fi = {}
            for f in (1, 2, 3, 4):
                nm = [f'B_L_Finger{f}' + q for q in ('', '1', '2')]; js = [ix[n] for n in nm]; b = H[js[1]] - H[js[0]]; b = unit(b - pn * (b @ pn)); ad = np.arctan2(np.cross(b, perp) @ pn, b @ perp); fi[f] = (nm, rot(pn, ad + CONV[f]), [mid(j, *lim) for j, lim in zip(js, ((.35, .85), (.2, .8), (.2, 1.3)))])      # side by side, not splayed: the tips close up towards the middle finger
            def turn(f, a): nm, A, _ = fi[f]; return {nm[0]: rot(axf, a[0]) @ A, nm[1]: rot(axf, a[1]), nm[2]: rot(axf, a[2])}
            def gaps(f, a):
                D = dist(hand_pose(turn(f, a), N, ix, H, V, W)[0]); al_ = np.minimum(D[W[:, [ix[n] for n in fi[f][0]]].sum(1) > .9] + .002 * soft, 0); return np.r_[[D[q].min() for q in fi[f][2]], -np.sqrt((al_ ** 2).sum()) / 3]      # last one: any skin of the finger deeper than 2 mm in the shaft
            hard = lambda g: np.r_[np.where(g[:3] < 0, 6 / soft ** 2 * g[:3], g[:3]), 6 / soft ** 2 * g[3:]]; lim = ([0, .1, .30], [1.55, 1.75, 1.25])
            c = min((least_squares(lambda a: np.r_[np.concatenate([hard(gaps(f, a)) for f in fi]), (a - [1.1, 1.2, .7]) * .003], x0, bounds=lim, diff_step=.01) for x0 in ([.8, .6, .8], [1.1, 1.2, .6])), key=lambda q: q.cost); cost = 0
            for f in fi:
                s = least_squares(lambda a: np.r_[hard(gaps(f, a)), (a - c.x) * .006], c.x, bounds=lim, diff_step=.01); cost += s.cost; Rl.update(turn(f, s.x)); rep.append((f, np.degrees(s.x).round(0).tolist(), (1000 * gaps(f, s.x)).round(1).tolist()))
            print('oblique', obl, 'back mm', back * 1000, 'out mm', round(h * 1000, 1), 'cost', round(cost * 1e6, 1), flush=True)
            cost += (.024 - back) * 4e-3                    # deep in the palm rather than on the finger roots
            if best is None or cost < best[0]: best = (cost, d, C, dist, Rl, rep)
    _, d, C, dist, Rl, rep = best; [print('finger', *r) for r in rep]
    nm = ['B_L_Finger0', 'B_L_Finger01', 'B_L_Finger02']; js = [ix[n] for n in nm]; me = W[:, js[1:]].sum(1) > .6; X0, _ = hand_pose(Rl, N, ix, H, V, W); oth = W[:, [i for i, n in enumerate(N) if n.startswith('B_L_Finger') and not n.startswith('B_L_Finger0')]].sum(1) > .9; Fo = F[oth[F].all(1)]; tip = W[:, js[2]] > .7; b = unit(H[js[1]] - H[js[0]]); e = unit(np.cross(b, d)); e2 = unit(np.cross(b, e))
    def th(a, full=False):
        R = {nm[0]: rot(e, a[0]) @ rot(e2, a[1]) @ rot(b, a[2]), nm[1]: rot(e, a[3]), nm[2]: rot(e, a[4])}; X, G = hand_pose({**Rl, **R}, N, ix, H, V, W)
        if full: return X, R
        D = dist(X[me]); tp = dist(X[tip]).min(); near = fast.nearest(X[me], X0, Fo, .012)[0]; pen = np.minimum(near, 0); c = X[tip].mean(0); idx = X0[W[:, ix['B_L_Finger12']] > .6].mean(0); idm = X0[W[:, ix['B_L_Finger22']] > .6].mean(0); return np.r_[3 * np.minimum(D, 0), 4 * pen, 2.5 * max(tp - .004, 0), .55 * (c - (idx * .55 + idm * .45) - pn * .006), np.array(a) * .0022]
    best = min((least_squares(th, a0, bounds=([-1.35, -1.35, -.45, .05, .05], [1.35, 1.35, .45, 1.2, 1.2]), diff_step=.01) for a0 in ([.3, .2, .2, .4, .4], [-.3, -.2, -.2, .4, .4], [.3, -.4, .2, .3, .3], [-.3, .4, 0, .3, .3], [.6, .6, .3, .5, .5], [.6, -.1, .3, .7, .7], [-.6, -.6, -.3, .5, .5])), key=lambda s: s.cost); X, R = th(best.x, True); Rl.update(R); print('thumb deg', np.degrees(best.x).round(0), 'gap to shaft mm', round(1000 * dist(X[me]).min(), 1), 'to fingers mm', round(1000 * fast.nearest(X[me], X0, Fo, .02)[0].min(), 1))
    rel = {}
    for f in (1, 2, 3, 4): a = unit(np.cross(al, pn)); a = a if np.cross(a, al) @ pn > 0 else -a; [rel.__setitem__(f'B_L_Finger{f}' + s, rot(a, np.radians(x + 1.5 * f))) for s, x in (('', 12), ('1', 16), ('2', 9))]
    jn = [f'B_L_Finger{f}' + s for f in range(5) for s in ('', '1', '2')]; return dict(joints=np.array(jn), fist=np.array([Rl[n] for n in jn]), loose=np.array([rel.get(n, np.eye(3)) for n in jn]), C=C, d=d, w=w, al=al, ax=ax, pn=pn), V, F, X
if __name__ == '__main__':
    e_, V, F, Xe = solve(.0080, 1.2); g, V, F, X = solve(.0118, 1.6); np.savez(P / 'work/grip.npz', empty=e_['fist'], **g); C, d, al, pn = g['C'], g['d'], g['al'], g['pn']; RAD = .0118; sv, sf = tube(np.array([C - d * .11, C + d * .13]), RAD, 16); sf = tri(sf); A = np.vstack([X, sv]); G = np.vstack([F, sf + len(X)]); c = np.r_[np.tile([.50, .36, .28], (len(F), 1)), np.tile([.25, .21, .09], (len(sf), 1))]; a0 = np.degrees(np.arctan2(pn[0], -pn[1])); c0 = C + al * .01; ce = np.tile([.50, .36, .28], (len(F), 1)); an = ((0, 0), (60, 0), (-60, 0), (180, 0), (0, 60))
    fast.save([[fast.draw(A, G, c, a0 + a, e, c0, .20, 560, 2) for a, e in an], [fast.draw(Xe, F, ce, a0 + a, e, c0, .20, 560, 2) for a, e in an]], P / 'work/clay/grip.png')
