"""Outfit choice sheet for one man: MM6 doll | MMerge doll now | variants 1-4 fitted onto the MMerge outline.

usage: python men_mm6/outfit_sheet.py <letter> <out.png>
Each variant is the Qwen painting bent onto the pose-A mask and cut to it, on a dark backdrop as in the game; face,
hands and feet were kept rigid in the fit, and hands and feet show their own painted shape (free_v_s<seed>.png), not
the MMerge mask's (they are fitted to it later without bending).
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

m, out = sys.argv[1], sys.argv[2]
W = Path(f'work/men_mm6/male{m}')
H = 1150
BACK = (52, 48, 44)
try:
    FONT = ImageFont.truetype('arial.ttf', 30)
except OSError:
    FONT = ImageFont.load_default()


def on_back(rgb, alpha):
    a = (alpha.astype(float) / 255)[..., None]
    pic = (rgb.astype(float) * a + np.array(BACK) * (1 - a)).astype(np.uint8)
    im = Image.fromarray(pic)
    ys, xs = np.nonzero(alpha > 8)
    return im.crop((xs.min() - 20, ys.min() - 20, xs.max() + 21, ys.max() + 21))


PARTS = json.load(open('work/men_mm6/parts_rigid.json'))[m]


def fitted(path, free=None):
    rgb = np.asarray(Image.open(path).convert('RGB'))
    mask = np.asarray(Image.open(W / 'poses' / 'maskP_A.png').convert('L')).astype(float)
    # 1 px in (the fit's grey rim), then the mask's x2 stairs softened, as soft_edge.py smooths them later
    mask = ndimage.gaussian_filter(ndimage.binary_erosion(mask > 127, iterations=2) * 255.0, 2.0)
    if free is not None:
        f = np.asarray(Image.open(free).convert('RGBA')).astype(float)
        own = f[..., 3]  # fit_warp --no-shadow has dropped Qwen's floor from it
        near = ndimage.binary_dilation(mask > 127, iterations=8)
        yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
        share = np.zeros_like(mask)
        for k, (x, y, rx, ry) in enumerate(PARTS):
            away = np.hypot((xx - x) / (rx * 1.1), (yy - y) / (ry * 1.1))
            zone = np.clip((1.3 - away) / 0.3, 0, 1)
            if k >= 2:  # a foot: the floor's last specks lie just outside the outline
                own = np.where(zone > 0, own * near, own)
            share = np.maximum(share, zone)
        mask = mask * (1 - share) + own * share
        w = (share * own / 255)[..., None]
        rgb = (rgb * (1 - w) + f[..., :3] * w).astype(np.uint8)
    return on_back(rgb, mask.clip(0, 255).astype(np.uint8))


def mm6():
    rgb = np.asarray(Image.open(f'work/mm6_orig/ml{m}bod.png').convert('RGB')).astype(int)
    key = rgb[0, 0]
    alpha = np.where(np.abs(rgb - key).max(2) < 40, 0, 255).astype(np.uint8)
    rgb, alpha = np.pad(rgb, ((30, 30), (30, 30), (0, 0))), np.pad(alpha, 30)
    im = on_back(rgb.astype(np.uint8), alpha)
    return im.resize((im.width * 6, im.height * 6), Image.NEAREST)


tiles = [('MM6 original', mm6()), ('MMerge (jetzt)', fitted(W / 'poses' / 'inP_A.png'))]
for s in (1, 2, 3, 4):
    p = W / f'fitA_v_s{s}.png'
    if p.exists():
        ref = 'ganze MM6-Puppe' if s <= 2 else 'MM6-Oberkörper'
        tiles.append((f'Variante {s}  ({ref})', fitted(p, W / f'free_v_s{s}.png')))
scaled = []
for label, im in tiles:
    im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
    scaled.append((label, im))
sheet = Image.new('RGB', (sum(im.width for _, im in scaled) + 20 * (len(scaled) + 1), H + 90), (18, 18, 18))
d = ImageDraw.Draw(sheet)
x = 20
for label, im in scaled:
    sheet.paste(im, (x, 70))
    d.text((x, 20), label, fill=(230, 200, 60), font=FONT)
    x += im.width + 20
sheet.save(out)
print(out, sheet.size)
