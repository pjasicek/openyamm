"""lod0_cmp.py <a.glb> <b.glb>: LOD0 of both, every second frame of every clip, 8 sides, 2.5 mm a pixel: pixels where the outline or the part in front differs, and how far the surface lies apart (mm)"""
import sys, numpy as np; from pathlib import Path; from multiprocessing import get_context; S_ = Path(__file__).resolve().parent; sys.path[:0] = [str(S_), str(S_.parent)]; import holes as h; from glblib import Glb; h.W = 700; PX = 400
def job(a):
    c, k = a; global G
    if G is None: G = [(g, *h.mesh(g, 'Dwarf')) for g in map(Glb, sys.argv[1:3])]
    P = [g.verts(i, g.pose(g.frame(c, k / 30))[0]) for g, i, _, _ in G]; m = (P[0].min(0) + P[0].max(0)) / 2; r = []
    for az in range(0, 360, 45):
        w = np.radians(az); d = np.array([np.sin(w), 0, np.cos(w)]); u = np.array([d[2], 0, -d[0]]); D = [h.draw(np.stack([(V - m) @ u, (V - m)[:, 1]], 1) * PX + h.W / 2, V @ d, x[3])[0] for V, x in zip(P, G)]; a_, b_ = D[0] > -9, D[1] > -9; e = np.abs(D[0] - D[1])[a_ & b_] * 1000; r.append((a_.sum(), (a_ != b_).sum(), (e > 2).sum(), (e > 5).sum(), (e > 10).sum()))
    return c, np.sum(r, 0)
G = None
if __name__ == '__main__':
    g = Glb(sys.argv[1]); J = [(c['name'], k) for c in g.d['animations'] for k in range(0, round(g.end(c['name']) * 30) + 1, 2)]
    with get_context('fork').Pool(6) as p: R = p.map(job, J, chunksize=4)
    for c in dict.fromkeys(x[0] for x in R): t = np.sum([x[1] for x in R if x[0] == c], 0); print('%-9s outline %.3f %% | depth over 2 mm %.2f %%, 5 mm %.3f %%, 10 mm %.3f %%' % (c, *(100 * t[1:] / t[0])))
