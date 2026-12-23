"""crops.py <out.png> <w> <cols> <run/shot:x0,y0,x1,y1> ...: enlarged cut-outs of game shots, side by side."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; w, n = int(sys.argv[2]), int(sys.argv[3]); ims = []
for s in sys.argv[4:]:
    f, b = s.rsplit(':', 1); b = [int(x) for x in b.split(',')]; im = Image.open(P / 'review/ingame' / (f + '.png')).convert('RGB').crop(b).resize((w, round(w * (b[3] - b[1]) / (b[2] - b[0]))), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f, fill=(255, 255, 120), font_size=22); ims.append(im)
h = max(i.height for i in ims); o = Image.new('RGB', (n * w, -(-len(ims) // n) * h)); [o.paste(im, (i % n * w, i // n * h)) for i, im in enumerate(ims)]; o.save(P / 'review' / sys.argv[1]); print(P / 'review' / sys.argv[1], o.size)
