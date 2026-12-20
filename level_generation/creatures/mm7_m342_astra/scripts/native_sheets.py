"""Lead: enlarged native sheets of m342 (standing views, actions, nine palette tiers) and the dyed palette indices."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

R = Path('/home/pjasicek/github/OpenYAMM')
NAT = R / 'level_generation/creatures/mm7_m342/native'
OUT = R / 'level_generation/creatures/mm7_m342_astra/review/inputs'
OUT.mkdir(parents=True, exist_ok=True)


def pal(j):
    return np.frombuffer((R / f'assets_dev/worlds/mm7/textures/pal{j}.act').read_bytes()[:768], np.uint8).reshape(256, 3)


def crop_box(names):
    box = None
    for n in names:
        a = np.array(Image.open(NAT / f'{n}.png'))[..., 3]
        ys, xs = np.nonzero(a)
        b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    return box


def sheet(rows, scale, name, bg=(96, 96, 96)):
    flat = [n for r in rows for n in r]
    box = crop_box(flat)
    w, h = (box[2] - box[0]) * scale, (box[3] - box[1]) * scale
    cols = max(len(r) for r in rows)
    im = Image.new('RGB', (cols * (w + 8), len(rows) * (h + 22)), bg)
    d = ImageDraw.Draw(im)
    for i, r in enumerate(rows):
        for k, n in enumerate(r):
            s = Image.open(NAT / f'{n}.png').crop(box).resize((w, h), Image.NEAREST)
            im.paste(s, (k * (w + 8), i * (h + 22) + 20), s)
            d.text((k * (w + 8) + 2, i * (h + 22) + 4), n, fill=(255, 255, 255))
    im.save(OUT / name)
    print(name, im.size)


sheet([[f'm342sa{v}' for v in range(5)]], 4, 'native_standing.png')
sheet([[f'm342f{c}0' for c in 'abcd'] + [f'm342d{c}0' for c in 'abcd'] + ['m342xa0'],
       [f'm342n{c}0' for c in 'abcdef'], [f'm342n{c}2' for c in 'abcdef']], 3, 'native_actions.png')
sheet([[f'm342w{c}0' for c in 'abcdefgh'], [f'm342w{c}2' for c in 'abcdefgh']], 3, 'native_walk.png')

# Tiers: map sprite RGB back to palette-343 indices, then repaint with 343..351.
base = pal(343)
lut = {tuple(c): i for i, c in reversed(list(enumerate(base)))}
dyed = set()
for j in range(344, 352):
    dyed |= set(np.nonzero(np.any(pal(j) != base, axis=1))[0].tolist())
print('indices that differ between tiers:', len(dyed), sorted(dyed))
names = ['m342sa0', 'm342sa2', 'm342sa4']
box = crop_box(names)
scale = 3
w, h = (box[2] - box[0]) * scale, (box[3] - box[1]) * scale
im = Image.new('RGB', (9 * 3 * (w + 4), h + 24), (96, 96, 96))
d = ImageDraw.Draw(im)
miss = 0
for t, j in enumerate(range(343, 352)):
    p = pal(j)
    for k, n in enumerate(names):
        a = np.array(Image.open(NAT / f'{n}.png').convert('RGBA'))
        idx = np.zeros(a.shape[:2], np.int32)
        m = a[..., 3] > 0
        for y, x in zip(*np.nonzero(m)):
            c = tuple(a[y, x, :3])
            if c in lut:
                idx[y, x] = lut[c]
            else:
                miss += 1
        rgb = p[idx]
        o = np.dstack([rgb, a[..., 3]]).astype(np.uint8)
        s = Image.fromarray(o).crop(box).resize((w, h), Image.NEAREST)
        x0 = (t * 3 + k) * (w + 4)
        im.paste(s, (x0, 22), s)
    d.text(((t * 3) * (w + 4) + 2, 4), f'{349 + t} pal{j} m342_{"abc"[t // 3]}{"abc"[t % 3]}', fill=(255, 255, 255))
im.save(OUT / 'native_tiers.png')
print('native_tiers.png', im.size, 'unmapped pixels', miss)
