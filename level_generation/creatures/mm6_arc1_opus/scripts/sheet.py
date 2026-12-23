"""sheet.py <out.png> <cols> <cell width> <crop x0,y0,x1,y1 as shares | full> <pictures ...>: contact sheet of game shots"""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); k = (0, 0, 1, 1) if sys.argv[4] == 'full' else tuple(map(float, sys.argv[4].split(','))); I = []
for f in sys.argv[5:]: i = Image.open(f).convert('RGB'); i = i.crop((int(i.width * k[0]), int(i.height * k[1]), int(i.width * k[2]), int(i.height * k[3]))); I.append(i.resize((w, round(w * i.height / i.width)), Image.LANCZOS))
h = I[0].height; s = Image.new('RGB', (c * w, -(-len(I) // c) * h)); [s.paste(i, (n % c * w, n // c * h)) for n, i in enumerate(I)]; s.save(o); print(o, s.size)
