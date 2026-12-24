"""The five installed attachments and how they sit on the installed model: see_props.py -> review/inputs/props.png"""
from geo import *
from glb import *
def facecol(g, f, u):
    t = g.tex(); h, w = t.shape[:2]; c = u[f].mean(1); return t[(c[:, 1] * h).astype(int) % h, (c[:, 0] * w).astype(int) % w]
(P / 'review/inputs').mkdir(exist_ok=True); cells = []
for n, sz in (('mm8_m416_crossbow', .66), ('mm8_m416_quiver', .6)):
    g = Glb(A_ / (n + '.glb')); v, f, u, _, _ = g.mesh(); v = v @ UP.T; c = facecol(g, f, u); m = (v.min(0) + v.max(0)) / 2; print(n, v.min(0).round(3), v.max(0).round(3))
    for az, el in ((0, 0), (90, 0), (180, 0), (0, 89)): cells.append(view(v, f, c * 1.6, az, el, m, sz, 700))
b = Glb(A_ / 'mm8_m416.glb'); 
for tm in (0., ):
    _, t, q, s = b.clip('Standing', times=[tm]); W = b.world(t, q, s)[0]; v, f = b.skin(W); u = b.mesh()[2]; V, F, C = [v], [f], [facecol(b, f, u)]; o = len(v)
    for n, a in (('Crossbow', 'crossbow'), ('Bolt', 'bolt'), ('Quiver', 'quiver'), ('StringL', 'string_l'), ('StringR', 'string_r')):
        g = Glb(A_ / f'mm8_m416_{a}.glb'); pv, pf, pu, _, _ = g.mesh(); M = W[b.ix[n]]; pv = (np.c_[pv, np.ones(len(pv))] @ M.T)[:, :3] @ UP.T; V.append(pv); F.append(pf + o); C.append(facecol(g, pf, pu)); o += len(pv); print(n, 'scale', np.linalg.norm(M[:3, :3], axis=0).round(3), 'parent', b.name[b.par[b.ix[n]]])
    V, F, C = np.vstack(V), np.vstack(F), np.vstack(C)
    for az in (0, 90, 180, -90): cells.append(view(V, F, C * 1.4, az, 0, (0, 0, .95), 2.1, 700))
sheet(cells, 4, P / 'review/inputs/props.png')
