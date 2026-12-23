"""Trajectory pictures: both palms, one dot per frame, drawn over the figure at the blow. trace.py <clip> <blow s> <out.png> [LR]  (plain Python, after strip.py made the two pictures)"""
import sys, subprocess, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; clip, blow, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; R, p = c[clip + '|R'], c[clip + '|p']; fb = round(blow * 30); H, Wd, cz = 2.6, 2.6, 1.05
im = Image.open(out + '.base.png').convert('RGB'); k = im.size[0] / Wd; d = ImageDraw.Draw(im); col = {'R': ((255, 190, 60), (255, 90, 30)), 'L': ((90, 200, 255), (40, 110, 255))}
for v, az in enumerate((0, 90)):
    r = math.radians(-az); rot = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    for s in (sys.argv[4] if len(sys.argv) > 4 else 'LR'):
        h = N.index(f'B_{s}_Hand'); q = p[:, h] + R[:, h] @ np.array([-.075, 0, .02]); q = q @ rot.T; X = (Wd / 2 + q[:, 0]) * k; Y = (v * H + H / 2 - (q[:, 2] - cz)) * k; pts = list(zip(X, Y)); d.line(pts, fill=col[s][0], width=2)
        for f, (x, y) in enumerate(pts):
            e = 9 if f == fb else 4; d.ellipse((x - e, y - e, x + e, y + e), fill=(255, 40, 40) if f == fb else col[s][0] if f < fb else tuple(int(z * .45) for z in col[s][0]))
            if f % 5 == 0: d.text((x + 6, y - 6), str(f), fill=(255, 255, 255))
    d.text((12, v * H * k + 10), f"{clip} {'front' if v == 0 else 'his left side'}: blue = left palm, orange = right palm; red = blow, frame {fb}; dark = after it", fill=(255, 255, 255))
a, b = im.crop((0, 0, im.size[0], round(H * k))), im.crop((0, round(H * k), im.size[0], round(2 * H * k))); o = Image.new('RGB', (2 * im.size[0], a.size[1])); o.paste(a, (0, 0)); o.paste(b, (im.size[0], 0)); o.save(out)
