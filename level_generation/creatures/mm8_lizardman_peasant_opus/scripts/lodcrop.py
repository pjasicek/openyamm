"""lodcrop.py <sheet from lodshot.py, 1700 px> <out stem>: LOD1-3 side by side, large."""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); w = im.width // 4
for r in range(im.height // 1700):
    o = Image.new('RGB', (3 * w, 1500)); [o.paste(im.crop((l * w, r * 1700 + 200, (l + 1) * w, r * 1700 + 1700)), ((l - 1) * w, 0)) for l in (1, 2, 3)]; o.save(f'{sys.argv[2]}{r}.png')
