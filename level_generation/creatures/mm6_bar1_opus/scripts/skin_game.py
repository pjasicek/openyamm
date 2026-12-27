"""skin_game.py <picture 1600x900 of game_b near>: median skin colour per place and tier in the game (boxes for the standing shot 01-close)."""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB').resize((1600, 900))).astype(float)
B = {'c': dict(face=(310, 505, 345, 530), chest=(312, 556, 346, 580), belly=(308, 624, 346, 640), arm=(262, 590, 276, 615), thigh_r=(290, 700, 320, 765), thigh_l=(345, 700, 372, 765)),
     'b': dict(face=(785, 505, 822, 530), chest=(780, 553, 825, 575), belly=(795, 622, 825, 640), arm=(735, 590, 752, 615), thigh_r=(752, 700, 775, 760), thigh_l=(828, 690, 850, 760)),
     'a': dict(face=(1262, 505, 1296, 530), chest=(1262, 553, 1300, 575), belly=(1255, 622, 1290, 633), arm=(1176, 590, 1192, 612), thigh_r=(1210, 690, 1240, 750), thigh_l=(1300, 690, 1328, 750))}
for t, q in B.items():
    for n, (x0, y0, x1, y1) in q.items():
        p = a[y0:y1, x0:x1].reshape(-1, 3); s = p[(p[:, 0] > p[:, 1] * 1.12) & (p[:, 1] > p[:, 2] * 1.05) & (p[:, 0] < p[:, 1] * 2.0) & (p.sum(1) > 120)]; m = np.median(s, 0)
        print(f'tier {t} {n:8s} rgb {m.round().astype(int)} R/G {m[0] / m[1]:.2f} G/B {m[1] / m[2]:.2f} luma {m @ [.299, .587, .114]:.0f} share {len(s) / len(p):.2f}')
