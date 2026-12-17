"""Tier C's neck seam: open boundary loops of part 1 (body) and of part 21 (helm + inner head) near the neck, with the
helm shell's lower rim per azimuth. Args: <npz>"""
import sys
import numpy as np
from collections import defaultdict

d = np.load(sys.argv[1]); co, tri, lab = d['co'], d['tri'], d['lab']
fl = lab[tri[:, 0]]
key = np.sort(tri, 1)
_, first, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
print('faces', len(tri), 'unique', len(first), 'duplicated triples', int((cnt > 1).sum()))
C = np.array([0.0, 0.075])


def loops(part, zmin=0.6):
    m = fl == part
    T = np.unique(np.sort(tri[m], 1), axis=0)
    ec = defaultdict(int)
    for a, b, c in T:
        for e in ((a, b), (b, c), (a, c)):
            ec[e] += 1
    bnd = [e for e, n in ec.items() if n == 1 and co[e[0], 2] > zmin and co[e[1], 2] > zmin]
    adj = defaultdict(list)
    for a, b in bnd:
        adj[a].append(b); adj[b].append(a)
    seen = set(); out = []
    for s in adj:
        if s in seen: continue
        comp = []; st = [s]
        while st:
            v = st.pop()
            if v in seen: continue
            seen.add(v); comp.append(v); st += adj[v]
        out.append(comp)
    return out


for part in (1, 21):
    for comp in sorted(loops(part), key=len, reverse=True)[:6]:
        P = co[comp]
        r = np.linalg.norm(P[:, :2] - C, axis=1)
        print(f'part {part} loop n {len(comp):3d} z {P[:, 2].min():.3f}-{P[:, 2].max():.3f} r {r.min():.3f}-{r.max():.3f}'
              f' x {P[:, 0].min():.3f}..{P[:, 0].max():.3f} y {P[:, 1].min():.3f}..{P[:, 1].max():.3f}')
hv = co[np.unique(tri[fl == 21])]
r = np.linalg.norm(hv[:, :2] - C, axis=1); az = np.degrees(np.arctan2(hv[:, 0], hv[:, 1] - C[1]))
print('helm shell (r > 0.085) lowest z by azimuth (0 = back +Y, 180 = front):')
for a0 in range(-180, 180, 20):
    s = (az >= a0) & (az < a0 + 20) & (r > 0.085)
    t = (az >= a0) & (az < a0 + 20) & (r <= 0.085)
    print(f'  az {a0:4d}: shell zmin {hv[s, 2].min() if s.any() else np.nan:.3f}  inner zmin '
          f'{hv[t, 2].min() if t.any() else np.nan:.3f} inner r at z<0.79 '
          f'{np.median(r[t & (hv[:, 2] < 0.79)]) if (t & (hv[:, 2] < 0.79)).any() else np.nan:.3f}')
