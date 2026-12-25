"""zoom.py <out.png> <view_px> <level> <x0,y0,x1,y1 in 0..1 of the picture> <enlarge> <tag> ...: the same piece of a film from several candidates"""
import sys; from pathlib import Path; from PIL import Image
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, v, l, b, k, *tags = sys.argv[1:]; b = [float(x) for x in b.split(',')]; k = int(k); im = []
for t in tags: t, _, q = t.partition(':'); i = Image.open(D / t / f'{v}_L{q or l}.png').convert('RGB'); w, h = i.size; i = i.crop([int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)]); im.append(i.resize((i.width * k, i.height * k), Image.LANCZOS))
o = Image.new('RGB', (sum(i.width + 6 for i in im), im[0].height)); x = 0
for i in im: o.paste(i, (x, 0)); x += i.width + 6
o.save(out); print(out, o.size)
