"""Standing sprites (front, half, side, half back, back) of the first look as bitmaps, enlarged without smoothing, with a pixel grid scale: work/repaint/native_big.png and _grid.png"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / 'claude')]
import native
from PIL import Image, ImageDraw
import numpy as np
P = Path(__file__).resolve().parents[2]; O = P / 'work/repaint'; O.mkdir(parents=True, exist_ok=True); K = 7; ims = []
for v in range(5):
    s = native.sprite('sa%d' % v, 0); a = np.asarray(s); print(v, a.shape, a.dtype); ims.append(a)
def big(grid):
    c = []
    for a in ims:
        b = a.astype('u1'); rgb = b[..., :3].copy()
        if b.shape[2] == 4: rgb[b[..., 3] < 128] = (110, 110, 118)
        im = Image.fromarray(rgb).resize((rgb.shape[1] * K, rgb.shape[0] * K), Image.NEAREST)
        if grid:
            d = ImageDraw.Draw(im)
            for x in range(0, rgb.shape[1], 10): d.line([(x * K, 0), (x * K, im.height)], fill=(0, 255, 255) if x % 50 == 0 else (0, 90, 90)); d.text((x * K + 1, 0), str(x), fill=(255, 255, 0))
            for y in range(0, rgb.shape[0], 10): d.line([(0, y * K), (im.width, y * K)], fill=(0, 255, 255) if y % 50 == 0 else (0, 90, 90)); d.text((0, y * K), str(y), fill=(255, 255, 0))
        c.append(im)
    w = Image.new('RGB', (sum(i.width for i in c) + 10 * len(c), max(i.height for i in c)), (110, 110, 118)); x = 0
    for i in c: w.paste(i, (x, w.height - i.height)); x += i.width + 10
    return w
big(False).save(O / 'native_big.png'); big(True).save(O / 'native_grid.png')
