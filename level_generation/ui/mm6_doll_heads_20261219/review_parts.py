"""One review sheet of a doll's pieces: each part original (git main) beside the installed one, and the three poses.

usage: python review_parts.py <character row> <out.png>
"""
import sys

from PIL import Image, ImageDraw

import conform
import poses

ROLES = [('bod', 'Body'), ('rhd', 'R · Open'), ('rhu', 'R · Holding'), ('rhb', 'R · Fingers'),
         ('lho', 'L · Open'), ('lhd', 'L · Shield'), ('lhu', 'L · Grip')]
BG = (58, 54, 50, 255)
row, out = int(sys.argv[1]), sys.argv[2]
names = poses.assets(row)
installed = lambda asset: Image.open(f'{poses.REPO}/assets_dev/engine/icons_x2/{asset}.png').convert('RGBA')


def tile(image, zoom):
    back = Image.new('RGBA', image.size, BG)
    back.alpha_composite(image)
    return back.resize((image.width * zoom, image.height * zoom), Image.Resampling.NEAREST)


pieces = []
for key, role in ROLES:
    asset = names[key]
    zoom = 1 if key == 'bod' else 2
    pieces.append((f'{role}  ({asset})', tile(conform.original(asset), zoom), tile(installed(asset), zoom)))
poses.BODY_POINT = conform.original_points(row)
points = poses.geometry(row)
shots = []
for pose, keys in poses.POSES.items():
    for label, load in (('Original', conform.original), ('neu', installed)):
        canvas = Image.new('RGBA', (350, 756), BG)
        for key in ('bod',) + keys:
            canvas.alpha_composite(load(names[key]), (points[key][0] * 2, points[key][1] * 2))
        shots.append((f'Pose {pose} {label}', canvas))
width = sum(max(a.width, b.width) * 2 + 30 for _, a, b in pieces[:1]) + sum(
    max(a.width, b.width) * 2 + 30 for _, a, b in pieces[1:4]) + 20
height_parts = max(max(a.height, b.height) for _, a, b in pieces) + 40
sheet = Image.new('RGB', (max(width, 6 * 360 + 20), height_parts * 2 + 800), (28, 28, 28))
draw = ImageDraw.Draw(sheet)
x, y = 10, 10
for i, (label, a, b) in enumerate(pieces):
    if i == 4:
        x, y = 10 + pieces[0][1].width * 2 + 30, y + max(p[1].height for p in pieces[1:4]) + 50
    draw.text((x, y), label + '   alt | neu', fill='white')
    sheet.paste(a, (x, y + 18))
    sheet.paste(b, (x + a.width + 8, y + 18))
    x += a.width + b.width + 30
y = max(pieces[0][1].height + 40, y + max(p[1].height for p in pieces[4:]) + 40)
x = 10
for label, canvas in shots:
    draw.text((x, y), label, fill='white')
    sheet.paste(canvas, (x, y + 18))
    x += 360
sheet = sheet.crop((0, 0, sheet.width, y + 18 + 756 + 10))
sheet.save(out)
print(sheet.size)
