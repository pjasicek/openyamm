"""Two-by-two sheet of the same crop from four images, labelled. Usage: grid_sheet.py <out> x0 y0 x1 y1 scale png x4"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, x0, y0, x1, y1, scale = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6])
paths = sys.argv[7:11]
w, h = int((x1 - x0) * scale), int((y1 - y0) * scale)
sheet = Image.new('RGB', (2 * w + 6, 2 * h + 6), (40, 40, 40))
for i, p in enumerate(paths):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    tile = bg.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS).convert('RGB')
    ImageDraw.Draw(tile).text((6, h - 16), f'{Path(p).parent.name}/{Path(p).name}', fill=(255, 255, 0))
    sheet.paste(tile, ((i % 2) * (w + 6), (i // 2) * (h + 6)))
sheet.save(out)
