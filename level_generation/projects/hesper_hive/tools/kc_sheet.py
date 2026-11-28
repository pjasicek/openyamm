"""Lane KC: line-up sheets of kc_render.py tiles, one row per family, labelled; optional before/after pairs.

    kc_sheet.py <out.jpg> <before png dir> [--after <png dir>] [--tile 220]
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FAMILIES = [
    ('Kreegan castes', ['HH Kreegan A', 'HH Kreegan B', 'HH Kreegan C', 'HH Kennelmaster Vharg']),
    ('Pit Lords and lords', ['HH Pit Lord A', 'HH Pit Lord B', 'HH Pit Lord C', 'HH Ossuary Tyrant',
                             'HH Sin-Harvester']),
    ('Hounds', ['HH Hound A', 'HH Hound B', 'HH Hound C', 'HH Ashjaw', 'HH Hound D', 'HH Three-Jaws']),
    ('Cinderlings', ['HH Cinderling A', 'HH Cinderling B', 'HH Cinderling C', 'HH Crucible Mother']),
    ('Pyre-Gogs', ['HH Pyre-Gog A', 'HH Pyre-Gog B', 'HH Pyre-Gog C', 'HH High Pyre']),
    ('Brood', ['HH Brood A', 'HH Brood B', 'HH Brood C', 'HH Brood D', 'HH Brood Mother', 'HH Egg Cluster A']),
    ('Bile Bloats', ['HH Bile Bloat A', 'HH Bile Bloat B', 'HH Bile Bloat C', 'HH The Swollen']),
    ('Gullet Maw, ganglia, pods', ['HH Gullet Maw', 'HH Ganglion A', 'HH Spawn Pod 1']),
    ('Crawlers', ['HH Crawler A', 'HH Crawler B', 'HH Crawler C']),
    ('Gloamers', ['HH Gloamer A', 'HH Gloamer B', 'HH Gloamer C']),
    ('Ashkites', ['HH Ashkite A', 'HH Ashkite B', 'HH Ashkite C']),
    ('Machines (Ancient)', ['HH Machine A', 'HH Machine B', 'HH Machine C', 'HH Grafted Custodian']),
]
SHORT = {'HH Kreegan A': 'Drudge', 'HH Kreegan B': 'Trooper', 'HH Kreegan C': 'Overseer',
         'HH Kennelmaster Vharg': 'Vharg', 'HH Hound D': 'Cerberus'}


def font(size):
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                 '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def tile(directory, name, width):
    path = Path(directory) / (name.replace(' ', '_') + '.png')
    if not path.exists():
        return None
    image = Image.open(path).convert('RGB')
    return image.resize((width, int(image.height * width / image.width)), Image.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out')
    parser.add_argument('before')
    parser.add_argument('--after')
    parser.add_argument('--tile', type=int, default=220)
    parser.add_argument('--families', nargs='*')
    args = parser.parse_args()
    families = [f for f in FAMILIES if not args.families or f[0] in args.families]
    width = args.tile
    height = int(width * 1.25)
    columns = max(len(names) for _, names in families)
    label = 30
    rows_per = 2 if args.after else 1
    side = 70 if args.after else 0
    sheet = Image.new('RGB', (side + columns * width, sum(label + rows_per * height for _ in families)), (14, 12, 12))
    draw = ImageDraw.Draw(sheet)
    big, small = font(20), font(14)
    y = 0
    for family, names in families:
        draw.text((8, y + 5), family, fill=(235, 220, 200), font=big)
        y += label
        for row, directory in enumerate([args.before] + ([args.after] if args.after else [])):
            if args.after:
                draw.text((8, y + row * height + height // 2 - 8), ('before', 'after')[row], fill=(200, 190, 180),
                          font=small)
            for column, name in enumerate(names):
                image = tile(directory, name, width)
                kept = image is None and row == 1
                if kept:
                    image = tile(args.before, name, width)
                if image is None:
                    continue
                x = side + column * width
                sheet.paste(image, (x, y + row * height))
                text = SHORT.get(name, name.removeprefix('HH '))
                draw.rectangle((x, y + row * height, x + width - 1, y + row * height + 19), fill=(0, 0, 0))
                draw.text((x + 5, y + row * height + 2), text + (' (kept)' if kept else ''), fill=(240, 235, 225),
                          font=small)
        y += rows_per * height
    sheet.save(args.out, quality=88)
    print('SHEET', args.out, sheet.size)


if __name__ == '__main__':
    main()
