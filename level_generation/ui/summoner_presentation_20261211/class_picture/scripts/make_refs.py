"""Builds the Codex style references from the installed class pictures (128 x 128 RGBA).

refs/refs_class_icons.png: the 21 pictures other than the Summoner's stand-in, 4x upscaled, on a grey card.
refs/refs_heads.png: the head-type pictures (dark elf, dragon, minotaur), the closest in kind to a summoner group.
"""
import os

from PIL import Image

STUDY = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CLASSES = '/home/pjasicek/github/OpenYAMM/assets_dev/engine/hud_x2/menus/classes'
CARD = (52, 52, 58, 255)
ORDER = ['darkelf', 'dragon', 'minotaur', 'vampire', 'necromancer', 'sorcerer', 'druid', 'archer', 'cleric',
         'knight', 'monk', 'paladin', 'priest', 'ranger', 'thief', 'troll', 'seraphim', 'deathknight', 'shaman',
         'elementalist', 'peasant']


def sheet(names, cell, columns, path):
    rows = (len(names) + columns - 1) // columns
    card = Image.new('RGBA', (columns * cell, rows * cell), CARD)
    for i, name in enumerate(names):
        image = Image.open(os.path.join(CLASSES, name + '.png')).convert('RGBA')
        image = image.resize((cell - 16, cell - 16), Image.LANCZOS)
        card.alpha_composite(image, ((i % columns) * cell + 8, (i // columns) * cell + 8))
    card.convert('RGB').save(path)


def main():
    os.makedirs(os.path.join(STUDY, 'refs'), exist_ok=True)
    sheet(ORDER, 192, 7, os.path.join(STUDY, 'refs', 'refs_class_icons.png'))
    sheet(ORDER[:3], 512, 3, os.path.join(STUDY, 'refs', 'refs_heads.png'))


if __name__ == '__main__':
    main()
