"""Masters cropped to the framing of neck_views_ap.py (2026-12-12): each clean master is scaled so its crown-to-floor
height equals the model's (crown <glb z>, floor 0) and centred on its hem's middle column, then the box
(zc +- half, square) is cut and resized to <size>. Crowns read by hand on the masters (top of the hair on the
midline), floors and hem columns from the alpha (lowest opaque row).
Args: <crown z> <zc> <half> <size> <out prefix> -> <out prefix>_{front,quarter,profile}.png"""
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[1] / 'references_hd' / 'clean'
crown_z, zc, half, size = map(float, sys.argv[1:5]); out = sys.argv[5]
MASTERS = {'front': ('01_front.png', 200, 974, 763), 'quarter': ('00_three_quarter.png', 231, 982, 859),
           'profile': ('04_right.png', 234, 974, 975)}
for view, (f, crown, floor, col) in MASTERS.items():
    im = Image.open(R / f).convert('RGBA')
    bg = Image.new('RGBA', im.size, (102, 107, 117, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
    s = (floor - crown) / crown_z                      # px per metre
    y0 = floor - (zc + half) * s; y1 = floor - (zc - half) * s
    x0 = col - half * s; x1 = col + half * s
    im.crop((int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)))).resize((int(size), int(size)), Image.LANCZOS).save(f'{out}_{view}.png')
print('MASTERFRAMES', out)
