#!/usr/bin/env python3
"""H-66 review sheets.
  h66_sheet.py ingame <capture dir> <out.jpg>   the in-game sheet in the layout of review/ingame/sheet.jpg (outside row,
      inside row; A, B, C; crop 480,180-1120,720 of each 1600x900 capture at 0.55)
  h66_sheet.py closeups <v1 dir> <h66 dir> <out.jpg>   before/after pairs of scripts/h66_closeups.py renders (rows:
      head, back, hand; columns v1, H-66, then 2x crops of the centre of both)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

NAMES = ('01-gloamer', '02-tar_gloamer', '03-brood_host')


def ingame(src, out):
    src = Path(src)
    o = Image.new('RGB', (1056, 594))
    for r, setting in enumerate(('outside', 'inside')):
        for c, n in enumerate(NAMES):
            im = Image.open(src / setting / f'{n}.png').convert('RGB').crop((480, 180, 1120, 720))
            o.paste(im.resize((352, 297), Image.LANCZOS), (c * 352, r * 297))
    o.save(out, quality=92)


def closeups(v1, h66, out):
    views = ('head', 'back', 'hand')
    s = 400
    o = Image.new('RGB', (4 * s, 20 + len(views) * s), (18, 18, 18))
    d = ImageDraw.Draw(o)
    for c, label in enumerate(('v1 (60.2 % atlas)', 'H-66 repack', 'v1 centre 2x', 'H-66 centre 2x')):
        d.text((c * s + 6, 4), label, fill=(255, 220, 120))
    for r, v in enumerate(views):
        a = Image.open(Path(v1) / f'{v}.png').convert('RGB'); b = Image.open(Path(h66) / f'{v}.png').convert('RGB')
        w = a.size[0]
        box = (w // 4, w // 4, 3 * w // 4, 3 * w // 4)
        for c, im in enumerate((a.resize((s, s), Image.LANCZOS), b.resize((s, s), Image.LANCZOS),
                                a.crop(box).resize((s, s), Image.NEAREST), b.crop(box).resize((s, s), Image.NEAREST))):
            o.paste(im, (c * s, 20 + r * s))
        d.text((6, 24 + r * s), v, fill=(200, 200, 200))
    o.save(out, quality=92)


if __name__ == '__main__':
    {'ingame': ingame, 'closeups': closeups}[sys.argv[1]](*sys.argv[2:])
