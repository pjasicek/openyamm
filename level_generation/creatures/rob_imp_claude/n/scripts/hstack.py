"""Side-by-side montage of shots. Args: <out png> <png> ..."""
import sys
from PIL import Image
ims = [Image.open(p).convert('RGB') for p in sys.argv[2:]]
h = max(i.height for i in ims)
out = Image.new('RGB', (sum(i.width for i in ims), h), (24, 26, 30))
x = 0
for im in ims:
    out.paste(im, (x, 0)); x += im.width
out.save(sys.argv[1]); print('MONTAGE', sys.argv[1], out.size)
