#!/usr/bin/env python3
"""Lead probe for the 'clay/wax' look: texture statistics of the installed m342 against other installed MM7 humans.

For each GLB: head and body base colour (skin-masked luma contrast and fine detail), roughness (G of the ORM/MR map)
and normal-map strength (mean deviation from flat). Writes crops of the head base colour beside each other.
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path('/home/pjasicek/github/OpenYAMM')
OUT = REPO / 'level_generation/creatures/mm7_m154_opus/work/wax'
OUT.mkdir(exist_ok=True)
MODELS = {
    'm154_new': REPO / 'level_generation/creatures/mm7_m154_opus/export/mm7_m154.glb',
    'm154_old': REPO / 'assets_source/worlds/mm7/models/mm7_m154.glb',
    'm422': REPO / 'assets_source/worlds/mm7/models/mm7_m422.glb',
    'm274': REPO / 'assets_source/worlds/mm7/models/mm7_m274.glb',
    'm352': REPO / 'assets_source/worlds/mm7/models/mm7_m352.glb',
    'm362': REPO / 'assets_source/worlds/mm7/models/mm7_m362.glb',
    'm322': REPO / 'assets_source/worlds/mm7/models/mm7_m322.glb',
}


def images(path):
    b = path.read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n])
    off = 20 + n
    blen = struct.unpack('<I', b[off:off + 4])[0]
    binc = b[off + 8:off + 8 + blen]
    out = {}
    for k, im in enumerate(j.get('images', [])):
        v = j['bufferViews'][im['bufferView']]
        data = binc[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        out[im.get('name') or f'img{k}'] = Image.open(io.BytesIO(data))
    return out


def skin_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (r > 90) & (r > g + 12) & (g > b + 5) & (r - b < 120) & (r < 250)


def stats(name, imgs):
    keys = list(imgs)
    print(f'== {name}: {len(keys)} images; first: {keys[:6]}')
    for key in keys[:6]:
        im = imgs[key]
        a = np.asarray(im.convert('RGB')).astype(np.float32)
        low = 'normal' in key.lower()
        rough = any(t in key.lower() for t in ('orm', 'metal_rough', '_mr', 'roughness'))
        if low:
            dev = np.abs(a[..., :2] - 128).mean()
            print(f'  {key:28s} {im.size} normal mean |xy-128| = {dev:.1f}')
        elif rough:
            print(f'  {key:28s} {im.size} R {a[...,0].mean():.0f} G(rough) {a[...,1].mean():.0f} '
                  f'p10 {np.percentile(a[...,1],10):.0f} B(metal) {a[...,2].mean():.0f}')
        elif 'mask' in key.lower():
            continue
        else:
            m = skin_mask(a)
            if m.sum() < 1000:
                print(f'  {key:28s} {im.size} skin px {m.sum()}')
                continue
            luma = a @ np.array([0.299, 0.587, 0.114], np.float32)
            from PIL import ImageFilter
            blur = np.asarray(Image.fromarray(luma.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(
                np.float32)
            fine = np.abs(luma - blur)[m].mean()
            print(f'  {key:28s} {im.size} skin px {m.sum()}, luma mean {luma[m].mean():.0f}, sd {luma[m].std():.1f}, '
                  f'p5-p95 {np.percentile(luma[m],5):.0f}-{np.percentile(luma[m],95):.0f}, fine detail {fine:.2f}')


for name, path in MODELS.items():
    if not path.exists():
        print('missing', path)
        continue
    imgs = images(path)
    stats(name, imgs)
    for key, im in imgs.items():
        if 'head' in key.lower() and 'basecolor' in key.lower() and 'lod' not in key.lower():
            im.convert('RGB').save(OUT / f'{name}_{key}.png')
        if key in ('m342_tp2_basecolor',):
            im.convert('RGB').save(OUT / f'{name}_{key}.png')
