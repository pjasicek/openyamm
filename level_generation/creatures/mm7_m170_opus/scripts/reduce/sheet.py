#!/usr/bin/env python3
"""sheet.py <film folder> <out.png> <build>,<build>[,...] [--zoom 3] [--poses a,b] [--bare] [--one] [--cols 1]: per pose the builds beside each other, at the shown size, then enlarged (Lanczos off: plain pixels)."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
p = argparse.ArgumentParser(); p.add_argument('film', type=Path); p.add_argument('out'); p.add_argument('builds'); p.add_argument('--zoom', type=int, default=3); p.add_argument('--poses'); p.add_argument('--bare', action='store_true'); p.add_argument('--zoomonly', action='store_true'); p.add_argument('--views'); p.add_argument('--labels'); p.add_argument('--cols', type=int, default=1); a = p.parse_args()
S = json.loads((a.film / 'shots.json').read_text()); B = a.builds.split(','); lab = a.labels.split(',') if a.labels else B; font = ImageFont.load_default(16)
get = lambda b, k, bare: Image.open(a.film / next(s['file'] for s in S if s['build'] == b and (s['pose'], s['tier'], s['view']) == k and s['bare'] == bare)).convert('RGB')
keys = [k for k in dict.fromkeys((s['pose'], s['tier'], s['view']) for s in S) if (not a.poses or k[0] in a.poses.split(',')) and (not a.views or k[2] in a.views)]; rows = []
for k in keys:
    box = [1600, 900, 0, 0]; q = next(s for s in S if (s['pose'], s['tier'], s['view']) == k)
    for b in B:
        x = np.asarray(get(b, k, 1)).astype(int); m = np.abs(x - x[2, 2]).max(2) > 4; r, c = np.nonzero(m); box = [min(box[0], c.min()), min(box[1], r.min()), max(box[2], c.max() + 1), max(box[3], r.max() + 1)]
    g = 6; box = [max(box[0] - g, 0), max(box[1] - g, 0), min(box[2] + g, 1600), min(box[3] + g, 900)]; c = [get(b, k, int(a.bare)).crop(box) for b in B]; w, h = c[0].size; z = a.zoom; H = max(h, h * z if z > 1 else h)
    parts = ([] if a.zoomonly else [(x, w, h) for x in c]) + ([(x.resize((w * z, h * z), 0), w * z, h * z) for x in c] if z > 1 or a.zoomonly else []); W = sum(x[1] + 8 for x in parts); o = Image.new('RGB', (W, H + 22), (24, 24, 24)); x0 = 0; d = ImageDraw.Draw(o)
    for n, (im, iw, ih) in enumerate(parts): o.paste(im, (x0, 22)); d.text((x0 + 2, 2), lab[n % len(B)] + (f' {k[0]} {"ABC"[k[1]]}{k[2] or ""}' if n in (0, len(B)) else ''), fill=(255, 220, 120), font=font); x0 += iw + 8
    rows.append(o)
cols = [rows[i::a.cols] for i in range(a.cols)]; w = [max(r.width for r in c) for c in cols if c]; o = Image.new('RGB', (sum(w), max(sum(r.height + 6 for r in c) for c in cols)), (24, 24, 24)); x = 0
for c, q in zip(cols, w):
    y = 0
    for r in c: o.paste(r, (x, y)); y += r.height + 6
    x += q
o.save(a.out); print(a.out, o.size)
