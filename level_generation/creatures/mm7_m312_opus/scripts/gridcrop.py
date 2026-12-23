"""Crop of a picture with a pixel grid for reading landmarks: gridcrop.py in out x0 y0 x1 y1 step scale"""
import sys
from PIL import Image, ImageDraw
a = sys.argv; x0, y0, x1, y1, st, S = map(int, a[3:9]); im = Image.open(a[1]).convert('RGB').crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.LANCZOS); g = ImageDraw.Draw(im)
for x in range((x0 + st - 1) // st * st, x1, st): g.line([((x - x0) * S, 0), ((x - x0) * S, im.height)], fill=(0, 255, 255), width=1); g.text(((x - x0) * S + 2, 2), str(x), fill=(255, 255, 0))
for y in range((y0 + st - 1) // st * st, y1, st): g.line([(0, (y - y0) * S), (im.width, (y - y0) * S)], fill=(0, 255, 255), width=1); g.text((2, (y - y0) * S + 2), str(y), fill=(255, 255, 0))
im.save(a[2])
