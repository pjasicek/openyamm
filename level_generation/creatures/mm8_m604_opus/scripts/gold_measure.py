"""Mean colour of the gold in the game pictures, same pixels in panel 2 and now (warm pixels of panel 2 inside boxes over bands, belt rim and knee guards), and the four-way picture sprite, round 1, panel 2, now: gold_measure.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; L = lambda f: np.asarray(Image.open(P / f).convert('RGB').resize((1600, 900))).astype(float)
SETS = {'day 2 m': [('sprite', 'review/ingame/sprite/01-close.png'), ('round 1', 'review/panel1/game/day_02m.jpg'), ('panel 2', 'review/panel2/game/day_02m.jpg'), ('now', 'review/ingame/panel_day/01-02m.png')],
        'tomb 2 m': [('sprite', 'review/ingame/sprite_dark/01-02m.png'), ('round 1', 'review/panel1/game/tomb_02m.jpg'), ('panel 2', 'review/panel2/game/tomb_02m.jpg'), ('now', 'review/ingame/panel_dark/01-02m.png')]}
def warm(a, s=1.35): r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = (r > s * b) & (g > 1.05 * b) & (r > 70) & (r > g * 1.05) & (r < g * 1.75); return m
# middle figure, boxes on 1600x900: knee guards, upper arm bands and belt rim (x0 x1 y0 y1)
BOX = {'knee': (665, 930, 670, 800), 'bands': (610, 1000, 345, 415), 'belt': (720, 870, 440, 495)}
for k, v in SETS.items():
    A = {n: L(f) for n, f in v}
    for b, (x0, x1, y0, y1) in BOX.items():
        o = []
        for n in A:
            if n == 'sprite': continue
            q = A[n][y0:y1, x0:x1]; m = warm(A['panel 2'][y0:y1, x0:x1] if n in ('panel 2', 'now') else q); c = q[m]; mu = c.mean(0); l = c @ [.2126, .7152, .0722]; br, dk = c[l > np.percentile(l, 90)].mean(0), c[l < np.percentile(l, 15)].mean(0); o.append(f'{n} {mu.astype(int).tolist()} r/b {mu[0] / mu[2]:.2f} luma {l.mean():.0f} light {br.astype(int).tolist()} dark {dk.astype(int).tolist()}')
        print(k, b, ' | '.join(o))
Z = []
for k, v in SETS.items():
    row = []
    for n, f in v:
        im = Image.open(P / f).convert('RGB').resize((1600, 900)); w = (500, 330, 1100, 880) if n != 'sprite' or k.startswith('tomb') else (560, 230, 1000, 633); im = im.crop(w).resize((600, 550), 1); ImageDraw.Draw(im).text((8, 8), f'{n}, {k}', fill=(255, 255, 255)); row.append(im)
    while len(row) < 4: row.insert(0, Image.new('RGB', (600, 550)))
    Z.append(row)
S = Image.new('RGB', (2400, 1100)); [S.paste(im, (600 * i, 550 * j)) for j, r in enumerate(Z) for i, im in enumerate(r)]; (P / 'review/attack_faster').mkdir(exist_ok=True); S.save(P / 'review/gold_four.png'); print(P / 'review/gold_four.png')
