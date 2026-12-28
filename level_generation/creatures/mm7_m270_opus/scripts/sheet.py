"""sheet.py <out> <cols> <cell width> <x0,y0,x1,y1 as shares of the picture> <picture> ...: a contact sheet, each cell with its file name."""
import sys
from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); b = [float(q) for q in sys.argv[4].split(',')]; I = []
for f in sys.argv[5:]:
    i = Image.open(f).convert('RGB'); i = i.crop((int(b[0] * i.width), int(b[1] * i.height), int(b[2] * i.width), int(b[3] * i.height))); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), f.rsplit('/', 1)[-1], fill=(255, 255, 0)); I.append(i)
h = max(i.height for i in I); S = Image.new('RGB', (c * w, -(-len(I) // c) * h)); [S.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; S.save(o); print(o, S.size)
