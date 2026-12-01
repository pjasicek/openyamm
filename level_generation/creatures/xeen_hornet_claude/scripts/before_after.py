#!/usr/bin/env python3
"""Before/after sheet: per monster id a row of the original Darkside image 20 frame (no original exists for the
invented Hornet Swarm and Hornet Queen: the Hell Hornet's frame is repeated, labelled), the old bestiary capture
(review/before_captures/<id>.png, MM8 wasp warrior on xeen_m556) and the new one (output/xeen_site_monsters/<id>.png).
Writes review/before_after.jpg."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
IDS = [(11350, 'Hell Hornet'), (11351, 'Hornet Swarm'), (11352, 'Hornet Queen')]
C, H, L = 420, 420, 22
orig = Image.open(ROOT / 'native/mon_0000.png').convert('RGBA'); orig = orig.crop(orig.getbbox())
S = Image.new('RGB', (C * 3, (H + L) * len(IDS) + L), (30, 30, 30)); d = ImageDraw.Draw(S)
for x, t in enumerate(['Original (Darkside image 20)', 'Before: MM8 wasp warrior', 'After: Hell Hornet model']):
    d.text((x * C + 6, 4), t, fill=(255, 255, 0))


def crop(p):
    im = Image.open(p).convert('RGB'); w, h = im.size
    im = im.crop((int(w * .22), int(h * .05), int(w * .78), h)); im.thumbnail((C, H)); return im


for r, (i, name) in enumerate(IDS):
    y = L + r * (H + L)
    o = orig.resize((C - 20, int((C - 20) * orig.height / orig.width)), Image.NEAREST)
    bg = Image.new('RGB', (C, H), (60, 60, 60)); bg.paste(o, (10, (H - o.height) // 2), o); S.paste(bg, (0, y))
    for x, p in ((1, REPO / f'level_generation/creatures/xeen_hornet_claude/review/before_captures/{i}.png'), (2, REPO / f'output/xeen_site_monsters/{i}.png')):
        if p.exists():
            im = crop(p); S.paste(im, (x * C + (C - im.width) // 2, y))
    d.text((6, y + H + 3), f'{i} {name}' + ('' if i == 11350 else ' (no original: tier invented)'), fill=(150, 220, 255))
S.save(ROOT / 'review/before_after.jpg', quality=88)
print('WROTE', ROOT / 'review/before_after.jpg')
