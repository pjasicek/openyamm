"""Maestro frames enlarged with a labelled pixel grid (native px), for reading landmark coordinates by eye.
Usage: python3 maestro_grid.py <frame name> [<frame name> ...]   (names under rise_of_baa/native/xm1075/<group>/)
Writes review/rider_v1/maestro/<name>_grid.png (x3, grid every 10 native px, labels every 50)."""
import os
import sys

from PIL import Image, ImageDraw

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(N, '..', 'rise_of_baa', 'native', 'xm1075')
OUT = os.path.join(N, 'review', 'rider_v1', 'maestro')
os.makedirs(OUT, exist_ok=True)
K = 3
for name in sys.argv[1:]:
    group = {'s': 'stand', 'a': 'attack', 'd': 'die', 'w': 'walk', 'x': 'dead', 'n': 'stun'}[name[6]]
    im = Image.open(os.path.join(SRC, group, name + '.png')).convert('RGBA')
    w, h = im.size
    big = im.resize((w * K, h * K), Image.NEAREST)
    bg = Image.new('RGBA', big.size, (90, 90, 100, 255))
    bg.alpha_composite(big)
    d = ImageDraw.Draw(bg)
    for x in range(0, w, 10):
        d.line([(x * K, 0), (x * K, h * K)], fill=(255, 255, 0, 255) if x % 50 == 0 else (200, 200, 200, 90), width=1)
        if x % 50 == 0:
            d.text((x * K + 2, 2), str(x), fill=(255, 255, 0, 255))
    for y in range(0, h, 10):
        d.line([(0, y * K), (w * K, y * K)], fill=(255, 255, 0, 255) if y % 50 == 0 else (200, 200, 200, 90), width=1)
        if y % 50 == 0:
            d.text((2, y * K + 2), str(y), fill=(255, 255, 0, 255))
    p = os.path.join(OUT, name + '_grid.png')
    bg.convert('RGB').save(p)
    print('GRID', p, w, h)
