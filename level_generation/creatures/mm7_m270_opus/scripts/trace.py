"""Paths of the crystal and both hands, a dot per frame, from the front, his left side and above: trace.py <out.png> <clip> <hit s> [cell]. The stick
figure is the hit frame; dots run dark to bright, every fifth has its number, the hit is ringed; right: speeds."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent'].astype(int); out, cl, hit = sys.argv[1], sys.argv[2], round(float(sys.argv[3]) * 30); S = int(sys.argv[4]) if len(sys.argv) > 4 else 640; Z = 2.5
R, p = c[cl + '|R'], c[cl + '|p']; st = ix['Staff']; tip = p[:, st] + R[:, st, :, 1] * .546; foot = p[:, st] - R[:, st, :, 1] * 1.044; TR = [('crystal', tip, (255, 70, 60)), ('left hand', p[:, ix['Socket_Palm_Left']], (255, 190, 60)), ('right hand', p[:, ix['Socket_Palm_Right']], (80, 180, 255))]; ims = []
for nm, r, u, at in (('from the front (victim)', [1, 0, 0], [0, 0, 1], [0, 0, 1.0]), ('his left side, victim to the left', [0, 1, 0], [0, 0, 1], [0, -.25, 1.0]), ('from above, victim below', [1, 0, 0], [0, 1, 0], [0, -.25, 1.0])):
    im = Image.new('RGB', (S, S), (38, 41, 45)); d = ImageDraw.Draw(im); q = lambda x: tuple(np.array([(np.asarray(x) - at) @ np.array(r, float), -(np.asarray(x) - at) @ np.array(u, float)]) / Z * S + S / 2)
    for i, n in enumerate(NM):
        if par[i] >= 0 and not n.startswith(('Skirt', 'Socket', 'Staff')) and 'Finger' not in n: d.line([q(p[hit, par[i]]), q(p[hit, i])], fill=(120, 126, 132), width=5)
    d.line([q(foot[hit]), q(tip[hit])], fill=(150, 130, 90), width=4); d.ellipse([a + s * 11 for a, s in zip(q(p[hit, ix['B_Head']]) * 2, (-1, -1, 1, 1))], outline=(120, 126, 132), width=3)
    for _, x, col in TR:
        d.line([q(v) for v in x], fill=tuple(int(k * .55) for k in col), width=2)
        for i, v in enumerate(x):
            k = .35 + .65 * i / (len(x) - 1); a, b = q(v); d.ellipse([a - 3, b - 3, a + 3, b + 3], fill=tuple(int(w * k) for w in col)); (i % 5 == 0) and d.text((a + 5, b - 6), str(i), fill=(235, 235, 235))
        a, b = q(x[hit]); d.ellipse([a - 9, b - 9, a + 9, b + 9], outline=(255, 255, 0), width=2)
    d.text((8, 8), f'{cl}: {nm}', fill='white'); ims.append(im)
im = Image.new('RGB', (S, S), (24, 26, 28)); d = ImageDraw.Draw(im); n = len(p); sp = [(a, np.linalg.norm(np.diff(x, axis=0), axis=1) * 30, col) for a, x, col in TR]; ym = max(8, max(s.max() for _, s, _ in sp) * 1.1); X = lambda i: 44 + i / n * (S - 60); Y = lambda v: S - 36 - v / ym * (S - 80)
for v in range(0, int(ym) + 1, 2): d.line([(40, Y(v)), (S - 10, Y(v))], fill=(56, 60, 64)); d.text((10, Y(v) - 6), str(v), fill=(180, 180, 180))
for i in range(0, n, 5): d.text((X(i) - 4, S - 28), str(i), fill=(180, 180, 180))
for k, (a, s, col) in enumerate(sp): d.line([(X(i + .5), Y(v)) for i, v in enumerate(s)], fill=col, width=3); d.text((60, 30 + 14 * k), f'{a}: peak {s.max():.1f} m/s at frame {s.argmax() + .5:.1f}', fill=col)
d.line([(X(hit), 60), (X(hit), S - 36)], fill=(255, 255, 0)); d.text((8, 8), f'speed m/s, yellow = release, frame {hit}', fill='white'); ims.append(im); w = Image.new('RGB', (S * 4 + 18, S), 'white'); [w.paste(i, (k * (S + 6), 0)) for k, i in enumerate(ims)]; w.save(out); print('TRACE', out)
