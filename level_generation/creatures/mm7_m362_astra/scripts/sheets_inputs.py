#!/usr/bin/env python3
"""Lead input sheets: native standing views, actions, nine tiers; HD masters body and head."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
NAT = C / 'mm7_m362/native'
OUT = C / 'mm7_m362_astra/review/inputs'
OUT.mkdir(parents=True, exist_ok=True)


def row(files, scale, bg=(150, 150, 150), label=True):
    ims = [Image.open(f).convert('RGBA') for f in files]
    ims = [im.resize((im.width * scale, im.height * scale), Image.NEAREST) for im in ims]
    h = max(im.height for im in ims) + (18 if label else 0)
    w = sum(im.width for im in ims) + 8 * (len(ims) + 1)
    sheet = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(sheet)
    x = 8
    for f, im in zip(files, ims):
        sheet.paste(im, (x, h - im.height - (0 if not label else 0)), im)
        if label:
            d.text((x, 2), Path(f).stem, fill=(0, 0, 0))
        x += im.width + 8
    return sheet


def stack(rows, bg=(150, 150, 150)):
    w = max(r.width for r in rows)
    h = sum(r.height for r in rows)
    s = Image.new('RGB', (w, h), bg)
    y = 0
    for r in rows:
        s.paste(r, (0, y))
        y += r.height
    return s


stand = row([NAT / f'm362sa{i}.png' for i in range(5)], 3)
stand.save(OUT / 'native_standing.png')
acts = stack([row(sorted(NAT.glob(f'm362{g}?0.png')), 3) for g in ['f', 'd']]
             + [row([NAT / f'm362n{c}0.png' for c in 'abcdef'], 3)]
             + [row(sorted(NAT.glob('m362w?0.png')), 3)])
acts.save(OUT / 'native_actions.png')
print(sorted(p.name for p in NAT.iterdir())[-40:])
