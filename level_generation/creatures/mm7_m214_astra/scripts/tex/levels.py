"""levels.py: the far models at the size the game shows them: one row per switch (500, 200, 80 pixels high; the nearer level above, the farther one below) and an enlarged row; measures outline overlap and colour. review/claude/<BOARDS>/levels.jpg"""
from stop_b import *
VW = [('Standing', 0, 0, 'm214_b'), ('Standing', 0, -90, 'm214_a'), ('Standing', 0, 180, 'm214_c'), ('Attack', 13, 160, 'm214_b'), ('Attack', 33, 80, 'm214_a'), ('Attack', 33, -30, 'm214_c'), ('Running', 5, -70, 'm214_b'), ('Death', 19, 30, 'm214_a'), ('Dead', 0, 40, 'm214_b')]
T_ = {}
def tx(look, l): return T_.setdefault((look, l), Tex(GLB, look, level=l))
def pic(l, v, px, ss=3):
    c, k, a, look = v; g = tx(look, l); low = c in ('Death', 'Dead'); H = 2.15; return g.shot(c, k / 30, cam(a, 8, (0, .55 if low else 1.0, 0), H), (round(px * (1.35 if low or c == 'Attack' else .8)), round(px * H / 1.74 * (.6 if 0 else 1))), ss)
rows = []
for i, px in ((1, 500), (2, 200), (3, 80)):
    a, b = [[pic(l, v, px, 2 if px > 300 else 4) for v in VW] for l in (i - 1, i)]
    for v, x, y in zip(VW, a, b): p, q = np.asarray(x, float), np.asarray(y, float); bg = np.array([196, 202, 206.]); A, B = np.abs(p - bg).max(2) > 12, np.abs(q - bg).max(2) > 12; d = np.abs(p - q).max(2)[A | B]; print(f'LOD{i - 1}>{i} at {px:3d}px {v[0]:8s} k{v[1]:2d} {v[2]:4d} outline {(A & B).sum() / (A | B).sum():.3f} colour {(p[A].mean(0) - q[B].mean(0)).round(1)} mean diff {d.mean():.1f}', flush=True)
    for n, r in ((i - 1, a), (i, b)): rows.append([label(im.resize((im.width * 2, im.height * 2), 0) if px == 80 else im, f'LOD{n}') for im in r])
def stack(rs): return rs
sheet(rows[2:], OUT / 'levels.jpg'); sheet(rows[:2], OUT / 'levels_1.jpg')
big = [[label(pic(l, v, 420, 2), f'LOD{l} enlarged') for v in VW[:1] + VW[2:6]] for l in (1, 2, 3)]; sheet(big, OUT / 'levels_big.jpg')
