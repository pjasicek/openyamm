#!/usr/bin/env python3
"""Make the minimap tabs' art (obsidian_follower_toggle_*) a whole button: the right half becomes the left half
mirrored, so the right side gets the rounded corners and the border the left side has.

The art was an edge tab (open square right side, flush with the screen's right edge), and the formation and
combat-log buttons beside it looked cut off (user, 2026-12-07). The sources are hard-linked: each file is written
anew and renamed into place, never edited in place. Then run tools/cook_ui_textures.py.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
FOLDER = ROOT / 'assets_source/engine/icons_x2'

for state in ('normal', 'hover', 'pressed', 'selected'):
    path = FOLDER / f'obsidian_follower_toggle_{state}.png'
    image = Image.open(path).convert('RGBA')
    width, height = image.size
    half = width // 2
    left = image.crop((0, 0, half, height))
    image.paste(left.transpose(Image.FLIP_LEFT_RIGHT), (width - half, 0))
    temp = path.with_name('.' + path.name + '.tmp.png')
    image.save(temp)
    temp.chmod(0o644)
    temp.replace(path)
    print(path)
