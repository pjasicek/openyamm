"""Enlarge Maestro stand frames (frame a, given views) side by side for reading colours by eye, with a pixel grid.

    enlarge_views.py <out.png> <scale> <frame.png> [<frame.png> ...]
"""
import sys

from PIL import Image, ImageDraw

out, scale = sys.argv[1], int(sys.argv[2])
frames = [Image.open(p).convert('RGBA') for p in sys.argv[3:]]
w = sum(f.width for f in frames) * scale + 10 * (len(frames) - 1)
h = max(f.height for f in frames) * scale
sheet = Image.new('RGB', (w, h), (96, 96, 96))
draw = ImageDraw.Draw(sheet)
x = 0
for f in frames:
    big = f.resize((f.width * scale, f.height * scale), Image.NEAREST)
    sheet.paste(big, (x, 0), big)
    for gx in range(0, f.width, 20):
        draw.line([(x + gx * scale, 0), (x + gx * scale, h)], fill=(0, 160, 255))
        draw.text((x + gx * scale + 2, 2), str(gx), fill=(255, 255, 0))
    for gy in range(0, f.height, 20):
        draw.line([(x, gy * scale), (x + f.width * scale, gy * scale)], fill=(0, 160, 255))
        draw.text((x + 2, gy * scale + 2), str(gy), fill=(255, 255, 0))
    x += f.width * scale + 10
sheet.save(out)
print('WROTE', out, sheet.size)
