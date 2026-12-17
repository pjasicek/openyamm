"""Master clean-up before any Meshy upload (reviewers' notes, 2026-12-11; after rob_archpriest_claude's):
- alpha < 16 -> 0 (every view carries a faint coloured haze out to 300-500 px), alpha >= 240 -> 255, RGB zeroed under
  alpha 0; small components detached from the figure dropped;
- 04_right is drawn ~7 % larger than 00-03: scaled about the feet (bottom centre of the figure) to the median height of
  00-03;
- 00 also gets a geometry copy with alpha < 128 cut (00_three_quarter_geo.png): the soft hair veil (alpha up to ~108)
  between the hair and the right upper arm would become a membrane in Smart Topology.
Usage: clean_masters.py <references_hd dir>  -> writes <dir>/clean/<name>.png and prints stats."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

NAMES = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def clean(im, cut=16):
    a = im[..., 3].astype(np.int32)
    faint = int(((a > 0) & (a < cut)).sum())
    a[a < cut] = 0
    a[a >= 240] = 255
    lab, n = ndi.label(a > 0)
    sizes = ndi.sum(a > 0, lab, range(1, n + 1)) if n else np.array([])
    keep = np.zeros(n + 1, bool)
    if n:
        keep[1:] = sizes >= max(200, 0.002 * sizes.max())
    dropped = int(sizes[~keep[1:]].sum()) if n else 0
    a[~keep[lab]] = 0
    im = im.copy()
    im[..., 3] = a.astype(np.uint8)
    im[a == 0, :3] = 0
    return im, faint, n, int(keep.sum()), dropped


def bbox(im):
    ys, xs = np.nonzero(im[..., 3] > 0)
    return xs.min(), xs.max(), ys.min(), ys.max()


src = Path(sys.argv[1])
out = src / 'clean'
out.mkdir(exist_ok=True)
imgs = {}
for name in NAMES:
    im, faint, n, kept, dropped = clean(np.array(Image.open(src / f'{name}.png').convert('RGBA')))
    imgs[name] = im
    print(name, 'faint px', faint, 'components', n, 'kept', kept, 'dropped px', dropped,
          'opaque', int((im[..., 3] == 255).sum()), 'partial', int(((im[..., 3] > 0) & (im[..., 3] < 255)).sum()))
heights = {k: bbox(v)[3] - bbox(v)[2] for k, v in imgs.items()}
target = float(np.median([heights[k] for k in NAMES[:4]]))
im = imgs['04_right']
x0, x1, y0, y1 = bbox(im)
s = target / heights['04_right']
fx, fy = (x0 + x1) / 2, y1            # about the feet: the bottom centre stays put
H, W = im.shape[:2]
pil = Image.fromarray(im)
# premultiplied resampling so no dark fringe enters the edge
pre = im.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
sc = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8)).transform(
    (W, H), Image.AFFINE, (1 / s, 0, fx - fx / s, 0, 1 / s, fy - fy / s), resample=Image.BICUBIC)
sc = np.asarray(sc).astype(np.float32)
a = sc[..., 3:]
sc[..., :3] = np.where(a > 0, sc[..., :3] * 255 / np.maximum(a, 1), 0)
imgs['04_right'], *_ = clean(np.clip(sc, 0, 255).astype(np.uint8))
print('04_right scaled', round(s, 4), 'about', (round(fx), fy), 'height', heights['04_right'], '->',
      bbox(imgs['04_right'])[3] - bbox(imgs['04_right'])[2], 'target', target)
for name, im in imgs.items():
    Image.fromarray(im).save(out / f'{name}.png')
geo, *_ = clean(imgs['00_three_quarter'], cut=128)
Image.fromarray(geo).save(out / '00_three_quarter_geo.png')
print('HEIGHTS', {k: int(bbox(v)[3] - bbox(v)[2]) for k, v in imgs.items()})
