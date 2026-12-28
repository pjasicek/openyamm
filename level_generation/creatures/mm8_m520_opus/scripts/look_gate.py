"""The head at the look limits of the row (first yaw, second pitch in degrees, look_gate.py yaw,pitch), shared half and half by neck and head as the engine does: look_gate.py -> numbers and review/stopA/7_look_limits.png. How much deeper hair, whiskers and necklace go into body and neck than without the look; stretch of the neck skin."""
import sys
from anim import *
from geo import Mesh, tri, view
import eyeball
GC = np.load(P / 'work/rig_cover.npz', allow_pickle=True); CV, FC = GC['cover_v'], GC['f']; dup = lambda a: np.concatenate([a, a[CV]])      # drawn as exported, with the turned copies
from PIL import Image, ImageDraw
d = np.load(P / 'work/clips.npz'); nk, hd = ix['B_Neck'], ix['B_Head']; HS = kin('B_Head'); NS = kin('B_Neck'); hw = r.W[:, NS].sum(1); SK = F[BASE[F[:, 0]] == 'Skin']; HN = SK[hw[SK].min(1) > .2]; BD = SK[hw[SK].max(1) < .5]
E = np.unique(np.sort(np.concatenate([HN[:, [0, 1]], HN[:, [1, 2]], HN[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(r.V[E[:, 0]] - r.V[E[:, 1]], axis=1); E, L0 = E[L0 > .006], L0[L0 > .006]; HAIRV = np.nonzero(np.isin(BASE, ('Hair', 'Whisker')))[0]; NC_ = np.nonzero(np.isin(BASE, ('NeckCord', 'Disc')))[0]
def look(R, p, yaw, pit):
    R, p = R.copy(), p.copy(); a, b = np.radians(yaw) / 2, np.radians(pit) / 2; q = rz([a])[0] @ rx([b])[0]; R2, p2 = R.copy(), p.copy()
    for j in NS: R2[j] = q @ R[j]; p2[j] = p[nk] + q @ (p[j] - p[nk])
    for j in HS: R2[j] = q @ R2[j]
    c = p2[hd].copy()
    for j in HS: p2[j] = c + q @ (p2[j] - c)
    return R2, p2
def dep(X, q_, f, lim=.08): dd, i, q, _, n = Tree(X, f).near(q_, lim); so = ((q_ - q) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd), 0, dd)
KS = GC['parts'][GC['part'][FC[:, 0]]].astype(str); COL = r.g['col'][r.g['part']]
def pc(p, i, c): c = np.array(c, float); e = KS[i] == 'Eye'; c[e] = eyeball.paint(p[e]); return c
YW, PT = [float(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else (25, 15); rows = []
for c, f in (('Standing', 0), ('Walking', 9), ('Attack', 0)):
    R, p = d[c + '|R'][f], d[c + '|p'][f]; X0 = r.skin(R[None], p[None])[0]; a0 = dep(X0, X0[HAIRV], BD); n0 = dep(X0, X0[NC_], HN); cells = []
    for y, b in ((0, 0), (YW, 0), (-YW, 0), (0, PT), (0, -PT), (YW, PT), (-YW, PT), (YW, -PT), (-YW, -PT)):
        R2, p2 = look(R, p, y, b); X = r.skin(R2[None], p2[None])[0]; print(c, 'yaw', y, 'pitch', b, 'hair deeper in the body mm', round(1e3 * float((dep(X, X[HAIRV], BD) - a0).max()), 1), 'necklace in the neck', round(1e3 * float((dep(X, X[NC_], HN) - n0).max()), 1), 'neck skin stretch', round(float((np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0).max()), 2))
        if c == 'Standing': cells.append([view(dup(X), FC, GC['col'][GC['part']], az, 5, p[hd] + [0, 0, .0], .72, 330, paint=pc, rest=dup(r.V), cull=True) for az in (0, 90, 180)])
    if cells: rows = [np.concatenate([x[k] for x in cells], 1) for k in range(3)]
im = np.concatenate(rows, 0); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1') if im.dtype != np.uint8 else im); [ImageDraw.Draw(im).text((8 + 330 * k, 6), t, fill=(255, 230, 140)) for k, t in enumerate(f'{a:g},{b_:g}' for a, b_ in ((0, 0), (YW, 0), (-YW, 0), (0, PT), (0, -PT), (YW, PT), (-YW, PT), (YW, -PT), (-YW, -PT)))]; im.save(P / 'review/stopA/7_look_limits.png')
