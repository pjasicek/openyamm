"""Stop A2: game mesh of the hands from the MakeHuman cage of hands.py (its vertices are the first of the detailed surface), reduced in the standing pose; closes the hidden end. Writes work/hands.npz (v f m w b, lv lf lm lw), mm. handlow.py [n=1120]"""
from nb import *
kv = dict(a.split('=') for a in sys.argv[1:] if '=' in a); n = int(kv.get('n', 1160)); d = np.load(W / 'hands_raw.npz'); out = {}
def close(T):
    e = {(int(a), int(b)) for t in T for a, b in zip(t, np.roll(t, -1))}; nx = {b: a for a, b in e if (b, a) not in e}; add = []
    while nx:
        a = next(iter(nx)); lp = [a]; b = nx.pop(a)
        while b != a: lp.append(b); b = nx.pop(b)
        lo, hi = 0, len(lp) - 1                            # zigzag, no needles from one corner
        while hi - lo > 1:
            add.append((lp[lo], lp[lo + 1], lp[hi])); lo += 1
            if hi - lo > 1: add.append((lp[lo], lp[hi - 1], lp[hi])); hi -= 1
        print('closed a loop of', len(lp))
    return np.vstack([T, np.array(add, int).reshape(-1, 3)])
for s in 'RL':
    n0 = int(d[s + '_n0']); X = d[s + '_pose'][:n0]; bk = d[s + '_b'].tolist(); w = d[s + '_w'][:n0]; nail = d[s + '_nail']; tip = sum(w[:, i] for i, k in enumerate(bk) if k.endswith('2')); mid = sum(w[:, i] for i, k in enumerate(bk) if 'Finger' in k or 'Thumb' in k); arm = sum(w[:, i] for i, k in enumerate(bk) if 'Forearm' in k); thu = sum(w[:, i] for i, k in enumerate(bk) if 'Thumb' in k)
    two = np.sort(w, 1)[:, -2]; dn = np.clip(.42 + .28 * (two > .15) * mid + .16 * thu + .10 * mid + .22 * (tip > .6), 0, 1) * (1 - .8 * arm); from scipy.spatial import cKDTree
    tr = cKDTree(X); D = lambda p: dn[tr.query(p)[1]]
    T0, _ = tris(d[s + '_cage']); V0 = X.copy(); bd = defaultdict(int)
    for t in T0:
        for a, b in zip(t, np.roll(t, -1)): bd[min(a, b), max(a, b)] += 1
    rim = sorted({int(i) for k, c in bd.items() if c == 1 for i in k}); keep, T, src = thin(V0, T0, n - len(rim), D); keep = np.asarray(keep); T = np.asarray(T)
    full = T if T.max() >= len(keep) else keep[T]; full = close(full); u = np.unique(full); ix = np.full(n0, -1); ix[u] = np.arange(len(u)); lf = ix[full]; lw = w[u].copy()
    o = np.argsort(-lw, 1); [lw.__setitem__((np.arange(len(lw)), o[:, k]), 0) for k in range(4, lw.shape[1])]; lw /= lw.sum(1, keepdims=True); nl = nail[u][lf].mean(1) > .5
    e = defaultdict(int)
    for t in lf:
        for a, b in zip(t, np.roll(t, -1)): e[min(a, b), max(a, b)] += 1
    assert set(e.values()) == {2}, 'open or doubled edges'
    out |= {s + '_v': d[s + '_v'], s + '_f': tris(d[s + '_f'])[0], s + '_m': d[s + '_m'][tris(d[s + '_f'])[1]], s + '_w': d[s + '_w'], s + '_b': d[s + '_b'], s + '_lv': d[s + '_v'][:n0][u], s + '_lf': lf, s + '_lm': np.where(nl, 'Nail', 'Skin'), s + '_lw': lw, s + '_lp': X[u]}
    print(s, 'game triangles', len(lf), 'vertices', len(u), 'nail faces', nl.sum())
np.savez(W / 'hands.npz', **out)
if '--pic' in sys.argv:
    import shot; shot.COL |= {'Skin': shot.COL['skin'], 'Nail': (.55, .33, .24)}
    V = out['R_lp'] / 1000; c = V[V[:, 2] < V[:, 2].min() + .15].mean(0); shot.save(shot.vcat([shot.hcat([shot.small(shot.view([(V, out['R_lf'], out['R_lm'])], d, center=c + [0, 0, .01], wide=.21, h=1100, flat=fl)) for d in ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (-.5, -.8, .3))]) for fl in (0, 1)]), W / 'tmp/handlow.png')
