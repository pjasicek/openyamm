"""Converts the Summoner class picture master to the runtime picture and a size preview; installs it on request.

The runtime picture is 128 x 128 RGBA like the rest of assets_dev/engine/hud_x2/menus/classes/: the emblem cropped to
its alpha, scaled to 116 px on its longer side (the set's median, as level_generation/ui/maw_class_icons_20261025)
and centred. --install writes it to the game folder through a temp file and a rename (assets_dev files are
hard-linked into mirrors), mode 0644.

    python3 -I build_runtime.py [master name, default summoner.png] [--install]
"""
import glob
import os
import sys

from PIL import Image

STUDY = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CLASSES = '/home/pjasicek/github/OpenYAMM/assets_dev/engine/hud_x2/menus/classes'
STONE = (22, 30, 27, 255)
# Party creation at 1600 x 900 (design scale 1.875): 34, 28 and 20 design units.
SIZES = [64, 52, 38]


def runtime_picture(master_path):
    image = Image.open(master_path).convert('RGBA')
    image = image.crop(image.getchannel('A').point(lambda a: 255 if a > 16 else 0).getbbox())
    fit = 116 / max(image.size)
    image = image.resize((round(image.width * fit), round(image.height * fit)), Image.LANCZOS)
    runtime = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    runtime.alpha_composite(image, ((128 - image.width) // 2, (128 - image.height) // 2))
    return runtime


def size_preview(candidates, path):
    """The candidates and every installed class picture at the three in-game sizes on the dark stone colour."""
    others = [p for p in sorted(glob.glob(os.path.join(CLASSES, '*.png'))) if not p.endswith('/summoner.png')]
    pictures = list(candidates) + [Image.open(p).convert('RGBA') for p in others]
    cell = SIZES[0] + 12
    sheet = Image.new('RGBA', (len(pictures) * cell + 24, sum(s + 12 for s in SIZES) + 24), STONE)
    for i, picture in enumerate(pictures):
        y = 12
        for size in SIZES:
            sheet.alpha_composite(picture.resize((size, size), Image.LANCZOS),
                                  (12 + i * cell + (cell - 12 - size) // 2, y))
            y += size + 12
    sheet.save(path)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    install = '--install' in sys.argv
    os.makedirs(os.path.join(STUDY, 'runtime_x2'), exist_ok=True)
    os.makedirs(os.path.join(STUDY, 'previews'), exist_ok=True)
    if args:
        names = args
    else:
        names = ['summoner.png']
    candidates = []
    for name in names:
        picture = runtime_picture(os.path.join(STUDY, 'masters', name))
        out = os.path.join(STUDY, 'runtime_x2', name)
        picture.save(out)
        candidates.append(picture)
        print('wrote', out)
    size_preview(candidates, os.path.join(STUDY, 'previews', 'sizes_in_game.png'))
    if install:
        source = os.path.join(STUDY, 'runtime_x2', 'summoner.png')
        target = os.path.join(CLASSES, 'summoner.png')
        temp = target + '.tmp_summoner'
        with open(source, 'rb') as f:
            data = f.read()
        with open(temp, 'wb') as f:
            f.write(data)
        os.chmod(temp, 0o644)
        os.replace(temp, target)
        print('installed', target)


if __name__ == '__main__':
    main()
