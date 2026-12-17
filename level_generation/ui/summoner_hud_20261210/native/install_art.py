"""Install the pet HUD's art (devdocs/plans/summoner_implementation/PHASE5_HUD.md) as Obsidian HUD sources.

The accepted G4 pieces (art/g4/*.png, true alpha, 4.5 px per HUD unit) go to assets_source/engine/icons_x2 as
obsidian_pet_<name>.png, unchanged; the pets' faces are cut from the installed pets' HD masters (the crops of
prepare_art.py) as obsidian_pet_face_<pet>.png. Then cook them for the desktop:

    python3 level_generation/ui/summoner_hud_20261210/native/install_art.py
    python3 tools/cook_ui_textures.py
"""
import os
from pathlib import Path
import shutil

from PIL import Image

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
REPO = HERE.parents[3]
ICONS = REPO / 'assets_source/engine/icons_x2'
CREATURES = REPO / 'level_generation/creatures'

PIECES = ['panel', 'pillar', 'compass', 'grid', 'rim_normal', 'rim_lit', 'rim_pressed', 'glyph_attack',
          'glyph_defend', 'glyph_stay', 'glyph_follow', 'glyph_recall', 'glyph_aggressive']

# Pet faces: (project, master view, centre x, centre y, square size) in the master's pixels, as prepare_art.py. The
# imp, the devil and the Archdevil are Rise of Baa's since the Fiend took its own rows (2026-12-11); before, mm6_wdm
# and mm7_m178.
FACES = {
    'wolf': ('mm8_wolf_texpass_claude', '01_front', 812, 500, 430),
    'imp': ('rob_imp_claude', '01_front', 765, 330, 290),
    'griffin': ('mm7_m258_claude', '01_front', 768, 350, 290),
    'devil': ('rob_devil_claude', '01_front', 512, 180, 340),
    'earth': ('mm8_m504_claude', '01_front', 515, 190, 300),
    'archdevil': ('rob_archdevil_claude', '01_front', 512, 180, 340),
    'bear': ('rob_bear_claude', '01_front', 770, 320, 400),
}
FACE_SIZE = 192


def install(image, name):
    target = ICONS / f'obsidian_pet_{name}.png'
    image.save(target, optimize=True)
    os.chmod(target, 0o644)
    print(target.relative_to(REPO))


def main():
    for piece in PIECES:
        target = ICONS / f'obsidian_pet_{piece}.png'
        shutil.copyfile(STUDY / 'art/g4' / f'{piece}.png', target)
        os.chmod(target, 0o644)
        print(target.relative_to(REPO))
    for pet, (project, view, cx, cy, size) in FACES.items():
        master = Image.open(CREATURES / project / 'references_hd' / f'{view}.png').convert('RGB')
        half = size // 2
        face = master.crop((cx - half, cy - half, cx + half, cy + half)).resize((FACE_SIZE, FACE_SIZE), Image.LANCZOS)
        install(face, f'face_{pet}')


if __name__ == '__main__':
    main()
