#!/usr/bin/env python3
"""ID-render comparison (scene_render.py RENDER_ID=1: body red, add-ons green): per pose and view, pixels where the
body shows in the reduced set but an add-on covered it before (new poke-through or a hole), and the reverse.
    poke_compare.py <id dir> [out.png]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
d = Path(sys.argv[1])
tot_new = tot_gone = 0
worst = []
for b in sorted(d.glob('p_before_*.id.*.png')):
    a = d / b.name.replace('p_before_', 'p_after_')
    x = np.asarray(Image.open(b).convert('RGB')).astype(int); y = np.asarray(Image.open(a).convert('RGB')).astype(int)
    arm_b = (x[..., 1] > 128) & (x[..., 0] < 128); arm_a = (y[..., 1] > 128) & (y[..., 0] < 128)
    body_b = (x[..., 0] > 128) & (x[..., 1] < 128); body_a = (y[..., 0] > 128) & (y[..., 1] < 128)
    new = int((arm_b & body_a).sum()); gone = int((body_b & arm_a).sum())
    tot_new += new; tot_gone += gone
    worst.append((new, b.name, gone, int(arm_b.sum())))
worst.sort(reverse=True)
print('body now visible where armour was:', tot_new, 'px; armour now where body was:', tot_gone, 'px; over', len(worst), 'views')
for w in worst[:8]:
    print('  ', w[1], 'body newly visible', w[0], 'px, armour gained', w[2], 'px, armour px before', w[3])
if len(sys.argv) > 2:
    n, name, _, _ = worst[0]
    b = d / name; a = d / name.replace('p_before_', 'p_after_')
    x = np.asarray(Image.open(b).convert('RGB')).astype(int); y = np.asarray(Image.open(a).convert('RGB')).astype(int)
    img = np.full(x.shape, 60, np.uint8)
    img[(x[..., 1] > 128) | (y[..., 1] > 128)] = (0, 120, 0)
    img[(x[..., 1] > 128) & (y[..., 0] > 128) & (y[..., 1] < 128)] = (255, 255, 0)
    img[(y[..., 1] > 128) & (x[..., 0] > 128) & (x[..., 1] < 128)] = (0, 200, 255)
    Image.fromarray(img).save(sys.argv[2])
