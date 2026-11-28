#!/usr/bin/env python3
"""The lane's render sheet: every finished prop's review strip (front, three-quarter, side, back, top), labelled,
beside its concept crop, in one image. Usage: sheet.py <out.jpg>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
CONCEPT = REPO / 'level_generation/projects/hesper_hive/concept'
ROWS = [
    ('Ichor cask, full (red, one of seven overlays)', 'hh_ichor_cask_full_red', 'two_maps/art2/ichor_casks.png', (40, 320, 220, 660)),
    ('Ichor cask, drunk (torn membrane overlay)', 'hh_ichor_cask_drunk', 'two_maps/art2/ichor_casks.png', (1315, 320, 1500, 660)),
    ('Ichor well (red ichor, default variant)', 'hh_ichor_well_ichor', 'two_maps/art2/ichor_well.png', None),
    ('Hive fount (orange ichor, streams)', 'hh_hive_fount_ichor', 'two_maps/art2/hive_fount.png', None),
    ('Black ichor pool rim (black ichor)', 'hh_ichor_pool_ichor', 'two_maps/art2/ichor_pool.png', None),
    ('Black ichor pool, green variant', 'hh_ichor_pool_ichor_green', None, None),
    ('Hoard Gizzard closed', 'hh_hoard_gizzard_closed', 'kreegan-chests-claude/hoard_gizzard.png', (40, 270, 740, 820)),
    ('Hoard Gizzard open (end of the open clip)', 'hh_hoard_gizzard_open', 'kreegan-chests-claude/hoard_gizzard.png', (790, 80, 1500, 820)),
    ('War Coffer closed', 'hh_war_coffer_closed', 'kreegan-chests-claude/war_coffer.png', (20, 170, 770, 880)),
    ('War Coffer open (end of the open clip)', 'hh_war_coffer_open', 'kreegan-chests-claude/war_coffer.png', (790, 20, 1530, 880)),
    ('Brood tent', 'hh_brood_tent_tex', 'two_maps/art/war_camp.png', (230, 250, 720, 590)),
    ('Brood tent, burnt', 'hh_brood_tent_burnt_tex', None, None),
    ('Meteor rock (projectile, +Z forward)', 'hh_meteor_rock_tex', None, None),
    ('Star-iron shard (ground item)', 'hh_star_iron_tex', None, None),
]


def main(out):
    cell = 260
    width = cell * 6
    canvas = Image.new('RGB', (width, cell * len(ROWS)), (38, 34, 38))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except OSError:
        font = ImageFont.load_default()
    for row, (label, strip, concept, box) in enumerate(ROWS):
        y = row * cell
        if concept:
            image = Image.open(CONCEPT / concept).convert('RGB')
            if box:
                image = image.crop(box)
            image.thumbnail((cell - 8, cell - 8))
            canvas.paste(image, (4 + (cell - 8 - image.width) // 2, y + 4 + (cell - 8 - image.height) // 2))
        path = KIT / 'review' / (strip + '.png')
        if path.exists():
            image = Image.open(path).convert('RGB').resize((cell * 5, cell))
            canvas.paste(image, (cell, y))
        draw.text((cell + 8, y + 6), label, fill=(240, 232, 220), font=font)
    canvas.save(out, quality=88)
    print('SHEET', out)


if __name__ == '__main__':
    main(sys.argv[1])
