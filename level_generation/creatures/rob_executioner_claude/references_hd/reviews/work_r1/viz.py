"""Make review images. Usage:
  viz.py comp <out.png> <png>...          composite on grey + alpha-boost row (alpha>0 white, holes red)
  viz.py overlay <out.png> <base.png> <new.png>   outline overlay: base only red, new only green, both grey
  viz.py crop <out.png> <png> x0 y0 x1 y1 [scale] [bg]
"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


def load(p):
    return Image.open(p).convert('RGBA')


def on_bg(im, col):
    bg = Image.new('RGBA', im.size, col)
    bg.alpha_composite(im)
    return bg.convert('RGB')


def comp(out, paths):
    tiles = []
    for p in paths:
        im = load(p)
        a = np.asarray(im)[..., 3]
        g = on_bg(im, (128, 128, 128, 255))
        boost = np.zeros(a.shape + (3,), np.uint8)
        boost[a > 0] = (90, 90, 255)
        boost[a > 16] = (255, 255, 255)
        body = ndimage.binary_fill_holes(a > 128)
        core = ndimage.binary_erosion(body, iterations=4)
        boost[core & (a < 200)] = (255, 0, 0)
        tiles.append((g, Image.fromarray(boost)))
    w, h = tiles[0][0].size
    s = 0.4
    tw, th = int(w * s), int(h * s)
    sheet = Image.new('RGB', (tw * len(tiles), th * 2), (0, 0, 0))
    for i, (g, b) in enumerate(tiles):
        sheet.paste(g.resize((tw, th)), (i * tw, 0))
        sheet.paste(b.resize((tw, th), Image.NEAREST), (i * tw, th))
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        d.text((i * tw + 4, 4), p.split('/')[-1], fill=(255, 255, 0))
    sheet.save(out)


def overlay(out, base, new):
    a = np.asarray(load(base))[..., 3] > 128
    b = np.asarray(load(new))[..., 3] > 128
    img = np.zeros(a.shape + (3,), np.uint8)
    img[a & b] = (110, 110, 110)
    img[a & ~b] = (255, 40, 40)
    img[~a & b] = (40, 255, 40)
    iou = (a & b).sum() / max(1, (a | b).sum())
    dist_out = ndimage.distance_transform_edt(~a)
    over = dist_out[b & ~a]
    print(out.split('/')[-1], 'iou', round(float(iou), 4), 'new-outside-base px', int((b & ~a).sum()),
          'max dist', round(float(over.max()) if over.size else 0, 1),
          'p95 dist', round(float(np.percentile(over, 95)) if over.size else 0, 1),
          'base-not-covered px', int((a & ~b).sum()))
    Image.fromarray(img).save(out)


def crop(out, p, x0, y0, x1, y1, scale=1.0, bg=(128, 128, 128, 255)):
    im = load(p).crop((x0, y0, x1, y1))
    g = on_bg(im, bg)
    if scale != 1.0:
        g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    g.save(out)


cmd = sys.argv[1]
if cmd == 'comp':
    comp(sys.argv[2], sys.argv[3:])
elif cmd == 'overlay':
    overlay(sys.argv[2], sys.argv[3], sys.argv[4])
elif cmd == 'crop':
    args = [int(v) for v in sys.argv[4:8]]
    sc = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
    bg = tuple(int(v) for v in sys.argv[9].split(',')) + (255,) if len(sys.argv) > 9 else (128, 128, 128, 255)
    crop(sys.argv[2], sys.argv[3], *args, sc, bg)
