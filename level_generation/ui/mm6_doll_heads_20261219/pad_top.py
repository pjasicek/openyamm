"""Copy a doll's installed layers into a work folder, the body with --pad empty rows on top for a taller head.

usage: python pad_top.py <set> <out dir> [--pad 24]

The body origin's y in character_data.txt then moves up by pad/2 (logical pixels) when the result is installed;
work on the copies with DOLL_LAYERS=<out dir> (merge_head.py, prepare_input.py) and poses.py --body-point.
"""
import argparse
import os
import shutil

from PIL import Image

ICONS = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'assets_dev', 'engine', 'icons_x2')
ARMS = ['lhd', 'lho', 'lhu', 'rhb', 'rhd', 'rhu']

parser = argparse.ArgumentParser()
parser.add_argument('set')
parser.add_argument('out')
parser.add_argument('--pad', type=int, default=24)
args = parser.parse_args()
os.makedirs(args.out, exist_ok=True)
body = Image.open(os.path.join(ICONS, args.set + 'bod.png')).convert('RGBA')
padded = Image.new('RGBA', (body.width, body.height + args.pad))
padded.paste(body, (0, args.pad))
padded.save(os.path.join(args.out, args.set + 'bod.png'))
for arm in ARMS:
    shutil.copy2(os.path.join(ICONS, args.set + arm + '.png'), args.out)
print(body.size, '->', padded.size)
