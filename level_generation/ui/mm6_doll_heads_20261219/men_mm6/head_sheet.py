"""Head choice sheet for one man: portrait | MM6 doll head | MMerge head now | head variants, cut to the outline.

usage: python men_mm6/head_sheet.py <letter> <out.png>
Variants are work/men_mm6/male<m>/headA_s<seed>.png (head laid on the fitted outfit variant 1, padded frame).
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

m, out = sys.argv[1], sys.argv[2]
W = Path(f'work/men_mm6/male{m}')
cx, cy, rx, ry = json.load(open('work/men_mm6/face_rigid.json'))[m]
box = (cx - 170, 40, cx + 170, cy + 200)
H = 620
BACK = (52, 48, 44)
try:
    FONT = ImageFont.truetype('arial.ttf', 26)
except OSError:
    FONT = ImageFont.load_default()
mask = np.asarray(Image.open(W / 'poses' / 'maskP_A.png').convert('L')) > 127
mask = ndimage.gaussian_filter(ndimage.binary_erosion(mask, iterations=2).astype(float), 2.0)  # fit's grey rim


def cut(path):
    rgb = np.asarray(Image.open(path).convert('RGB')).astype(float)
    pic = rgb * mask[..., None] + np.array(BACK) * (1 - mask[..., None])
    return Image.fromarray(pic.astype(np.uint8)).crop(box)


def portrait():
    im = Image.open(f'../../../assets_dev/engine/icons_x2/male{m}01.png').convert('RGBA')
    back = Image.new('RGBA', im.size, BACK + (255,)); back.alpha_composite(im)
    return back.convert('RGB')


tiles = [('Porträt 01', portrait(), ''), ('MM6-Puppe', Image.open(W / 'ref_mm6_head.png'), ''),
         ('MMerge (jetzt)', cut(W / 'poses' / 'inP_A.png'), '')]
labels = {0: 'Porträt aufgelegt, ohne Qwen', 1: 'Qwen eingeblendet, Seed 1', 2: 'Qwen eingeblendet, Seed 2',
          3: 'Qwen eingeblendet, Seed 3', 4: 'Qwen eingeblendet, Seed 4'}
for s in (0, 1, 2, 3, 4):
    p = W / f'headA_s{s}.png'
    if p.exists():
        tiles.append((f'Kopf {s}', cut(p), labels[s]))
SMALL = ImageFont.truetype('arial.ttf', 20)
scaled = [(l, im.resize((round(im.width * H / im.height), H), Image.LANCZOS), n) for l, im, n in tiles]
sheet = Image.new('RGB', (sum(im.width for _, im, _ in scaled) + 20 * (len(scaled) + 1), H + 110), (18, 18, 18))
d = ImageDraw.Draw(sheet)
x = 20
for label, im, note in scaled:
    sheet.paste(im, (x, 90)); d.text((x, 14), label, fill=(230, 200, 60), font=FONT)
    d.text((x, 54), note, fill=(200, 200, 200), font=SMALL); x += im.width + 20
sheet.save(out)
print(out, sheet.size)
