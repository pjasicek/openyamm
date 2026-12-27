"""Picture of the head at the look limits (yaw 40, pitch 15): looks.py <out.png>; rows: standing from the front and the back, walk, attack, fidget."""
import sys; import numpy as np, fast; from pose import Fig; from PIL import Image, ImageDraw
G = Fig(); L = [(0, 0), (40, 0), (-40, 0), (0, 15), (0, -15), (40, 15), (-40, -15)]; rows = []; R = 330
for c, f, az in (('Standing', 0, 0), ('Standing', 0, -90), ('Standing', 0, 160), ('Walking', 21, 160), ('Attack', 18, -40), ('Attack', 18, 160), ('Fidget', 50, 160)):
    row = []
    for lk in L:
        X, F, col, _ = G.at(c, f, lk); at = G.joint(c, 'B_Head')[f] - [0, 0, .06]; im = Image.fromarray((fast.draw(X, F, 1 - (1 - col) ** 1.4, az, 8, at, .85, R) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'{c} f{f} yaw {lk[0]} pitch {lk[1]} (+ = down)', fill=(255, 255, 255)); row.append(np.asarray(im) / 255)
    rows.append(row)
fast.save(rows, sys.argv[1])
