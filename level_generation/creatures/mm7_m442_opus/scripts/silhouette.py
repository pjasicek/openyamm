"""Silhouette with the sickle at the sizes she has in the game: silhouette.py. Reads work/tmp/sil_<pose>.png and silm_<pose>.png (film.py views and mask),
writes review/round3_silhouette.png: per pose and side clay and black at 200 pixels, black at 96 pixels (true size and doubled); last row the native sprite."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp'; BG = (54, 60, 66); H = 1.72; S = 2.1; names = [('stand', 'Standing'), ('wind', 'wind-up'), ('blow', 'blow'), ('jog', 'run')]
def fig(im, px): k = round(px * S / H); return im.resize((k, k), Image.LANCZOS)
out = Image.new('RGB', (2560, 5 * 275), BG); d = ImageDraw.Draw(out)
for r, (n, l) in enumerate(names):
    q, m = (Image.open(T / f'{k}_{n}.png').convert('RGB') for k in ('sil', 'silm')); w = q.height; x = 0
    for i in range(q.width // w):
        c, b = (z.crop((i * w, 0, i * w + w, w)) for z in (q, m)); s96 = fig(b, 96)
        for im in (fig(c, 200), fig(b, 200), s96, s96.resize((s96.width * 2, s96.height * 2), Image.NEAREST)): out.paste(im, (x, r * 275 + 24)); x += im.width
    d.text((6, r * 275 + 4), l + ': clay 200 px, black 200 px, black 96 px, the same doubled; from the front, three-quarter, right', fill=(255, 255, 255), font_size=15)
nat = Image.open(P / 'work/lead_native.png').convert('RGB'); y = 4 * 275; x = 0; d.text((6, y + 4), 'native sprite at the same sizes', fill=(255, 255, 255), font_size=15)
for a, b in ((0, 215), (600, 806), (1200, 1396)):
    q = nat.crop((a, 0, b, 591)); k = np.asarray(q).astype(int); m = np.abs(k - np.array(q.getpixel((2, 2)))).sum(2) > 24; m = Image.fromarray(np.where(m, 0, 255).astype('u1')).convert('RGB')
    for im, px in ((q, 200), (m, 200), (m, 96)): z = im.resize((round(im.width * px / 590), round(im.height * px / 590)), Image.LANCZOS); out.paste(z, (x + 40, y + 30)); x += z.width + 60
out.save(P / 'review/round3_silhouette.png'); print(out.size)
