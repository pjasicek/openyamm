#!/usr/bin/env python3
"""Copy the game's menu art and sample screenshots into assets/ for the Mods page mockups.

Run from anywhere: python3 level_generation/ui/mods_page_20261220/prepare_assets.py
Menu art comes unchanged from assets_dev/engine/hud_x2/menus/ (the approved Carved Obsidian revision 03 install);
the backdrop is re-encoded as JPEG. Bloodmoon Isle's pictures come from its listing/ folder. The invented sample
mods use crops of the README showcase captures (res/showcase/), cut clear of the HUD.
"""
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MENUS = ROOT / 'assets_dev/engine/hud_x2/menus'
FONTS = ROOT / 'level_generation/ui/menu_study_20260928/assets/fonts'
LISTING = ROOT / 'examples/mods/bloodmoon_isle/mods/bloodmoon_isle/listing'
SHOWCASE = ROOT / 'res/showcase'
OUT = HERE / 'assets'

MENU_FILES = [
    'omenu_frame.png', 'omenu_modal.png', 'omenu_seal.png', 'omenu_button_default.png', 'omenu_button_hover.png',
    'omenu_button_primary_default.png', 'omenu_button_disabled.png', 'omenu_button_danger_default.png',
    'omenu_button_quiet_default.png', 'omenu_button_small_default.png', 'omenu_button_square_default.png',
    'omenu_toggle_on.png', 'omenu_toggle_off.png', 'omenu_glyph_star.png', 'omenu_glyph_up.png',
    'omenu_glyph_down.png', 'omenu_glyph_check.png', 'omenu_glyph_diamond.png', 'omenu_title_panel.png',
]
FONT_FILES = ['Fondamento-Regular.ttf', 'fondamento-OFL.txt', 'openyamm_arrus_faithful.ttf',
              'openyamm_lucida_faithful.ttf']

# Sample mod art: showcase capture -> crop box as fractions of the image (clear of the HUD), 16:9.
SAMPLE_CROPS = {
    'frostwatch': ('world-frozen-highlands.webp', (0.26, 0.176, 0.839, 0.755)),
    'night_market': ('world-ravenshore.webp', (0.26, 0.176, 0.839, 0.755)),
    'darkside_wells': ('xeen-desert-town.webp', (0.26, 0.176, 0.839, 0.755)),
    'lantern_road': ('world-emerald-island.webp', (0.26, 0.176, 0.839, 0.755)),
    'goblinwatch': ('combat-goblins.webp', (0.26, 0.176, 0.839, 0.755)),
    'bounty_board': ('world-free-haven.webp', (0.26, 0.176, 0.839, 0.755)),
    'mirewood': ('world-shadowspire.webp', (0.26, 0.176, 0.839, 0.755)),
    'old_harbour': ('world-new-sorpigal.webp', (0.26, 0.176, 0.839, 0.755)),
}


def jpeg(image, path, width):
    image = image.convert('RGB')
    if image.width > width:
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
    image.save(path, 'JPEG', quality=86, optimize=True, progressive=True)


def main():
    (OUT / 'fonts').mkdir(parents=True, exist_ok=True)
    (OUT / 'shots').mkdir(parents=True, exist_ok=True)
    for name in MENU_FILES:
        shutil.copyfile(MENUS / name, OUT / name)
    jpeg(Image.open(MENUS / 'omenu_title_backdrop.png'), OUT / 'backdrop.jpg', 1672)
    for name in FONT_FILES:
        shutil.copyfile(FONTS / name, OUT / 'fonts' / name)
    for path in sorted(LISTING.glob('*.png')):
        image = Image.open(path)
        jpeg(image, OUT / 'shots' / f'bloodmoon_{path.stem}.jpg', 1600)
        jpeg(image, OUT / 'shots' / f'bloodmoon_{path.stem}_thumb.jpg', 400)
    for stem, (source, box) in SAMPLE_CROPS.items():
        image = Image.open(SHOWCASE / source)
        w, h = image.size
        left, top, right = box[0] * w, box[1] * h, box[2] * w
        bottom = top + (right - left) * 9 / 16
        crop = image.crop((round(left), round(top), round(right), round(min(bottom, h))))
        jpeg(crop, OUT / 'shots' / f'{stem}.jpg', 1280)
        jpeg(crop, OUT / 'shots' / f'{stem}_thumb.jpg', 400)
    print('assets ready in', OUT)


if __name__ == '__main__':
    main()
