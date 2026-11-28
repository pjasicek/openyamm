"""Draw a 5 cm grid with labels every 10 cm on grid_views.py renders. Args: <prefix>"""
import sys, json
from PIL import Image, ImageDraw
pre = sys.argv[1]; F = json.load(open(pre + '_frame.json')); cx, cy, cz = F['c']; S = F['S']; N = F['px']
for v, hc in (('front', cx), ('side', cy)):
    im = Image.open(f'{pre}_{v}.png').convert('RGB'); d = ImageDraw.Draw(im)
    tox = lambda h: (h - hc) / S * N + N / 2
    toy = lambda z: N / 2 - (z - cz) / S * N
    for i in range(-40, 41):
        g = i * 0.05
        x = tox(g); y = toy(g)
        col = (60, 60, 200) if i % 2 == 0 else (170, 170, 220)
        if 0 <= x < N: d.line([(x, 0), (x, N)], fill=col, width=1); (i % 2 == 0) and d.text((x + 2, 2), f'{g:.1f}', fill=(0, 0, 120))
        if 0 <= y < N: d.line([(0, y), (N, y)], fill=col, width=1); (i % 2 == 0) and d.text((2, y + 1), f'{g:.1f}', fill=(0, 0, 120))
    im.save(f'{pre}_{v}_grid.png')
