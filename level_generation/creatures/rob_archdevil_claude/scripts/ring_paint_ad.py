#!/usr/bin/env python3
"""Audit lane F3 (2026-12-12): the forearm chain rings' texels in chain paint only (audit row 2: the rings are painted
white with red-brown blotches, as if skin paint landed on the chain). Inside the ring faces' UV triangles (part 5 of
a f3_dump_mesh.py dump), texels of skin hue (red clearly above green and blue: r > `K` * g and r > 60) are replaced by
the nearest clean chain texel of the same islands (so the chain-link pattern carries on), then softened by a 3x3
mean over the replaced texels only. The region mask needs nothing (the ring texels are no region there).
Usage: ring_paint_ad.py <npz> <in basecolor> <out basecolor> [part]"""
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

K = 1.6
d = np.load(sys.argv[1])
part = int(sys.argv[4]) if len(sys.argv) > 4 else 5
img = Image.open(sys.argv[2]).convert('RGB')
bc = np.asarray(img).astype(np.float32)
h, w = bc.shape[:2]
m = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(m)
uv = d['uv_UVMap']; start, total, fp = d['start'], d['total'], d['f_part']
for i in np.where(fp == part)[0]:
    dr.polygon([(uv[k, 0] * w, (1 - uv[k, 1]) * h) for k in range(start[i], start[i] + total[i])], fill=255)
M = ndimage.binary_dilation(np.asarray(m) > 0, iterations=1)
red = M & (bc[..., 0] > K * bc[..., 1]) & (bc[..., 0] > K * bc[..., 2]) & (bc[..., 0] > 60)
red = ndimage.binary_dilation(red, iterations=1) & M
clean = M & ~red
_, (iy, ix) = ndimage.distance_transform_edt(~clean, return_indices=True)
out = bc.copy()
out[red] = bc[iy[red], ix[red]]
soft = ndimage.uniform_filter(out, size=(3, 3, 1))
out[red] = soft[red]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[3])
print('RINGPAINT texels', int(M.sum()), 'replaced', int(red.sum()), '(%.1f %%)' % (100 * red.sum() / max(M.sum(), 1)),
      'clean mean', bc[clean].mean(0).round().tolist(), 'ring mean after', out[M].mean(0).round().tolist())
