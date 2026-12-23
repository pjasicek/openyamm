#!/usr/bin/env python3
"""boots.py <old tag> <new tag> [out.png] : mean brightness of the boots (lowest 27 % of the figure, shins included; CUT=.21: boots alone;  inside its own outline) per far level and view, old against new; optional sheet of the enlarged boots, old left, new right."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; src = (P / 'scripts/reduce/compare.py').read_text(); old, new = sys.argv[1:3]; argv = sys.argv; sys.argv = ['compare.py', str(P), old, new]; exec(src[:src.index('if a.cross:')]); rows = []
for L in (2, 3):
    r = []
    for q, v in (('stand-A', 'front'), ('stand-A', 'side'), ('stand-A', 'back'), ('walk', 'side'), ('run', 'side'), ('stand-B', 'front'), ('stand-C', 'front')):
        half = int(px[L] * .62); bg = crop(im(O / f"bg_{L}_{q.split('-')[0]}.png"), half); X = [crop(im(D / f'm_{L}_{q}_{v}.png'), half) for D in (O, N)]; M = [outline(x, bg) for x in X]; ys = np.flatnonzero(M[0].any(1)); y0, y1 = ys[0], ys[-1] + 1; c = int(y1 - float(__import__('os').environ.get('CUT', '.27')) * (y1 - y0)); lum = [(x[c:y1] @ [.299, .587, .114])[m[c:y1]].mean() for x, m in zip(X, M)]
        r.append((q, v, *lum)); xs = np.flatnonzero((M[0] | M[1])[c:y1].any(0)); s = np.s_[max(0, c - 3):y1 + 3, max(0, xs[0] - 4):xs[-1] + 5]; z = 6 if L == 2 else 14; t = [Image.fromarray(x[s].astype('u1')).resize((x[s].shape[1] * z, x[s].shape[0] * z), 0) for x in X]
        I = Image.new('RGB', (t[0].width * 2 + 6, t[0].height + 14)); I.paste(t[0], (0, 14)); I.paste(t[1], (t[0].width + 6, 14)); ImageDraw.Draw(I).text((2, 1), f'LOD{L} {q} {v}: old {lum[0]:.0f} | new {lum[1]:.0f} ({100 * (lum[1] / lum[0] - 1):+.0f} %)', fill=(255, 255, 255)); rows.append((L, I))
    print(f'LOD{L}', *[f'{q} {v} {a_:.1f} -> {b_:.1f} ({100 * (b_ / a_ - 1):+.1f} %)' for q, v, a_, b_ in r], sep='\n   ')
if len(argv) > 3:
    G = [[i for l, i in rows if l == L][k:k + 3] for L in (2, 3) for k in (0, 3, 6)]; W = Image.new('RGB', (max(sum(i.width + 10 for i in g) for g in G), sum(max(i.height for i in g) + 6 for g in G))); y = 0
    for g in G:
        x = 0
        for i in g: W.paste(i, (x, y)); x += i.width + 10
        y += max(i.height for i in g) + 6
    W.save(argv[3]); print(argv[3], W.size)
