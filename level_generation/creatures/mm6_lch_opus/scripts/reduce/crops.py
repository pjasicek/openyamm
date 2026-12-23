#!/usr/bin/env python3
"""crops.py <out.png> <zoom> <old tag> <new tag> [<new tag> ...] -- <shot:x0,y0,x1,y1> ... : cut-outs of the close-ups, enlarged: old, every new one, and difference x 4 of the last; numbers per cut-out."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
B = Path(__file__).resolve().parents[2] / 'work/reduce/bench'; i = sys.argv.index('--'); out, z, *tags = sys.argv[1:i]; z = int(z); R = []
for a in sys.argv[i + 1:]:
    s, b = a.split(':'); b = tuple(map(int, b.split(','))); I = [np.asarray(Image.open(B / t / f'c_{s}.png').convert('RGB').crop(b)).astype(int) for t in tags]
    print(f'{a:28s}', *[f'{t}: mean {np.abs(x - I[0]).mean():.2f} p99 {np.percentile(np.abs(x - I[0]).mean(2), 99):.0f}' for t, x in zip(tags[1:], I[1:])]); R.append(np.hstack([*I, np.clip(np.abs(I[-1] - I[0]) * 4, 0, 255)]).repeat(z, 0).repeat(z, 1))
w = max(r.shape[1] for r in R); Image.fromarray(np.vstack([np.pad(r, ((0, 6), (0, w - r.shape[1]), (0, 0))) for r in R]).astype('u1')).save(out)
