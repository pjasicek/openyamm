"""A Maestro frame region enlarged with a labelled grid (native px).
Usage: python3 maestro_crop.py <frame name> <x0> <y0> <x1> <y1> [scale]
Writes review/rider_v1/maestro/<name>_crop_<x0>_<y0>.png."""
import os
import sys

from PIL import Image, ImageDraw

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(N, '..', 'rise_of_baa', 'native', 'xm1075')
OUT = os.path.join(N, 'review', 'rider_v1', 'maestro')
name = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
K = int(sys.argv[6]) if len(sys.argv) > 6 else 6
group = {'s': 'stand', 'a': 'attack', 'd': 'die', 'w': 'walk', 'x': 'dead', 'n': 'stun'}[name[6]]
im = Image.open(os.path.join(SRC, group, name + '.png')).convert('RGBA').crop((x0, y0, x1, y1))
w, h = im.size
big = im.resize((w * K, h * K), Image.NEAREST)
bg = Image.new('RGBA', big.size, (90, 90, 100, 255))
bg.alpha_composite(big)
d = ImageDraw.Draw(bg)
for x in range(x0 - x0 % 5, x1, 5):
    if x < x0:
        continue
    major = x % 10 == 0
    d.line([((x - x0) * K, 0), ((x - x0) * K, h * K)], fill=(255, 255, 0, 255) if major else (200, 200, 200, 70), width=1)
    if major:
        d.text(((x - x0) * K + 2, 2), str(x), fill=(255, 255, 0, 255))
for y in range(y0 - y0 % 5, y1, 5):
    if y < y0:
        continue
    major = y % 10 == 0
    d.line([(0, (y - y0) * K), (w * K, (y - y0) * K)], fill=(255, 255, 0, 255) if major else (200, 200, 200, 70), width=1)
    if major:
        d.text((2, (y - y0) * K + 2), str(y), fill=(255, 255, 0, 255))
p = os.path.join(OUT, f'{name}_crop_{x0}_{y0}.png')
bg.convert('RGB').save(p)
print('CROP', p)
