"""Converts the class picture masters to runtime pictures and a size preview; installs the chosen ones on request
(the Summoner class picture's build_runtime.py, for three classes).

The runtime picture is 128 x 128 RGBA like the rest of assets_dev/engine/hud_x2/menus/classes/: the emblem cropped to
its alpha, scaled to 116 px on its longer side (the set's median) and centred. --install writes the chosen masters
(CHOSEN) to the game folder through a temp file and a rename (assets_dev files are hard-linked into mirrors), 0644.

    python3 -I build_runtime.py [--install]
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

STUDY = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CLASSES = '/home/pjasicek/github/OpenYAMM/assets_dev/engine/hud_x2/menus/classes'
STONE = (22, 30, 27, 255)
# Party creation at 1600 x 900 (design scale 1.875): 34, 28 and 20 design units.
SIZES = [64, 52, 38]
# The game file each class gets, from which master.
CHOSEN = {'barbarian.png': 'barbarian_axes.png', 'jarl.png': 'jarl_mace.png', 'marksman.png': 'marksman_target.png'}


def runtime_picture(master_path):
    image = Image.open(master_path).convert('RGBA')
    image = image.crop(image.getchannel('A').point(lambda a: 255 if a > 16 else 0).getbbox())
    fit = 116 / max(image.size)
    image = image.resize((round(image.width * fit), round(image.height * fit)), Image.LANCZOS)
    runtime = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    runtime.alpha_composite(image, ((128 - image.width) // 2, (128 - image.height) // 2))
    return runtime


def size_preview(candidates, path):
    """The candidates (named), then the knight's and archer's pictures and the other installed ones, at the three
    in-game sizes on the dark stone colour."""
    skip = set(CHOSEN)
    others = [(os.path.basename(p)[:-4], Image.open(p).convert('RGBA'))
              for p in sorted(glob.glob(os.path.join(CLASSES, '*.png'))) if os.path.basename(p) not in skip]
    pictures = list(candidates) + others
    cell = SIZES[0] + 22
    sheet = Image.new('RGBA', (len(pictures) * cell + 24, sum(s + 12 for s in SIZES) + 40), STONE)
    draw = ImageDraw.Draw(sheet)
    for i, (name, picture) in enumerate(pictures):
        y = 12
        x0 = 12 + i * cell
        for size in SIZES:
            sheet.alpha_composite(picture.resize((size, size), Image.LANCZOS), (x0 + (cell - 12 - size) // 2, y))
            y += size + 12
        draw.text((x0, y), name[:12], fill=(200, 200, 190, 255))
    sheet.save(path)


def install(name, master):
    source = os.path.join(STUDY, 'runtime_x2', master)
    target = os.path.join(CLASSES, name)
    temp = target + '.tmp_advanced'
    with open(source, 'rb') as f:
        data = f.read()
    with open(temp, 'wb') as f:
        f.write(data)
    os.chmod(temp, 0o644)
    os.replace(temp, target)
    print('installed', target, 'from', master)


def main():
    os.makedirs(os.path.join(STUDY, 'runtime_x2'), exist_ok=True)
    os.makedirs(os.path.join(STUDY, 'previews'), exist_ok=True)
    candidates = []
    for path in sorted(glob.glob(os.path.join(STUDY, 'masters', '*.png'))):
        picture = runtime_picture(path)
        picture.save(os.path.join(STUDY, 'runtime_x2', os.path.basename(path)))
        candidates.append((os.path.basename(path)[:-4], picture))
    size_preview(candidates, os.path.join(STUDY, 'previews', 'sizes_in_game.png'))
    if '--install' in sys.argv:
        for name, master in CHOSEN.items():
            install(name, master)


if __name__ == '__main__':
    main()
