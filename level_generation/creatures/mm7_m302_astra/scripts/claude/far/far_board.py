"""far_board.py <glb> <club glb> <out.jpg> [look]: the four levels in the same poses, large and at the size at which the game shows them"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tex')]
from texren import *
A, B, OUT = sys.argv[1:4]; LOOK = sys.argv[4] if len(sys.argv) > 4 else 'm302_b1'; rows = []; POSE = [('Standing', 0, -30, .68, 1.45), ('Standing', 0, 180, .68, 1.45), ('Jog', .17, 40, .68, 1.45), ('Attack', .667, -40, .72, 1.75), ('Hit', .2, 10, .68, 1.45), ('Dead', 0, 50, .15, 1.75)]; px = (330, 118, 62, 38)
for l in range(4):
    g = Tex(A, LOOK, [(B, 'Sword')], level=l); r = []
    for c, t, a, y, h in POSE:
        el = 30 if c == 'Dead' else 6; r.append(label(g.shot(c, t, cam(a, el, (0, y, 0), h), (300, 330)), f'LOD{l} {c} {t}'))
    c, t, a, y, h = POSE[0]; s = px[l]; r.append(g.shot(c, t, cam(a, 6, (0, y, 0), h), (s, s), 4)); rows.append(r)
sheet(rows, OUT)
