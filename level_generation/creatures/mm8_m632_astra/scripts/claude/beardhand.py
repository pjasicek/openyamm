"""Fidget: how deep the left hand, its bracer and rim stand in the beard and how far off it, frame by frame (mm). bl.sh 6 beardhand.py [clip]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from read import *
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; c = A[0] if A else 'Fidget'; fn = names[F[:, 0]]; T = {k: F[np.isin(fn, k.split())] for k in ('Beard', 'Tip Strand', 'PalmL', 'RimL BracerL StudL')}; ts, world = g.world(c)
def tree(v, f): i, p = np.unique(f, return_inverse=True); return BVHTree.FromPolygons(v[i].tolist(), p.reshape(-1, 3).tolist(), all_triangles=True)
DIR = [np.array(d) / np.linalg.norm(d) for d in ([.31, .17, .94], [-.83, .44, .29], [.21, -.93, -.27])]
def inside(t, p):
    votes = 0
    for d in DIR:
        n, o = 0, np.array(p, float)
        while (h := t.ray_cast(o.tolist(), d.tolist()))[0] is not None: n += 1; o = np.array(h[0]) + d * .02
        votes += n % 2
    return votes >= 2
def deep(t, v, f):
    q = v[np.unique(f)].tolist() + v[f].mean(1).tolist(); return np.array([-d if inside(t, p) else d for p in q for d in [t.find_nearest(p)[3]]])      # inside by counting crossings, not by the nearest normal: that lies at folded locks
for k, f in T.items():
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); print(k, 'open edges', int((np.unique(e, axis=0, return_counts=True)[1] == 1).sum()))
print('t      hand in beard  beard in hand  hand off   rim/bracer in beard  strands in hand')
for i, t in enumerate(ts):
    v = sample(world, i); B = tree(v, T['Beard']); H = tree(v, T['PalmL']); a = deep(B, v, T['PalmL']); b = deep(H, v, T['Beard']); r = deep(B, v, T['RimL BracerL StudL']); s = deep(H, v, T['Tip Strand'])
    if a.min() < 40: print(f'{t:.3f} {max(-a.min(), 0):8.1f} n{(a < -2).sum():4d} {max(-b.min(), 0):8.1f} n{(b < -2).sum():4d} {a.min():8.1f} {max(-r.min(), 0):8.1f} {max(-s.min(), 0):8.1f}')
