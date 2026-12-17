"""Grid sheet from render_clips.py frames: one row per clip and view, n frames per row, labelled.

    clip_sheet.py <frames dir> <out.png> <clips comma list> <views comma list> <n> [--height 180]
"""
import os
import sys

from PIL import Image, ImageDraw

d, out, clips, views, n = sys.argv[1], sys.argv[2], sys.argv[3].split(','), sys.argv[4].split(','), int(sys.argv[5])
h = int(sys.argv[sys.argv.index('--height') + 1]) if '--height' in sys.argv else 180
rows = []
for clip in clips:
    for view in views:
        ims = [Image.open(os.path.join(d, f'{clip}_{view}_{i}.png')).convert('RGB') for i in range(n)]
        ims = [im.resize((int(im.width * h / im.height), h)) for im in ims]
        row = Image.new('RGB', (sum(im.width for im in ims) + 2 * (n - 1), h), (40, 40, 40))
        x = 0
        for i, im in enumerate(ims):
            row.paste(im, (x, 0))
            ImageDraw.Draw(row).text((x + 4, h - 14), f'{i}', fill=(20, 20, 20))
            x += im.width + 2
        ImageDraw.Draw(row).text((4, 3), f'{clip} ({view})', fill=(170, 0, 0))
        rows.append(row)
W = max(r.width for r in rows)
sheet = Image.new('RGB', (W, sum(r.height for r in rows) + 2 * (len(rows) - 1)), (40, 40, 40))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height + 2
sheet.save(out)
print(out, sheet.size)
