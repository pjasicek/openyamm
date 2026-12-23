#!/usr/bin/env python3
"""measure.py <film folder> <reference build> <build> ...: per pose, on the bare pass: mean and 99th percentile of the colour difference (0-255, mean of the three channels) inside the union of both outlines, and the
outlines' overlap (IoU); last line: mean over the poses and the worst pose. --above <build> <build> adds pairs. Prints a table; --json writes it."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
D = Path(sys.argv[1]); ref = sys.argv[2]; S = json.loads((D / 'shots.json').read_text()); key = lambda s: (s['pose'], s['tier'], s['view'], s['bare'])
pic = {}
def im(b, k):
    f = next(D / s['file'] for s in S if s['build'] == b and key(s) == k)
    if f not in pic: pic[f] = np.asarray(Image.open(f).convert('RGB')).astype(int)
    return pic[f]
def mask(x): return np.abs(x - x[2, 2]).max(2) > 4
def pair(a, b):
    rows = []
    for k in sorted({key(s) for s in S if s['bare']}, key=lambda k: [key(s) for s in S].index(k)):
        x, y = im(a, k), im(b, k); m, n = mask(x), mask(y); u = m | n; d = np.abs(x - y).mean(2)[u]; rows.append((k[0] + 'ABC'[k[1]] + (k[2] or ''), d.mean(), np.percentile(d, 99), (m & n).sum() / max(u.sum(), 1), int(u.sum())))
    return rows
if __name__ == '__main__':
    out = {}
    for b in sys.argv[3:]:
        a = ref
        if '/' in b: a, b = b.split('/')
        r = pair(a, b); out[f'{a}/{b}'] = r; w = max(r, key=lambda x: x[1]); print(f'{a:>8}/{b:<10} mean {np.mean([x[1] for x in r]):5.2f}  p99 {np.mean([x[2] for x in r]):6.1f}  IoU {np.mean([x[3] for x in r]):.4f} | worst mean {w[1]:.2f} {w[0]}, worst IoU {min(r, key=lambda x: x[3])[3]:.4f} {min(r, key=lambda x: x[3])[0]}')
    (D / 'measure.json').write_text(json.dumps(out, indent=1))
