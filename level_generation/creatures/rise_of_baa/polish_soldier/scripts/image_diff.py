#!/usr/bin/env python3
"""Which named images differ between two GLBs (bytes, and mean absolute pixel difference when sizes match).
Usage: image_diff.py <a.glb> <b.glb>"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from polish_glb_images import read  # noqa: E402


def images(path):
    doc, blob = read(path)
    out = {}
    for im in doc['images']:
        v = doc['bufferViews'][im['bufferView']]
        off = v.get('byteOffset', 0)
        out[im.get('name')] = bytes(blob[off:off + v['byteLength']])
    return out


a, b = images(sys.argv[1]), images(sys.argv[2])
for name in sorted(set(a) | set(b), key=str):
    if name not in a or name not in b:
        print('%-30s only in %s' % (name, 'a' if name in a else 'b'))
        continue
    if a[name] == b[name]:
        continue
    ia = np.asarray(Image.open(io.BytesIO(a[name])).convert('RGBA')).astype(float)
    ib = np.asarray(Image.open(io.BytesIO(b[name])).convert('RGBA')).astype(float)
    if ia.shape != ib.shape:
        print('%-30s size %s -> %s' % (name, ia.shape, ib.shape))
    else:
        d = np.abs(ia - ib).max(-1)
        print('%-30s mean abs %.2f  changed %.1f %%' % (name, d.mean(), (d > 2).mean() * 100))
