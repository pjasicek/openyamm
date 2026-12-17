#!/usr/bin/env python3
"""Writes refs_talent_icons.png: twelve approved solo talent icons (2026-11-14 and 2026-11-18 sets) at 128 px on the
Talents page colours, the second style input, so the Command icons match the set they sit beside."""
import os

from PIL import Image

STUDY = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
REPO = os.path.normpath(os.path.join(STUDY, '../../..'))
PAGE = (12, 15, 16, 255)
ICON_BACK = (0x15, 0x1b, 0x1c, 255)
IDS = ['cleave', 'charge', 'demoralizing_shout', 'battle_frenzy', 'multishot', 'nimble', 'hamstring', 'blink',
       'arc', 'phase', 'bloodthirst', 'unbroken']


def main():
    cell = 160
    columns = 4
    sheet = Image.new('RGBA', (columns * cell, (len(IDS) + columns - 1) // columns * cell), PAGE)
    for i, talent in enumerate(IDS):
        icon = Image.open(os.path.join(REPO, 'assets_dev/engine/icons_x2', 'talent_' + talent + '.png')).convert('RGBA')
        tile = Image.new('RGBA', (144, 144), ICON_BACK)
        tile.alpha_composite(icon, (8, 8))
        sheet.alpha_composite(tile, ((i % columns) * cell + 8, (i // columns) * cell + 8))
    sheet.convert('RGB').save(os.path.join(STUDY, 'refs_talent_icons.png'))


if __name__ == '__main__':
    main()
