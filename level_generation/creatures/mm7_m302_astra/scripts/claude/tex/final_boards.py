"""final_boards.py <reviewed.glb>: before (the reviewed candidate) and after for the High findings 1 to 5 -> review/claude/final/high_findings.jpg"""
from texren import *
OLD = sys.argv[1]; N = P / 'ready/mm7_m302.glb'; CL = P / 'ready/mm7_m302_club.glb'; O = P / 'review/claude/final'; a, b = Tex(OLD, 'm302_b1', [(CL, 'Sword')]), Tex(N, 'm302_b1', [(CL, 'Sword')]); s = (330, 330)
def hand(g, c, t, az, el): m = g.at(c, t)['B_L_Hand']; return cam(az, el, m[:3, 3] + m[:3, :3] @ np.array([0, -.06, 0]), .24, 1.)
F = lambda y, H, az, el=4, z=0: (lambda g, c, t: cam(az, el, (0, y, z), H))
L = [('1 Walking', 'Walking', (.15, .22), F(.3, .75, 90)), ('1 Hit', 'Hit', (.2,), F(.3, .75, -60)), ('2 Attack', 'Attack', (.45, .6), F(.85, .85, 40)), ('3 hand', 'Hit', (.2,), lambda g, c, t: hand(g, c, t, 20, 5)), ('3 hand', 'Dead', (0.,), lambda g, c, t: hand(g, c, t, 20, -30)), ('4 Dead', 'Dead', (0.,), F(.25, 1.6, -60, 8)), ('5 Death', 'Death', (.17, .3, .47), F(.7, 2.1, 60))]
rows = [[], []]
for name, c, ts, f in L:
    for t in ts:
        for r, g, w in ((0, a, 'before'), (1, b, 'after')): rows[r].append(label(g.shot(c, t, f(g, c, t), s), f'{name} {t:.2f} {w}'))
sheet([rows[0][:6], rows[1][:6], rows[0][6:], rows[1][6:]], O / 'high_findings.jpg')
