"""The iron bands of the club, 42 mm wide, made 30 mm (merged_1.md point 15: narrower). Reads work/f/Club_c1b.npz, writes work/c/Club.npz: run again without harm."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[2]; d = dict(np.load(P / 'work/f/Club_c1b.npz')); m = d['mat'].astype(str); k = np.unique(d['f'][m == 'Steel']); v = d['v']
for lo, hi in ((.891, .933), (.743, .785), (.462, .504), (-.169, -.127)): q = k[(v[k, 2] > lo - .003) & (v[k, 2] < hi + .003)]; o = (lo + hi) / 2; v[q, 2] = o + (v[q, 2] - o) * .72; print(len(q), 'band at %.3f now %.0f mm' % (o, np.ptp(v[q, 2]) * 1000))
np.savez(P / 'work/c/Club.npz', **d)
