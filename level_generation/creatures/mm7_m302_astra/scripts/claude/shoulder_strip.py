"""shoulder_strip.py <glb> <out.jpg>: both shoulders in the hardest keys of every clip, clay, 1.1 m high window on the chest"""
from ren import *
fig = Fig(sys.argv[1]); rows = []
for clip, ks in (('Attack', (4, 8, 12, 16, 18, 20, 24, 30)), ('Walking', (0, 12, 24, 36)), ('Jog', (0, 8, 16, 25)), ('Hit', (5, 9)), ('Fidget', (20, 40)), ('Death', (12, 24, 34)), ('Standing', (0,))):
    fps = dict(Walking=48, Jog=48).get(clip, 30)
    for k in ks:
        M = fig.at(clip, k / fps); X, N = fig.pose(M); c = M['B_Spine2'][:3, 3] + [0, .08, 0]; rows.append([label(shot(X, N, fig.F, fig.col, cam(a, e, c, .78, 2.), (330, 330), ss=1), f'{clip} {k} {a}') for a, e in ((0, 5), (-60, 5), (-120, 10), (180, 10), (120, 10), (60, 5))])
n = (len(rows) + 1) // 2; sheet([rows[i] + (rows[i + n] if i + n < len(rows) else []) for i in range(n)], sys.argv[2])
