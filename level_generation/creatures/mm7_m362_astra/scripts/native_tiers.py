#!/usr/bin/env python3
"""Nine looks of the native standing frames: map each pixel to its palette-363 index, repaint with palettes 363-371."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

R = Path('/home/pjasicek/github/OpenYAMM')
NAT = R / 'level_generation/creatures/mm7_m362/native'
OUT = R / 'level_generation/creatures/mm7_m362_astra/review/inputs'


def pal(j):
    return np.frombuffer((R / f'assets_dev/worlds/mm7/textures/pal{j}.act').read_bytes()[:768], np.uint8).reshape(256, 3)


base = pal(363).astype(int)
skins = ['aa', 'ab', 'ac', 'ba', 'bb', 'bc', 'ca', 'cb', 'cc']
frames = ['m362sa0', 'm362sa2', 'm362sa4']
cols = []
errs = []
for k, skin in enumerate(skins):
    p = pal(363 + k)
    tiles = []
    for fr in frames:
        im = np.asarray(Image.open(NAT / f'{fr}.png').convert('RGBA'))
        rgb = im[..., :3].reshape(-1, 3).astype(int)
        d = ((rgb[:, None, :] - base[None, :, :]) ** 2).sum(-1)
        idx = d.argmin(1)
        errs.append(np.sqrt(d.min(1))[im[..., 3].reshape(-1) > 0].mean())
        out = p[idx].reshape(im.shape[0], im.shape[1], 3)
        rgba = np.dstack([out, im[..., 3]]).astype(np.uint8)
        t = Image.fromarray(rgba, 'RGBA')
        t = t.resize((t.width * 3, t.height * 3), Image.NEAREST)
        tiles.append(t)
    cols.append((skin, 367 + k, tiles))
w = sum(t.width for t in cols[0][2]) + 20
h = max(t.height for t in cols[0][2]) + 20
sheet = Image.new('RGB', (w * 3, h * 3), (150, 150, 150))
d = ImageDraw.Draw(sheet)
for k, (skin, mid, tiles) in enumerate(cols):
    x0, y0 = (k % 3) * w, (k // 3) * h
    x = x0
    for t in tiles:
        sheet.paste(t, (x, y0 + 20), t)
        x += t.width
    d.text((x0 + 4, y0 + 4), f'm362_{skin}  id {mid}  pal {363 + k}', fill=(0, 0, 0))
sheet.save(OUT / 'native_tiers.png')
print('mean index-fit error', float(np.mean(errs)), sheet.size)
