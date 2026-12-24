"""gridcrop.py image out x0,y0,x1,y1 step [res]: enlarged crop with a pixel grid, for reading landmarks off a master"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; a = sys.argv; x0, y0, x1, y1 = map(int, a[3].split(',')); st = int(a[4]); R = int(a[5]) if len(a) > 5 else 1400
i = Image.open(P / a[1]).convert('RGBA'); i = Image.alpha_composite(Image.new('RGBA', i.size, (110, 110, 110, 255)), i).convert('RGB').crop((x0, y0, x1, y1)); z = R / (x1 - x0); i = i.resize((R, int((y1 - y0) * z)), Image.LANCZOS); g = ImageDraw.Draw(i)
for q in range(-(-x0 // st) * st, x1, st): X = (q - x0) * z; g.line([(X, 0), (X, i.height)], fill=(90, 130, 220)); g.text((X + 2, 2), str(q), fill=(255, 255, 0))
for q in range(-(-y0 // st) * st, y1, st): Y = (q - y0) * z; g.line([(0, Y), (R, Y)], fill=(90, 130, 220)); g.text((2, Y + 1), str(q), fill=(255, 255, 0))
i.save(P / a[2])
