"""bob_sheet.py <strip folder> <out.png> <gait>: rows original / installed / candidate, front above and side below; yellow = mean place of the head joint, red dot = the joint."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D, out, g = Path(sys.argv[1]), sys.argv[2], sys.argv[3]; W, H = 260, 400; S = Image.new('RGB', (8 * W, 6 * H), (70, 76, 86)); d = ImageDraw.Draw(S)
for v, view in enumerate(('front', 'side')):
    for r, t in enumerate(('original', 'installed', 'candidate')):
        xy = np.loadtxt(D / f'{g}_{t}_{view}.txt'); y0 = (v * 3 + r) * H; m = xy.mean(0)
        for k in range(8):
            im = Image.open(D / f'{g}_{t}_{view}_{k}.png').convert('RGBA'); S.paste(im, (k * W, y0), im); x = k * W
            if view == 'front': d.line((x + m[0], y0, x + m[0], y0 + 40), fill=(255, 220, 0), width=2)
            d.line((x, y0 + m[1], x + 30, y0 + m[1]), fill=(255, 220, 0), width=2); d.ellipse((x + xy[k, 0] - 4, y0 + xy[k, 1] - 4, x + xy[k, 0] + 4, y0 + xy[k, 1] + 4), fill=(255, 40, 40))
        d.line((0, y0, 8 * W, y0), fill=(20, 20, 20), width=2); d.text((6, y0 + 4), f'{g} {t}, {view}', fill='yellow', font_size=20, stroke_width=2, stroke_fill='black')
S.save(out)
