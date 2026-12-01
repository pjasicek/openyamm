#!/usr/bin/env python3
"""Before/after sheet: per row the original Xeen sprite (Clouds image 32, standing frame, every Clouds tier draws it),
the 2026-11-21 bestiary capture (review/before/<id>.png, the MM6 ogre on xeen_ogr) and the new capture
(output/xeen_site_monsters/<id>.png). Writes review/before_after.jpg."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]; REPO = ROOT.parents[2]
ROWS = [(11060, 'Ogre (A)'), (11061, 'Ogre Brute (B)'), (11062, 'Ogre Chief (C)'), (11063, 'Ogre Chieftain (boss)')]
H = 360
def fit(im, h=H):
    im = im.convert('RGBA'); b = im.getbbox(); im = im.crop(b) if b else im
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.NEAREST if im.height < 200 else Image.LANCZOS)
sprite = fit(Image.open(ROOT / 'native/xeen_mon_0000.png'))
cols = []
for mid, name in ROWS:
    cols.append((name, [sprite, fit(Image.open(ROOT / f'review/before/{mid}.png')),
                        fit(Image.open(REPO / f'output/xeen_site_monsters/{mid}.png'))]))
cw = max(sum(i.width for i in c) + 40 for _, c in cols)
sheet = Image.new('RGB', (cw, (H + 40) * len(cols) + 30), (60, 60, 64)); d = ImageDraw.Draw(sheet)
d.text((10, 8), 'X32 original sprite | before (2026-11-21, MM6 ogre xeen_ogr) | after (xeen_ogre.glb)', fill='white')
for r, (name, ims) in enumerate(cols):
    y = 30 + r * (H + 40); x = 10
    d.text((10, y), name, fill='white')
    for im in ims:
        bg = Image.new('RGBA', im.size, (60, 60, 64, 255)); bg.alpha_composite(im)
        sheet.paste(bg.convert('RGB'), (x, y + 20)); x += im.width + 10
sheet.save(ROOT / 'review/before_after.jpg', quality=90)
print('SHEET', ROOT / 'review/before_after.jpg', sheet.size)
