"""Contact sheet: PNGs in a grid, each scaled to a square-ish tile, labelled with its file name.
Args: <out png> <columns> <tile px> <png> [<png> ...]"""
import os
import sys

from PIL import Image, ImageDraw

out, cols, tile = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = sys.argv[4:]
rows = (len(paths) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tile + 4 * (cols - 1), rows * tile + 4 * (rows - 1)), (0, 0, 0))
for k, p in enumerate(paths):
    im = Image.open(p).convert('RGB')
    im.thumbnail((tile, tile))
    ImageDraw.Draw(im).text((6, 4), os.path.basename(p), fill=(255, 255, 0))
    r, c = divmod(k, cols)
    sheet.paste(im, (c * (tile + 4), r * (tile + 4)))
sheet.save(out)
print(out, sheet.size)
