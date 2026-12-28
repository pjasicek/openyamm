"""frame.py <out.png> <scale> <frame> ...: any native frame at an enlargement with a 10 px grid (labels: px from the left, px above the lowest row)."""
import sys, glob
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[4]; D = [R / f'assets_legacy/{x}/assets_dev/engine/sprites' for x in ('sprites_mm8_monsters_20261019', 'sprites_monsters_remaining_20261021')]
def load(n):
    f = next(x for d in D for x in d.iterdir() if x.stem.lower() == n); im = Image.open(f); a = np.array(im); bg = np.bincount(a.ravel()).argmax() if im.mode == 'P' else None; rgb = np.array(im.convert('RGB')); m = a != bg if bg is not None else (np.abs(rgb.astype(int) - rgb[0, 0]).sum(2) > 8); return rgb, m
if __name__ == '__main__':
    out, k = sys.argv[1], int(sys.argv[2]); ims = []
    for n in sys.argv[3:]:
        rgb, m = load(n); y, x = np.nonzero(m); y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1; c = np.where(m[..., None], np.clip((rgb / 255.) ** (1 / 1.4) * 255, 0, 255), 105).astype('u1')[y0:y1, x0:x1]; im = Image.fromarray(c).resize(((x1 - x0) * k, (y1 - y0) * k), 0); d = ImageDraw.Draw(im, 'RGBA')
        for q in range(0, x1 - x0, 10): d.line([(q * k, 0), (q * k, im.height)], fill=(255, 255, 0, 110 if q % 50 == 0 else 45)); d.text((q * k + 1, 1), str(q), fill=(255, 255, 0))
        for q in range(0, y1 - y0, 10): yy = im.height - q * k; d.line([(0, yy), (im.width, yy)], fill=(0, 255, 255, 110 if q % 50 == 0 else 45)); d.text((1, yy - 10), str(q), fill=(0, 255, 255))
        d.text((30, 14), n, fill=(255, 255, 255)); ims.append(im); print(n, x1 - x0, y1 - y0, 'image', rgb.shape, 'x', x0, x1, 'y', y0, y1)
    h = max(i.height for i in ims); o = Image.new('RGB', (sum(i.width for i in ims) + 6 * len(ims), h)); x = 0
    for i in ims: o.paste(i, (x, h - i.height)); x += i.width + 6
    o.save(out); print(o.size)
