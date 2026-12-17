"""Succubus master clean-up before the Meshy retexture (the witch's upload mesh, posed like the witch's clean masters):
- alpha < 16 -> 0, >= 240 -> 255, RGB zeroed under alpha 0, detached specks dropped (clean() of the witch's
  clean_masters.py, copied here);
- each view fitted onto the witch's clean master of the same view (rob_witch_claude/references_hd/clean/, 04 already
  rescaled there): scale s and shift (dx, dy) about the feet, searched to the best IoU of the two alphas over the rows
  below the witch's head top + 8 % of her height (the horns and the hair top left out), then resampled premultiplied.
Usage: clean_masters_su.py  -> writes references_hd/clean/<name>.png, review/clean_fit.png and prints the fit."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parents[1]
WITCH = HERE.parent / 'rob_witch_claude' / 'references_hd' / 'clean'
SRC = HERE / 'references_hd'
NAMES = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def clean(im, cut=16):
    a = im[..., 3].astype(np.int32)
    a[a < cut] = 0
    a[a >= 240] = 255
    lab, n = ndi.label(a > 0)
    if n:
        sizes = ndi.sum(a > 0, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool); keep[1:] = sizes >= max(200, 0.002 * sizes.max())
        a[~keep[lab]] = 0
    im = im.copy(); im[..., 3] = a.astype(np.uint8); im[a == 0, :3] = 0
    return im


def transform(im, s, fx, fy, dx, dy):
    H, W = im.shape[:2]
    pre = im.astype(np.float32); pre[..., :3] *= pre[..., 3:] / 255
    # output (x, y) samples input ((x - dx - fx) / s + fx, (y - dy - fy) / s + fy)
    sc = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8)).transform(
        (W, H), Image.AFFINE, (1 / s, 0, fx - (fx + dx) / s, 0, 1 / s, fy - (fy + dy) / s), resample=Image.BICUBIC)
    sc = np.asarray(sc).astype(np.float32); a = sc[..., 3:]
    sc[..., :3] = np.where(a > 0, sc[..., :3] * 255 / np.maximum(a, 1), 0)
    return np.clip(sc, 0, 255).astype(np.uint8)


def mask_at(m, s, fx, fy, dx, dy, step):
    """alpha mask m (bool) resampled by the same transform, on a grid every `step` px (nearest)"""
    H, W = m.shape
    ys, xs = np.mgrid[0:H:step, 0:W:step]
    sx = np.round((xs - dx - fx) / s + fx).astype(int); sy = np.round((ys - dy - fy) / s + fy).astype(int)
    ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
    out = np.zeros(xs.shape, bool); out[ok] = m[sy[ok], sx[ok]]
    return out


def fit(su, wi):
    ws = wi[..., 3] > 127
    ys, xs = np.nonzero(ws); top, bot = ys.min(), ys.max()
    rows = (np.arange(ws.shape[0]) > top + 0.08 * (bot - top))[:, None]
    sa = su[..., 3] > 127
    sy, sx = np.nonzero(sa); fx, fy = (sx.min() + sx.max()) / 2, sy.max()

    def iou(s, dx, dy, step):
        t = mask_at(sa, s, fx, fy, dx, dy, step); w = (ws & rows)[::step, ::step]; t = t & rows[::step]
        return (t & w).sum() / max((t | w).sum(), 1)
    best = max(((iou(s, dx, dy, 4), (s, dx, dy)) for s in np.arange(0.88, 1.081, 0.01)
                for dx in range(-24, 25, 4) for dy in range(-24, 25, 4)), key=lambda r: r[0])
    s0, dx0, dy0 = best[1]
    best = max(((iou(s, dx, dy, 1), (s, dx, dy)) for s in np.arange(s0 - 0.008, s0 + 0.0081, 0.002)
                for dx in range(dx0 - 3, dx0 + 4) for dy in range(dy0 - 3, dy0 + 4)), key=lambda r: r[0])
    return best, (fx, fy)


out = SRC / 'clean'; out.mkdir(exist_ok=True)
sheet = []
for name in NAMES:
    su = clean(np.array(Image.open(SRC / f'{name}.png').convert('RGBA')))
    wi = np.array(Image.open(WITCH / f'{name}.png').convert('RGBA'))
    if su.shape != wi.shape:
        raise SystemExit(f'{name}: size {su.shape} vs witch {wi.shape}')
    (iou, (s, dx, dy)), (fx, fy) = fit(su, wi)
    res = clean(transform(su, s, fx, fy, dx, dy))
    Image.fromarray(res).save(out / f'{name}.png')
    print('FIT', name, 'scale', round(float(s), 4), 'shift', (int(dx), int(dy)), 'IoU below the head top', round(float(iou), 3))
    ov = np.zeros(res.shape[:2] + (3,), np.uint8) + 60
    ov[..., 0] = np.where(res[..., 3] > 127, 230, 60); ov[..., 1] = np.where(wi[..., 3] > 127, 200, 60)
    sheet.append(Image.fromarray(ov).resize((256, 384)))
o = Image.new('RGB', (256 * 5, 384))
for k, im in enumerate(sheet): o.paste(im, (256 * k, 0))
o.save(HERE / 'review' / 'clean_fit.png'); print('SHEET', HERE / 'review' / 'clean_fit.png')
