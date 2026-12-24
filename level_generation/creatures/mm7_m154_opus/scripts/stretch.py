"""stretch.py [clip...]: the longest edges against the rest pose near shoulders, hips and knees (over 2.5 the weave smears), per part; only edges of 5 mm and more in rest, and every edge that grows by 25 mm."""
import os, sys; os.environ['MIR'] = '0'      # the stored clips belong to the rig as it is
from motion import *
c = np.load(P / 'work/clips.npz'); F = FC; E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1), axis=0); a, b = E.T; d = np.linalg.norm(V[a] - V[b], axis=1); ok = (part[a] == part[b]) & (d > .002) & ~isp('String')[a]; E, a, b, d = E[ok], a[ok], b[ok], d[ok]
for cl in sys.argv[1:] or ['Attack', 'Hit', 'Death', 'Walking', 'Running', 'Fidget']:
    R, p = c[cl + '|R'], c[cl + '|p']; r = np.array([np.linalg.norm(x[a] - x[b], axis=1) for x in (skin(R[f:f + 1], p[f:f + 1])[0] for f in range(len(R)))]); q = r / d; m = q.max(0)
    for n in range(len(PARTS)):
        i = np.nonzero((part[a] == n) & ((d > .005) & (m > 2.2) | (r.max(0) - d > .025) & (m > 2.2)))[0]
        if len(i): j = i[m[i].argmax()]; k = i[(r.max(0) - d)[i].argmax()]; print(f'{cl} {PARTS[n]}: {len(i)} edges over 2.2; worst x{m[j]:.1f} ({d[j] * 1000:.0f} -> {r[:, j].max() * 1000:.0f} mm, frame {q[:, j].argmax()}, rest {V[a[j]].round(2).tolist()}); longest growth {d[k] * 1000:.0f} -> {r[:, k].max() * 1000:.0f} mm')
print('STRETCH done')
