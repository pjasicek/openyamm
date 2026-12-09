"""Clay renders of every downloaded Smart Topology model without one (review/plain/<d>_*.png, through
tools/heavy.sh 16), then a sheet: the Meshy master beside its three clay views.
Usage: python3 -I scripts/plain_sheet.py <out.png> [<design> ...]"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
CELL = 200


def main():
    out, names = sys.argv[1], sys.argv[2:] or list(DESIGNS)
    rows = []
    for d in names:
        glb = os.path.join(HERE, 'meshy', 'meshy', f'{d}_st_v1', 'model_urls_glb.glb')
        if not os.path.exists(glb):
            continue
        prefix = os.path.join(HERE, 'review', 'plain', d)
        if not os.path.exists(prefix + '_above.png'):
            subprocess.run([os.path.join(REPO, 'tools', 'heavy.sh'), '16', 'blender', '--background', '--python',
                            os.path.join(HERE, 'scripts', 'review_render.py'), '--', glb, prefix, 'plain'],
                           capture_output=True)
        rows.append(d)
    sheet = Image.new('RGB', (CELL * 4, (CELL + 16) * len(rows)), (50, 50, 50))
    draw = ImageDraw.Draw(sheet)
    for r, d in enumerate(rows):
        y = r * (CELL + 16)
        draw.text((4, y + 2), d, fill=(255, 255, 255))
        images = [os.path.join(HERE, 'meshy', d, 'references_hd', '00_three_quarter.png')] + \
            [os.path.join(HERE, 'review', 'plain', f'{d}_{v}.png') for v in ('above', 'three_quarter', 'low')]
        for c, path in enumerate(images):
            if os.path.exists(path):
                im = Image.open(path).convert('RGBA')
                im.thumbnail((CELL, CELL))
                sheet.paste(im, (c * CELL, y + 16), im)
    sheet.save(out)
    print(len(rows), 'rows ->', out)


main()
