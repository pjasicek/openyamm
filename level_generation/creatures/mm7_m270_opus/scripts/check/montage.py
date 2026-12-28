"""montage.py <out.png> <columns> <cell width> <x0,y0,x1,y1 in shares> <picture> ...: contact sheet, cut before shrinking"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); b = [float(x) for x in sys.argv[4].split(',')]; t = []
for f in sys.argv[5:]:
    i = Image.open(f).convert('RGB'); i = i.crop((int(b[0] * i.width), int(b[1] * i.height), int(b[2] * i.width), int(b[3] * i.height))); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((5, 5), Path(f).parent.name + '/' + Path(f).stem, fill=(255, 255, 0)); t.append(i)
h = max(i.height for i in t); s = Image.new('RGB', (c * w, -(-len(t) // c) * h)); [s.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(t)]; s.save(o)
