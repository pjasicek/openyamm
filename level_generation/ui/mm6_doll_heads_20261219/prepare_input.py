"""Qwen inputs for one MM6 doll: the body's top rows and the portrait, both 4x on flat grey 128.

usage: python prepare_input.py <set> <portrait> <out dir> [--top-rows N]   e.g. grla girla01 work/girla
"""
import argparse
import os

from PIL import Image

ENGINE_ICONS = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'assets_dev', 'engine', 'icons_x2')
# DOLL_LAYERS: a folder with the doll layers to work on (pad_top.py's), instead of the installed ones.
ICONS = os.environ.get('DOLL_LAYERS') or ENGINE_ICONS


def on_grey(name, box=None, folder=None):
    image = Image.open(os.path.join(folder or ICONS, name + '.png')).convert('RGBA')
    if box:
        image = image.crop(box)
    canvas = Image.new('RGBA', image.size, (128, 128, 128, 255))
    canvas.alpha_composite(image)
    return canvas.convert('RGB').resize((image.width * 4, image.height * 4), Image.LANCZOS)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('set')
    parser.add_argument('portrait')
    parser.add_argument('out')
    parser.add_argument('--top-rows', type=int, default=300)
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    body = Image.open(os.path.join(ICONS, args.set + 'bod.png'))
    on_grey(args.set + 'bod', (0, 0, body.width, args.top_rows)).save(os.path.join(args.out, 'in_doll.png'))
    on_grey(args.portrait, folder=ENGINE_ICONS).save(os.path.join(args.out, 'in_face.png'))


if __name__ == '__main__':
    main()
