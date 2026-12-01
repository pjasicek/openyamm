#!/usr/bin/env python3
"""Before/after sheets of remake_a's families: one row per changed descriptor, original Xeen sprite | old bestiary
capture | new bestiary capture (output/xeen_site_monsters/<id>.png after the recapture).

    make_sheets.py <before dir> <out dir>

The before dir holds the captures saved before the recapture (<id>.png)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
SPRITES = ROOT / 'reference/mm4_5_world_of_xeen/unpacked/sprites'
NEW = ROOT / 'output/xeen_site_monsters'
FAMILIES = {
    'r2_r1_great_birds': [(11560, 'Vulture Roc', 'dark', 59), (11561, 'Roc', 'xeen', 66), (11562, 'Griffin', 'dark', 27)],
    'r3_tomb_ghosts': [(11261, 'Tomb Guard', 'xeen', 33), (11262, 'Tomb Terror', 'xeen', 51)],
    'r4_floating_skulls': [(11213, 'Yak Master', 'xeen', 83), (11284, 'Power Lich', 'dark', 34)],
    'r5_ice_troll': [(11072, 'Ice Troll (Troll C)', 'xeen', 53), (11692, 'Ice Troll (Warren C)', 'xeen', 53)],
    'r6_iguanasaurus': [(11510, 'Iguanasaurus', 'dark', 29), (11511, 'Great Iguanasaurus', 'dark', 29),
                        (11512, 'Ancient Iguanasaurus', 'dark', 29)],
}
CELL = 420


def fit(img, size=CELL):
    img = img.copy()
    img.thumbnail((size, size), Image.LANCZOS if img.width > size else Image.NEAREST)
    return img


def sprite(world, image):
    frame = Image.open(SPRITES / world / f'{image:03d}.mon' / 'frame_0000.png').convert('RGBA')
    frame = frame.crop(frame.getbbox())
    k = max(1, min(CELL // frame.width, CELL // frame.height))
    frame = frame.resize((frame.width * k, frame.height * k), Image.NEAREST)
    bg = Image.new('RGBA', frame.size, (52, 52, 60, 255))
    bg.alpha_composite(frame)
    return fit(bg.convert('RGB'))


def main(before, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for name, rows in FAMILIES.items():
        sheet = Image.new('RGB', (CELL * 3 + 40, (CELL + 30) * len(rows) + 30), (30, 30, 36))
        d = ImageDraw.Draw(sheet)
        for x, title in ((10, 'original Xeen sprite'), (CELL + 20, 'before (bestiary)'), (2 * CELL + 30, 'after (bestiary)')):
            d.text((x, 8), title, fill=(230, 230, 230))
        for r, (mid, label, world, image) in enumerate(rows):
            y = 30 + r * (CELL + 30)
            cells = [sprite(world, image)]
            for folder in (Path(before), NEW):
                p = folder / f'{mid}.png'
                cells.append(fit(Image.open(p).convert('RGB')) if p.exists() else Image.new('RGB', (CELL, CELL), (80, 0, 0)))
            for c, img in enumerate(cells):
                sheet.paste(img, (10 + c * (CELL + 10) + (CELL - img.width) // 2, y + 18 + (CELL - img.height) // 2))
            d.text((10, y + 2), f'{mid} {label} ({world} {image})', fill=(255, 220, 120))
        sheet.save(out / f'{name}.jpg', quality=88)
        print('WROTE', out / f'{name}.jpg')


if __name__ == '__main__':
    main(*sys.argv[1:3])
