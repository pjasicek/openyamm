#!/usr/bin/env python3
"""Before/after sheet of the 2026-11-25 fixes: the chitin regrade and the glowing ichor. Each prop: concept crop,
then the earlier strip (review/before_regrade/) above the new one (review/). The ichor rows also show the game-like
render (dark night, emission on, no film curve: review/<prop>_game.png). Usage: sheet_compare.py <out.jpg>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KIT = Path(__file__).resolve().parents[1]
CONCEPT = KIT.parents[2] / 'level_generation/projects/hesper_hive/concept'
ROWS = [
    ('Ichor cask, full', 'hh_ichor_cask_full_red', 'two_maps/art2/ichor_casks.png', (40, 320, 220, 660), None),
    ('Ichor cask, drunk', 'hh_ichor_cask_drunk', 'two_maps/art2/ichor_casks.png', (1315, 320, 1500, 660), None),
    ('Hoard Gizzard closed', 'hh_hoard_gizzard_closed', 'kreegan-chests-claude/hoard_gizzard.png', (40, 270, 740, 820), None),
    ('War Coffer closed', 'hh_war_coffer_closed', 'kreegan-chests-claude/war_coffer.png', (20, 170, 770, 880), None),
    ('War Coffer open', 'hh_war_coffer_open', 'kreegan-chests-claude/war_coffer.png', (790, 20, 1530, 880), None),
    ('Hive fount', 'hh_hive_fount_ichor', 'two_maps/art2/hive_fount.png', None, 'hh_hive_fount_game'),
    ('Ichor well', 'hh_ichor_well_ichor', 'two_maps/art2/ichor_well.png', None, 'hh_ichor_well_game'),
    ('Black ichor pool', 'hh_ichor_pool_ichor', 'two_maps/art2/ichor_pool.png', None, 'hh_ichor_pool_game'),
]


def main(out):
    cell = 220
    lines = sum(3 if game else 2 for *_, game in ROWS)
    canvas = Image.new('RGB', (cell * 6, cell * lines), (38, 34, 38))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
    except OSError:
        font = ImageFont.load_default()
    y = 0
    for label, strip, concept, box, game in ROWS:
        image = Image.open(CONCEPT / concept).convert('RGB')
        if box:
            image = image.crop(box)
        image.thumbnail((cell - 8, cell * 2 - 8))
        canvas.paste(image, (4, y + 4))
        shown = [('before', KIT / 'review/before_regrade' / (strip + '.png')), ('after', KIT / 'review' / (strip + '.png'))]
        if game:
            shown.append(('after, game-like light (dark night, emission, no film curve)', KIT / 'review' / (game + '.png')))
        for tag, path in shown:
            if path.exists():
                canvas.paste(Image.open(path).convert('RGB').resize((cell * 5, cell)), (cell, y))
            draw.text((cell + 8, y + 6), f'{label}: {tag}', fill=(240, 232, 220), font=font)
            y += cell
    canvas.save(out, quality=88)
    print('SHEET', out)


if __name__ == '__main__':
    main(sys.argv[1])
