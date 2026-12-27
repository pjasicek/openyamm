"""Compares the two measures of the left arm in the buckler on the same frames, and checks the depth gauge on a shield pushed 30 mm into the arm on purpose."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; s = (P / 'scripts/clips.py').read_text(); s = s[:s.index("# ---- Standing")].replace('__file__', repr(str(P / 'scripts/clips.py'))); sys.argv = ['x', 'Standing']; exec(s)
import gearlib as GL
d = np.load(P / 'work/clips_body.npz'); j = ix['Buckler']
for c in ('Death', 'Walk2', 'Hit'):
    R, p = d[c + '|R'], d[c + '|p']; X = r.skin(R, p); o = []
    for f in range(len(R)):
        Bv = BUV @ R[f, j].T + p[f, j]; m = X[f][FAL].mean(1); a = inside(Bv, BUF, m, .05)[0]; i = a.argmax(); q = (m[i] - p[f, j]) @ R[f, j]; o.append((round(1e3 * a[i], 1), f, q.round(3).tolist(), NM[int(r.W[FAL[i]].sum(0).argmax())], round(1e3 * float(q[2] - GL.dish(q[:2]) + .006), 1)))
    print(c, *sorted(o, reverse=True)[:5], sep='\n   ')
