"""Head crops of the rider for the head brief: the body masters' heads and Maestro's stand views 0-4 (x3 nearest).
Writes references_hd/head_inputs/rider_heads_masters.png and rider_heads_maestro.png. Args: none."""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAT = os.path.join(HERE, '..', 'rise_of_baa', 'native', 'xm1075', 'stand')
OUT = os.path.join(HERE, 'references_hd', 'head_inputs')
os.makedirs(OUT, exist_ok=True)


def top_crop(im, frac_w=0.5, h_px=None):
    """Crop around the topmost opaque pixels (the helmet): a box h_px tall centred on the top column."""
    a = np.array(im)[:, :, 3] > 10
    rows = np.where(a.any(1))[0]
    y0 = rows[0]
    cols = np.where(a[y0:y0 + 6].any(0))[0]
    cx = int(cols.mean())
    h = h_px
    return im.crop((max(0, cx - h // 2), max(0, y0 - 10), min(im.width, cx + h // 2), min(im.height, y0 - 10 + h)))


def sheet(tiles, path, bg=(190, 190, 190)):
    H = max(t.height for t in tiles)
    W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
    s = Image.new('RGB', (W, H), bg)
    x = 0
    for t in tiles:
        c = Image.new('RGBA', t.size, bg + (255,))
        c.alpha_composite(t)
        s.paste(c.convert('RGB'), (x, 0))
        x += t.width + 8
    s.save(path)
    print(path, s.size)


mt = []
for n in ('00_three_quarter', '01_front', '02_back', '03_left', '04_right'):
    im = Image.open(os.path.join(HERE, 'references_hd', n + '.png')).convert('RGBA')
    mt.append(top_crop(im, h_px=260))
sheet(mt, os.path.join(OUT, 'rider_heads_masters.png'))

nt = []
for v in range(5):
    im = Image.open(os.path.join(NAT, f'xm1075sa{v}.png')).convert('RGBA')
    c = top_crop(im, h_px=80)
    nt.append(c.resize((c.width * 3, c.height * 3), Image.NEAREST))
sheet(nt, os.path.join(OUT, 'rider_heads_maestro.png'))
