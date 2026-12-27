"""The blow as the victim sees it: perspective picture from 1.75 m height, 2.2 m in front. victim.py <out.png> f1,f2,..."""
import sys; import numpy as np, fast; from pose import Fig; from PIL import Image, ImageDraw
G = Fig(); row, r2 = [], []
for f in [int(x) for x in sys.argv[2].split(',')]:
    X, F, c, _ = G.at('Attack', f); el = np.degrees(np.arctan2(1.75 - 1.25, 2.2)); at = [0, 0, 1.25]; im = Image.fromarray((fast.draw(X, F, 1 - (1 - c) ** 1.4, 0, el, at, 2.3, 520, persp=2.26) * 255).astype('u1')); ImageDraw.Draw(im).text((6, 4), f'Attack f{f} {f / 30:.2f} s, seen by the victim (eye 1.75 m, 2.2 m away)', fill=(255, 255, 255)); row.append(np.asarray(im) / 255)
fast.save([row[:4], row[4:]], sys.argv[1])
