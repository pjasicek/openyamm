"""For each view in a tier, crop base | master | fill map around the largest dropped piece (padded, 2x).

Usage: python3 fillcrops.py <tier_dir> <base_dir> <out_dir>
"""
import json
import os
import sys

from PIL import Image


def on_grey(im):
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im.convert('RGBA')).convert('RGB')


def main():
    tier, base, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    fit = json.load(open(os.path.join(tier, 'outline_fit.json')))
    for v in fit['views']:
        name = v['view']
        box = v['conform']['largest_dropped']['box']
        pad = 60
        x0 = max(0, box[0] - pad)
        y0 = max(0, box[1] - pad)
        x1 = min(1536, box[2] + pad)
        y1 = min(1024, box[3] + pad)
        imgs = [on_grey(Image.open(os.path.join(base, name))),
                on_grey(Image.open(os.path.join(tier, name))),
                Image.open(os.path.join(tier, v['conform']['fill_map'])).convert('RGB')]
        tiles = [i.crop((x0, y0, x1, y1)) for i in imgs]
        s = 2 if (x1 - x0) < 300 else 1
        tiles = [t.resize((t.width * s, t.height * s), Image.NEAREST) for t in tiles]
        w = sum(t.width for t in tiles) + 16
        sheet = Image.new('RGB', (w, tiles[0].height), (40, 40, 40))
        x = 0
        for t in tiles:
            sheet.paste(t, (x, 0))
            x += t.width + 8
        sheet.save(os.path.join(out, 'fill_' + name))
        print(name, box)


if __name__ == '__main__':
    main()
