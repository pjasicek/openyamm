"""spots.py <clip> [from-to] [clips=<npz>]: where and from which sides body or clothes stand out of the cloak (cloak_settle.py's measure, place by place): frame, part, depth, place, directions it is seen from."""
import sys; from pathlib import Path
src = (Path(__file__).with_name('cloak_settle.py')).read_text(); CL = sys.argv[1]; lo, hi = map(int, sys.argv[2].split('-')) if len(sys.argv) > 2 else (0, 999); __file__ = str(Path(__file__).with_name('cloak_settle.py')); sys.argv = ['x', 'check', 'only=' + CL] + sys.argv[3:]
exec(src[:src.index("clips = [k[:-2]")])
DIR = ['front', 'left', 'right', 'back', 'top', 'front-left', 'front-right', 'back-left', 'back-right']; R_, p_ = c[CL + '|R'], c[CL + '|p']
for f in range(max(0, lo), min(len(R_), hi + 1)):
    X = lbs(R_[f], p_[f], V, W); C = X[ck[:nO]]; q, s, i, uv, own = probe(X[use], C); m = s > .001
    if not m.any(): continue
    Q, S_, O_ = q[m], s[m], own[m]; T_ = X[ALLF]; vis = np.stack([cast(Q + d * .0025, np.repeat(d[None], len(Q), 0), T_, 0, 4, 1, .02)[0] < 0 for d in SEE], 1)
    for j in np.flatnonzero(vis.any(1)): print(f, pv[O_[j]], round(S_[j] * 1000, 1), 'mm at', Q[j].round(3).tolist(), [DIR[k] for k in np.flatnonzero(vis[j])])
