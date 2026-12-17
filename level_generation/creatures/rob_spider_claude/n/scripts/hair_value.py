"""Tier C hair value against Maestro's Black Widow (xm1204): luminance percentiles of the abdomen's opaque pixels in
Maestro's side view (row 3 of review/maestro_spiders_abc.png) and in our viewer shot (shots_<tag>/spider_c/st_l.png),
inside hand-picked boxes; legs are thin and near-black, so the upper percentiles are the hair. Also writes the two
crops side by side to review/hair_value_<tag>.png.   Usage: hair_value.py <tag> [mx0,my0,mx1,my1] [ox0,oy0,ox1,oy1]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = Path(__file__).resolve().parents[1]
tag = sys.argv[1]
mbox = tuple(int(v) for v in (sys.argv[2] if len(sys.argv) > 2 else '712,352,880,505').split(','))
obox = tuple(int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '505,245,700,345').split(','))
LUMA = np.array([0.2126, 0.7152, 0.0722])


def lum(img):
    a = np.asarray(img.convert('RGB')).astype(float) / 255
    return a @ LUMA * 255


m = Image.open(N / 'review/maestro_spiders_abc.png').convert('RGB').crop(mbox)
o = Image.open(N / f'review/shots_{tag}/spider_c/st_l.png').convert('RGB').crop(obox)
for name, img, bg in (('maestro', m, 90.0), ('ours', o, None)):
    v = lum(img)
    if bg is None:                       # viewer background: the shot's corner colour, gradient grey
        a = np.asarray(img).astype(float)
        bgc = np.asarray(Image.open(N / f'review/shots_{tag}/spider_c/st_l.png').convert('RGB')).astype(float)[60:120, 900:1000].reshape(-1, 3).mean(0)
        fg = np.abs(a - bgc).sum(-1) > 18
    else:
        fg = np.abs(v - bg) > 6
    p = np.percentile(v[fg], [10, 25, 50, 75, 90, 97])
    print(f'{name:8s} fg {fg.mean():.2f} lum p10/25/50/75/90/97 {p.round(1).tolist()}')
h = max(m.height, o.height)
sheet = Image.new('RGB', (m.width + o.width + 10, h), (40, 40, 40))
sheet.paste(m, (0, 0)); sheet.paste(o, (m.width + 10, 0))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(N / f'review/hair_value_{tag}.png')
