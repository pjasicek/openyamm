"""Comparison sheet for one MM6 doll, headed MM6 | MMMerge | OpenYAMM, each in pose A.

usage: python compare_sheet.py <row> <out.png> [--new <layer dir>] [--old-commit 57ca766bf1]

MM6 is the body of the user's own MM6 `icons.lod` (`work/mm6_orig/<name>bod.png`, backdrop in the colour of its corner
pixel: magenta, malec's cyan), enlarged without smoothing. The arm on the viewer's right is a layer of its own in MM6
(`<name>arm1`/`arm2`) and is left out. MMMerge is the doll as the old commit installed it, OpenYAMM the layers in --new
(default: the installed ones in assets_dev). Both stand on the MMerge placement (the outline stays the MMerge
doll's), cropped to their figure and scaled to the same height. The user wants this sheet for every new doll.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_doll  # noqa: E402
import conform  # noqa: E402
import poses  # noqa: E402

HERE = Path(__file__).resolve().parent
HEIGHT = 1000
MARGIN = 13
BACKDROP = (52, 48, 44)
SHEET = (18, 18, 18)
LABEL = (230, 200, 60)


def mm6_picture(name):
    rgb = np.asarray(Image.open(HERE / 'work' / 'mm6_orig' / f'{name}.png').convert('RGB'))
    backdrop = np.abs(rgb.astype(int) - rgb[0, 0]).max(2) < 40
    rgba = np.dstack([rgb, np.where(backdrop, 0, 255).astype(np.uint8)])
    return Image.fromarray(rgba, 'RGBA'), Image.NEAREST


def doll_picture(row, layer_dir):
    names = poses.assets(row)
    poses.BODY_POINT = conform.original_points(row)
    points = poses.geometry(row)
    layers = check_doll.load(layer_dir, names)
    canvas = Image.new('RGBA', check_doll.SIZE)
    for key in ('bod',) + poses.POSES['A']:
        canvas.alpha_composite(Image.fromarray(check_doll.place(layers[key], points[key]).astype(np.uint8), 'RGBA'))
    return canvas, Image.LANCZOS


def old_layers(row, commit, folder):
    for name in set(poses.assets(row).values()):
        blob = subprocess.run(['git', 'show', f'{commit}:assets_dev/engine/icons_x2/{name}.png'], cwd=poses.REPO,
                              capture_output=True, check=True).stdout
        (Path(folder) / f'{name}.png').write_bytes(blob)


def tile(picture, resample):
    figure = picture.crop(picture.getchannel('A').getbbox())
    inner = HEIGHT - 2 * MARGIN
    figure = figure.resize((round(figure.width * inner / figure.height), inner), resample)
    out = Image.new('RGBA', (figure.width + 2 * MARGIN, HEIGHT), BACKDROP + (255,))
    out.alpha_composite(figure, (MARGIN, MARGIN))
    return out.convert('RGB')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('out')
    parser.add_argument('--new', default=str(poses.ICONS))
    parser.add_argument('--old-commit', default='57ca766bf1')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        old_layers(args.row, args.old_commit, folder)
        tiles = [('MM6', tile(*mm6_picture(poses.assets(args.row)['bod']))),
                 ('MMMerge', tile(*doll_picture(args.row, folder))),
                 ('OpenYAMM', tile(*doll_picture(args.row, args.new)))]
    width = sum(t.width for _, t in tiles) + 40 * (len(tiles) - 1) + 40
    sheet = Image.new('RGB', (width, HEIGHT + 50), SHEET)
    draw = ImageDraw.Draw(sheet)
    x = 20
    for label, picture in tiles:
        sheet.paste(picture, (x, 40))
        draw.text((x, 13), label, fill=LABEL)
        x += picture.width + 40
    sheet.save(args.out)
    print(args.out, sheet.size)


if __name__ == '__main__':
    main()
