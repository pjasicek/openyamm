#!/usr/bin/env python3
"""Lead probe for the 'clay/wax' look: texture statistics of the candidate against the installed merchant.

For each GLB: head and body base colour (skin-masked luma contrast and fine detail), roughness (G of the ORM/MR map)
and normal-map strength (mean deviation from flat). Includes local residual measurements on both skin maps.
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path('/home/pjasicek/github/OpenYAMM')
P=Path(__file__).resolve().parents[1]
OUT=P/'review/claude/stopB'
MODELS={'candidate': P/'work/near/mm6_mer1.glb','installed': REPO/'assets_source/worlds/mm6/models/mm6_mer1.glb'}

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
    if name=='candidate':
        from scipy.ndimage import gaussian_filter
        for key in ('Body','Head'):
            cls=np.asarray(Image.open(P/f'work/maps/{key}_material_classes.png'))
            luma=np.asarray(imgs[key+'_basecolor'].convert('L'),dtype='f4')
            detail=np.abs(luma-gaussian_filter(luma,3))
            for k in (64,96):
                def cells(x):return x.reshape(len(x)//k,k,-1,k).mean((1,3))
                end=len(cls)//k*k
                skin=(cls[:end,:end]==1).astype(float)
                filled=cells(skin)
                vals=(cells(detail[:end,:end]*skin)/np.maximum(filled,.01))[filled>.80]
                if len(vals):print(key,k,len(vals),'skin blocks, minimum mean absolute residual',round(vals.min(),2))
