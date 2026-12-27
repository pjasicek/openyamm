"""stopped.py: review/reduce/stopped.png: what stopped the lighter tries, old | try"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; D = P / 'work/reduce/film'; R = [
 ('LOD3 at 700: feet, hands, tail and helmet shrink (its thin belt was a mistake of mine, not the count)', 'old', 'c3', 3, 88, ('sf', 'ss', 'dh'), (.2, .1, .85, .92), 4.6),
 ('LOD3 at 800: one looks in at the mouth', 'old', 'c4', 3, 88, ('sf',), (.35, .1, .65, .4), 11), ('LOD2 at 1,350: no ear, the cheek smears, beard and side hair thin', 'old', 'c3', 2, 220, ('ss',), (.3, .2, .7, .55), 4), ('LOD2 at 1,400: tunic through the yoke, light at the band', 'old', 'c4', 2, 220, ('rf',), (.35, .2, .75, .55), 4),
 ('LOD1 at 3,400: tunic through the belt', 'old', 'c4', 1, 550, ('sb',), (.3, .35, .7, .65), 1.7), ('LOD1 at 3,400: the helmet gets corners', 'old', 'c5', 1, 550, ('ss',), (.35, .2, .65, .42), 2.2)]; T = []
for name, a, b, l, px, vs, bx, k in R:
    Q = []
    for v in vs:
        for t in (a, b): m = Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB'); w, h = m.size; m = m.crop((int(bx[0] * w), int(bx[1] * h), int(bx[2] * w), int(bx[3] * h))); Q.append(m.resize((int(m.width * k), int(m.height * k)), Image.NEAREST))
    r = Image.new('RGB', (max(sum(q.width + 6 for q in Q), 560), 20 + Q[0].height), (28, 28, 32)); ImageDraw.Draw(r).text((3, 4), name + ': old | try', fill='white'); x = 0
    for q in Q: r.paste(q, (x, 20)); x += q.width + 6
    T.append(r)
x = y = hh = 0; pl = []
for r in T:
    if x and x + r.width > 2500: x = 0; y += hh + 8; hh = 0
    pl.append((r, x, y)); x += r.width + 14; hh = max(hh, r.height)
o = Image.new('RGB', (max(a[1] + a[0].width for a in pl), y + hh)); [o.paste(r, (x, y)) for r, x, y in pl]; o.save(P / 'review/reduce/stopped.png'); print(o.size)
