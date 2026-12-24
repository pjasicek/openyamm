"""Rough placings of every idea, 1x on top and enlarged under it: python3 roughs.py -> roughs.png"""
from PIL import Image, ImageDraw

import pieces as p

IDEAS = [
    ('seat', lambda k: [p.roundel(k, 1339.6, 71.4, 61.9)], (1240, 0, 1600, 310)),
    ('ringfoot', lambda k: [p.roundel(k, 1456, 252, 39)], (1240, 0, 1600, 310)),
    ('platecap', lambda k: [p.roundel(k, 1297, 22, 42)], (1240, 0, 1600, 310)),
    ('platepennon', lambda k: [p.pennon(k, 1333, 38, 38, 66)], (1240, 0, 1600, 310)),
    ('crest', lambda k: [p.crest(k)], (0, 0, 360, 310)),
    ('join', lambda k: [p.roundel(k, 124, 153, 42)], (0, 0, 360, 310)),
    ('topbanner', lambda k: [p.pennon(k, 800, 2, 46, 78)], (620, 0, 980, 310)),
    ('mapprogress', lambda k: [p.roundel(k, 279, 154, 34)], (0, 0, 360, 310)),
]
sheet = Image.new('RGB', (4 * 370, 4 * 320), (30, 30, 30))
for i, (name, make, box) in enumerate(IDEAS):
    for j, kind in enumerate(('lone', 'solo')):
        shot = Image.open(p.ROOT / 'native' / ('play_fp.png' if kind == 'lone' else 'play_solo.png')).convert('RGBA')
        for piece in make(kind):
            p.place(shot, piece)
        x, y = i % 4 * 370, (i // 4 * 2 + j) * 320
        sheet.paste(shot.crop(box).convert('RGB'), (x, y))
        ImageDraw.Draw(sheet).text((x + 150, y + 295), name + ' ' + kind, fill=(255, 255, 0))
sheet.save(p.Path(__file__).parent / 'roughs.png')
