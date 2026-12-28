"""game_lum.py: brightness and colour of the large areas in the pictures of game_b.sh, model against original sprite of the middle figures (323, 326, 329), front view; boxes by hand -> prints a table, work/tmp/lum_boxes.jpg shows them"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[3]; F = P / 'work/film'; L = np.array([.2126, .7152, .0722])
B = {'m': dict(cap=(355, 160, 437, 210), beard=(355, 325, 437, 448), sleeve=(505, 325, 540, 385), bracer=(545, 450, 570, 490), hand=(545, 535, 580, 560), trousers=(430, 600, 482, 690), bootfleece=(425, 715, 500, 765), club=(312, 670, 350, 750)),
     's': dict(cap=(405, 90, 432, 135), beard=(355, 222, 445, 370), sleeve=(500, 270, 535, 345), bracer=(552, 415, 578, 460), hand=(545, 475, 580, 515), trousers=(435, 500, 485, 600), bootfleece=(445, 635, 500, 675), club=(320, 580, 372, 640))}      # in the double-size picture of lum_boxes.jpg; lit parts of one material
sheet = []
for sp in ('day', 'dark'):
    T = {}
    for n in (1, 2, 3):
        for w, s in (('m', ''), ('s', 's')):
            im = Image.open(F / f'{sp}{s}{n}/02-2_near.png').convert('RGB'); a = np.asarray(im, 'f4') / 255; lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); d = ImageDraw.Draw(im)
            for q, (x0, y0, x1, y1) in B[w].items():
                b = [600 + x0 // 2, 480 + y0 // 2, 600 + x1 // 2, 480 + y1 // 2]; d.rectangle(b, outline=(255, 0, 255)); v = a[b[1]:b[3], b[0]:b[2]].reshape(-1, 3); T.setdefault(q, {}).setdefault(w, []).append((v @ L).mean()); T[q].setdefault(w + 'c', []).append(v.mean(0))
            if n == 2: sheet.append(im.crop((600, 480, 1020, 900)).resize((840, 840)))
    print(sp, 'mean luma model/sprite, looks 323 326 329, then colour red:green:blue over their sum, model | sprite of 326')
    for q, t in T.items(): c = lambda v: ' '.join(f'{x:.2f}' for x in v / v.sum()); print(f'  {q:10s}', ' '.join(f'{m / max(s, 1e-3):.2f}' for m, s in zip(t['m'], t['s'])), '  ', c(t['mc'][1]), '|', c(t['sc'][1]))
b = Image.new('RGB', (1680, 1680)); [b.paste(im, (840 * (i % 2), 840 * (i // 2))) for i, im in enumerate(sheet)]; b.save(P / 'work/tmp/lum_boxes.jpg', quality=88)
