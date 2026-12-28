"""stack.py <out.png> <height of one row> <picture,...> [crop rows]: pictures one above the other with their names."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; out, h = sys.argv[1], int(sys.argv[2]); ims = []
for f in sys.argv[3].split(','):
    q = Path(f) if f.startswith('/') else P / f; im = Image.open(q).convert('RGB'); k = h / 400; im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), q.stem, fill=(255, 255, 0)); ims.append(im)
W = max(i.width for i in ims); o = Image.new('RGB', (W, sum(i.height for i in ims)), (25, 25, 25)); y = 0
for i in ims: o.paste(i, (0, y)); y += i.height
o.save(P / out); print(P / out, o.size)
