"""Strip of one native group's frames for one view (bottom-aligned on grey). Args: <set dir> <group> <view> <out png>
[scale]"""
import sys
from pathlib import Path
from PIL import Image
d, g, v, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
s = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5
files = sorted(p for p in (d / g).glob('*.png') if p.stem.endswith(v))
ims = [Image.open(p).convert('RGBA') for p in files]
ims = [i.resize((int(i.width * s), int(i.height * s)), Image.NEAREST) for i in ims]
h = max(i.height for i in ims)
o = Image.new('RGBA', (sum(i.width + 8 for i in ims), h), (150, 150, 150, 255))
x = 0
for i in ims:
    o.alpha_composite(i, (x, h - i.height)); x += i.width + 8
o.convert('RGB').save(out); print('STRIP', out, len(ims), o.size)
