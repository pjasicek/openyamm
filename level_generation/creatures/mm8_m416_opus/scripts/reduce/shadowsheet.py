"""shadowsheet.py <film run> <out prefix>: the colour meshes of o<k> and n<k> are the same, so every difference is shadow. On the body: share of pixels that got darker or lighter by more than 20, largest patch. On the ground: overlap (IoU) of the shadow (darker than the ground beside it) and the pixels that differ. Sheet: installed left, new right, difference."""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D = Path(__file__).resolve().parents[2] / 'work/reduce/film' / sys.argv[1]; S = json.loads((D / 'shots.json').read_text()); im = lambda b, p, t, x, v: np.asarray(Image.open(next(D / s['file'] for s in S if (s['build'], s['pose'], s['tier'], bool(s['bare']), s['view']) == (b, p, t, x, v))).convert('RGB')).astype(int)
for k in range(4):
    keys = [(s['pose'], s['tier'], s['view']) for s in S if s['build'] == f'o{k}' and not s['bare']]; rows = []; T = []
    for p, t, v in keys:
        a, b = im(f'o{k}', p, t, 0, v), im(f'n{k}', p, t, 0, v); x = im(f'o{k}', p, t, 1, v); body = nd.binary_erosion(np.abs(x - x[2, 2]).max(2) > 4, iterations=1); d = (b - a).mean(2); yy = np.nonzero(body)[0]; hor = int(yy.min()); g = ~nd.binary_dilation(np.abs(x - x[2, 2]).max(2) > 4, iterations=3); g[:max(460, int(yy.max()) - 150)] = False
        B = nd.gaussian_filter(np.abs(d), 1) * body; lab, n = nd.label(B > 12); big = max(nd.sum(B > 12, lab, range(1, n + 1)), default=0); G = nd.gaussian_filter(np.abs(d), 1.5) * g
        T.append((p + 'ABC'[t], body.sum(), 100 * (B > 12).sum() / body.sum(), d[body].mean(), big, int((G > 8).sum()))); r, q = np.nonzero(body); box = (max(q.min() - 150, 0), max(r.min() - 10, 0), min(q.max() + 420, 1600), 900); e = np.clip(128 + 3 * (b - a), 0, 255).astype('u1'); rows.append((f'{p}{"ABC"[t]}{v or ""}', [Image.fromarray(y.astype('u1')).crop(box) for y in (a, b, e)]))
    print(f'shadow level {k}:', '; '.join(f'{n} body {pc:.2f}% big {int(bg)} px mean {m:+.2f}, ground {gr} px' for n, _, pc, m, bg, gr in T))
    rows = [r for r in rows if not r[0].startswith(('StandingB', 'StandingC'))]; o = Image.new('RGB', (max(sum(i.width + 6 for i in r[1]) for r in rows), sum(r[1][0].height + 16 for r in rows)), (20, 20, 20)); q = ImageDraw.Draw(o); y = 0
    for n, l in rows:
        x = 0
        for i, c in zip(l, ('installed', 'new', 'difference x3')): o.paste(i, (x, y + 16)); q.text((x + 2, y + 2), f'shadow level {k} {n} {c}', fill=(255, 220, 120)); x += i.width + 6
        y += l[0].height + 16
    o.save(f'{sys.argv[2]}_{k}.png')
