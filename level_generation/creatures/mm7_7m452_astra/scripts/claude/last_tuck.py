"""last_tuck.py [rounds]: covered skin that comes out through fur or tunic in any frame of the clips goes back in the rest shape, only as far as it comes out (work/claude/tuck.npz, read by last_shape.py)"""
from last_shape import *
from geo import Tree
from tex.tx import vn
def main(rounds=3):
    f0 = W1 / 'tuck.npz'; tot = None
    for it in range(rounds):
        b = Rig(W1 / 'rig.npz'); cl = clips(W1 / 'clips.npz'); C_ = b.f[np.isin(b.tag, ['Doublet', 'FleeceL', 'FleeceR'])]; sf = b.f[b.tag == 'Skin']; sk = np.unique(sf); n = vn(b.v, sf); T = Tree(b.v, C_)
        tot = np.zeros_like(b.v) if tot is None else tot; near = sk[T.near(b.v[sk], .09)[0] < .085] if False else sk[(b.v[sk][:, 2] > 1.05) & (np.abs(b.v[sk][:, 0]) < .30) & (b.v[sk][:, 2] < 1.47)]
        d, i, _ = T.ray(b.v[near] + n[near] * -.002, n[near], .05); cov = near[np.isfinite(d) & (d < .05) & (i >= 0)]; out = np.zeros(len(cov)); wh = {}
        for c, (r, p) in cl.items():
            if c == 'Dead': continue
            for k in range(0, len(r), 1 if c in ('Attack', 'Jog') else 3):
                V = b.skin(r[k], p[k]); N = vn(V, sf)[cov]; X = V[cov]; T = Tree(V, C_); d, i, _ = T.ray(X + N * .0005, N, .06); hid = np.isfinite(d) & (d < .06) & (i >= 0); e, j, _ = T.ray(X, -N, .022); m = ~hid & np.isfinite(e) & (e < .022) & (j >= 0); q = np.where(m, e + .002, 0); new = q > out; out = np.maximum(out, q); wh[c] = max(wh.get(c, 0), int(m.sum()))
        mv = np.zeros(len(b.v)); mv[cov] = np.minimum(out, .012); E = np.vstack([sf[:, [0, 1]], sf[:, [1, 2]], sf[:, [2, 0]]]); cs = np.zeros(len(b.v), bool); cs[cov] = True
        s = np.zeros(len(b.v)); np.maximum.at(s, E[:, 0], mv[E[:, 1]] * .6); np.maximum.at(s, E[:, 1], mv[E[:, 0]] * .6); mv = np.where(cs, np.maximum(mv, s), mv); tot -= n * mv[:, None]; L = np.linalg.norm(tot, axis=1); tot *= np.minimum(1, .018 / np.maximum(L, 1e-9))[:, None]; print('round', it, 'covered skin points', len(cov), 'come out', int((out > 0).sum()), 'most at once', wh, 'largest mm', (out.max() * 1e3).round(1)); np.savez(f0, d=tot); g = dict(np.load(W1 / 'rig.npz')); np.savez(W1 / 'rig.npz', **{**g, 'v': BASE + tot})
if __name__ == '__main__':
    BASE = np.load(W1 / 'rig.npz')['v']; assert not (W1 / 'tuck.npz').exists() or 'again' in sys.argv, 'run last_shape.py notuck first, then last_tuck.py again'; main()
