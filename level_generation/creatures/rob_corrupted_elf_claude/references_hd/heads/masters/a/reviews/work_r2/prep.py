import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
import numpy as np

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
NAT = ROOT / 'rise_of_baa/native/xm1049/stand'
PROJ = ROOT / 'rob_corrupted_elf_claude/references_hd/heads'
MAST = PROJ / 'masters/a/head'
BASE = PROJ / 'masters/a/base'
OUT = PROJ / 'masters/a/reviews/work_r2'

# 1. Maestro heads: crop top of each sa frame, upscale x5 on grey
tiles = []
for i in range(5):
    im = Image.open(NAT / f'xm1049sa{i}.png').convert('RGBA')
    a = np.array(im)[:, :, 3]
    ys, xs = np.nonzero(a > 0)
    print('frame', i, im.size, 'bbox', xs.min(), ys.min(), xs.max(), ys.max())
    top = ys.min()
    # head region: top 30% of figure height
    h = int((ys.max() - ys.min()) * 0.30)
    rows = a[top:top + h]
    cols = np.nonzero(rows.max(axis=0) > 0)[0]
    cx = int(np.median(np.nonzero(a[top:top + int(h * 0.3)].max(axis=0) > 0)[0]))
    box = (max(cx - h // 2 - 10, 0), max(top - 5, 0), cx + h // 2 + 10, top + h)
    crop = im.crop(box)
    bg = Image.new('RGBA', crop.size, (128, 128, 128, 255))
    bg.alpha_composite(crop)
    bg = bg.resize((bg.width * 5, bg.height * 5), Image.NEAREST)
    tiles.append(bg)
W = sum(t.width for t in tiles)
H = max(t.height for t in tiles)
sheet = Image.new('RGB', (W, H), (128, 128, 128))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width
sheet.save(OUT / 'maestro_heads_x5.png')

# 2. Overlays master vs base: 50 % blend on grey, and alpha outline diff
views = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for v in views:
    m = Image.open(MAST / f'{v}.png').convert('RGBA')
    b = Image.open(BASE / f'{v}.png').convert('RGBA')
    print(v, 'master', m.size, 'base', b.size)
    grey = Image.new('RGBA', m.size, (128, 128, 128, 255))
    mg = grey.copy(); mg.alpha_composite(m)
    bgi = grey.copy(); bgi.alpha_composite(b)
    Image.blend(mg, bgi, 0.5).convert('RGB').save(OUT / f'blend_{v}.png')
    # side-by-side on grey
    sbs = Image.new('RGB', (m.width * 2, m.height), (128, 128, 128))
    sbs.paste(mg.convert('RGB'), (0, 0)); sbs.paste(bgi.convert('RGB'), (m.width, 0))
    sbs.save(OUT / f'sbs_{v}.png')
    # alpha stats
    ma = np.array(m)[:, :, 3]
    rgb = np.array(m)[:, :, :3]
    print('  alpha hist: 0:', (ma == 0).sum(), '1-15:', ((ma > 0) & (ma < 16)).sum(),
          '16-239:', ((ma >= 16) & (ma < 240)).sum(), '240+:', (ma >= 240).sum())
    print('  rgb under alpha0 max:', rgb[ma == 0].max() if (ma == 0).any() else None)
    ys, xs = np.nonzero(ma > 0)
    print('  bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'edge touch', xs.min() == 0, ys.min() == 0,
          xs.max() == m.width - 1, ys.max() == m.height - 1)
    # edge check: any opaque on border rows
    print('  border opaque px', int((ma[0] > 0).sum() + (ma[-1] > 0).sum() + (ma[:, 0] > 0).sum() + (ma[:, -1] > 0).sum()))
    # white-ish halo: pixels with partial alpha and bright rgb
    part = (ma > 0) & (ma < 200)
    if part.any():
        lum = rgb[part].mean(axis=1)
        print('  partial px', int(part.sum()), 'mean lum', float(lum.mean()), 'bright>200', int((lum > 200).sum()))
