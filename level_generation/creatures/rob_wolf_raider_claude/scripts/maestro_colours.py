"""Maestro's colours for the grade (rise_of_baa/native/xm1075/standing_views.png): median sRGB and linear luminance of
hand-picked boxes (wolf fur, chainmail barding, rider skin, trousers, helmet gold), opaque pixels only.
Writes work/maestro_colours.json and a crop sheet review/maestro_colour_boxes.png."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = Path(__file__).resolve().parents[1]
im = Image.open(N.parents[0] / 'rise_of_baa' / 'native' / 'xm1075' / 'standing_views.png').convert('RGBA')
A = np.asarray(im).astype(float)
BOX = {'fur': [(85, 270, 125, 330), (430, 230, 480, 290), (830, 260, 880, 320)],
       'chainmail': [(360, 170, 400, 215), (650, 220, 700, 250)],
       'skin': [(110, 95, 150, 125), (620, 90, 650, 120)],
       'trousers': [(40, 180, 75, 230), (1250, 180, 1290, 230)],
       'gold': [(105, 10, 135, 30), (80, 65, 100, 80)]}


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


out = {}
sheet = im.copy()
d = ImageDraw.Draw(sheet)
for k, boxes in BOX.items():
    px = []
    for b in boxes:
        x0, y0, x1, y1 = b
        sub = A[y0:y1, x0:x1].reshape(-1, 4)
        px.append(sub[sub[:, 3] > 200, :3])
        d.rectangle(b, outline=(255, 0, 0))
    px = np.vstack(px) / 255
    med = np.median(px, 0)
    lum = lin(px) @ np.array([0.2126, 0.7152, 0.0722])
    out[k] = {'srgb_median': np.round(med * 255).astype(int).tolist(), 'lum_median': round(float(np.median(lum)), 4),
              'n': int(len(px))}
    print(k, out[k])
(N / 'work' / 'maestro_colours.json').write_text(json.dumps(out, indent=1))
sheet.save(N / 'review' / 'maestro_colour_boxes.png')
