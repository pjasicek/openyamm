#!/usr/bin/env python3
"""boots_ref.py <old tag> <new tag>... : boots at LOD3 distance (lowest 27 %, as boots.py): the installed LOD2 there (what one sees just before the switch), the installed LOD3, each new LOD3."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; src = (P / 'scripts/reduce/compare.py').read_text(); tags = sys.argv[1:]; sys.argv = ['compare.py', str(P), tags[0], tags[0]]; exec(src[:src.index('if a.cross:')]); B = W / 'bench'
def lum(D, k, q, v):
    half = int(px[3] * .62); bg = crop(im(D / f"bg_3_{q.split('-')[0]}.png"), half); x = crop(im(D / f'{k}_3_{q}_{v}.png'), half); m = outline(x, bg); ys = np.flatnonzero(m.any(1)); y0, y1 = ys[0], ys[-1] + 1; c = int(y1 - .27 * (y1 - y0)); return (x[c:y1] @ [.299, .587, .114])[m[c:y1]].mean(), int(m[c:y1].sum())
tot = {}
for q, v in [(q, v) for q in ('stand-A', 'walk', 'run', 'attack', 'cast') for v in ('front', 'side', 'back')]:
    r = [('LOD2 before the switch', *lum(B / tags[0], 'u', q, v)), *[(t, *lum(B / t, 'm', q, v)) for t in tags]]; print(f'{q:8s}{v:6s}', ' | '.join(f'{n} {l:.1f} ({k} px)' for n, l, k in r))
    for n, l, k in r: tot.setdefault(n, []).append(l)
print('mean of all  ', ' | '.join(f'{n} {np.mean(l):.1f}' for n, l in tot.items())); print('walk mean    ', ' | '.join(f'{n} {np.mean(l[3:6]):.1f}' for n, l in tot.items()))
