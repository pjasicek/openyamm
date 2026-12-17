import sys
import os
import numpy as np
from PIL import Image
from scipy import ndimage

# usage: masks.py <refs_tier_dir> <outdir> <prefix>
refs, out, prefix = sys.argv[1:4]
for v in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    mp = os.path.join(refs, 'raw', f'conform_codex_mask_{v}.png')
    if not os.path.exists(mp):
        continue
    m = np.array(Image.open(mp).convert('L')) > 127
    im = Image.open(os.path.join(refs, v + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    rgb = np.array(bg.convert('RGB'))
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=6))
    sl = ndimage.find_objects(lab)
    boxes = []
    for s in sl:
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        if (y1 - y0) * (x1 - x0) < 400:
            continue
        boxes.append((x0, y0, x1, y1))
    print(v, 'mask px', int(m.sum()), 'boxes', boxes)
    # plain crops (no tint) around each box, 2x
    tiles = []
    for (x0, y0, x1, y1) in boxes[:6]:
        pad = 40
        c = bg.convert('RGB').crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
        c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        tiles.append(c)
    # tinted overview
    tint = rgb.copy()
    tint[m] = (0.5 * tint[m] + 0.5 * np.array([255, 0, 0])).astype(np.uint8)
    Image.fromarray(tint).save(f'{out}/{prefix}_{v}_maskov.png')
    if tiles:
        W = sum(t.width for t in tiles)
        H = max(t.height for t in tiles)
        sheet = Image.new('RGB', (W, H), (60, 60, 60))
        x = 0
        for t in tiles:
            sheet.paste(t, (x, 0))
            x += t.width
        sheet.save(f'{out}/{prefix}_{v}_maskcrops.png')
