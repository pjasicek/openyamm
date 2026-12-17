"""Prepare the mockups' art in art/: shipped Obsidian pieces (assets_source/engine/icons_x2, downscaled for the
browser), the pets' faces cropped from their HD masters, and MM9 hireling faces from the hireling study.

    python3 level_generation/ui/summoner_hud_20261210/prepare_art.py
"""
from pathlib import Path
from PIL import Image

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
ART = HERE / 'art'
ICONS = REPO / 'assets_source/engine/icons_x2'
CREATURES = REPO / 'level_generation/creatures'
HIRELINGS = REPO / 'level_generation/ui/mm9_hirelings_20261106/assets'

# Shipped pieces and the longest side they are kept at.
OBSIDIAN = {
    'obsidian_hud_medallion': 160, 'obsidian_hud_medallion_rim': 160, 'obsidian_hud_medallion_rim_warn': 160,
    'obsidian_hud_stud': 96, 'obsidian_hud_stud_hover': 96,
    'obsidian_touch_normal': 192, 'obsidian_touch_pressed': 192, 'obsidian_touch_active': 192,
    'obsidian_action_attack': 192, 'obsidian_action_cast': 192, 'obsidian_action_quickcast': 192,
    'obsidian_action_pause': 192, 'obsidian_action_pouch': 192, 'obsidian_action_magnifier': 192,
    'obsidian_options': 192, 'obsidian_personal_buffs': 96,
    'obsidian_aggro_combat': 76, 'obsidian_aggro_nearby': 76, 'obsidian_aggro_explore': 76, 'obsidian_aggro_unlit': 76,
    'obsidian_hud_selection_diamond': 43, 'obsidian_hud_status_plate': 674,
    'obsidian_frame_tl': 82, 'obsidian_frame_tr': 82, 'obsidian_frame_bl': 82, 'obsidian_frame_br': 82,
    'obsidian_frame_top': 128, 'obsidian_frame_bottom': 128, 'obsidian_frame_left': 128, 'obsidian_frame_right': 128,
    'obsidian_reading_surface': 640, 'obsidian_party_endcap_compact': 200,
}

# Pet faces: (project, master view, centre x, centre y, square size) in the master's pixels.
PETS = {
    'wolf': ('mm8_wolf_texpass_claude', '01_front', 812, 500, 430),
    'imp': ('mm6_wdm_claude', '01_front', 505, 520, 250),
    'griffin': ('mm7_m258_claude', '01_front', 768, 350, 290),
    'devil': ('mm7_m178_claude', '01_front', 515, 215, 320),
    'earth': ('mm8_m504_claude', '01_front', 515, 190, 300),
}


def fit(image, longest):
    image = image.copy()
    if max(image.size) > longest:
        image.thumbnail((longest, longest), Image.LANCZOS)
    return image


def panel_nine_slice():
    """The basebar's panel (GameplayUiSkin renderPanel: obsidian_frame_* over obsidian_reading_surface) as one
    nine-slice image for CSS border-image: corners 164 px, edges 256 px, the surface under all of it."""
    corner, edge = 164, 256
    size = 2 * corner + edge
    canvas = Image.new('RGBA', (size, size))
    surface = Image.open(ICONS / 'obsidian_reading_surface.png').convert('RGBA').crop((0, 0, size - 40, size - 40))
    canvas.paste(surface, (20, 20))
    piece = lambda name: Image.open(ICONS / f'obsidian_frame_{name}.png').convert('RGBA')
    for name, pos in (('top', (corner, 0)), ('bottom', (corner, size - corner)), ('left', (0, corner)),
                      ('right', (size - corner, corner)), ('tl', (0, 0)), ('tr', (size - corner, 0)),
                      ('bl', (0, size - corner)), ('br', (size - corner, size - corner))):
        image = piece(name)
        canvas.alpha_composite(image, pos)
    canvas.save(ART / 'panel9.png', optimize=True)


def main():
    ART.mkdir(exist_ok=True)
    for name, longest in OBSIDIAN.items():
        image = Image.open(ICONS / f'{name}.png').convert('RGBA')
        fit(image, longest).save(ART / f'{name[9:]}.png', optimize=True)
    for pet, (project, view, cx, cy, size) in PETS.items():
        master = Image.open(CREATURES / project / 'references_hd' / f'{view}.png').convert('RGB')
        half = size // 2
        face = master.crop((cx - half, cy - half, cx + half, cy + half)).resize((192, 192), Image.LANCZOS)
        face.save(ART / f'pet_{pet}.jpg', quality=90)
    panel_nine_slice()
    for npc in ('npc15', 'npc07'):
        Image.open(HIRELINGS / f'{npc}.png').convert('RGB').save(ART / f'hireling_{npc}.jpg', quality=90)


if __name__ == '__main__':
    main()
