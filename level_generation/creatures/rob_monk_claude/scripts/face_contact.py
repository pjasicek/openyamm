"""T2R face graft: contact sheet of references_hd/head_renders/*.png on grey (names under each tile).
Usage: face_contact.py <dir> <out png> [tile 300]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

d, out = Path(sys.argv[1]), sys.argv[2]
tile = int(sys.argv[3]) if len(sys.argv) > 3 else 300
files = sorted(p for p in d.glob('*.png') if p.name != Path(out).name)
cols = 4
rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGBA', (cols * tile, rows * (tile + 16)), (70, 72, 78, 255))
for i, p in enumerate(files):
    im = Image.open(p).convert('RGBA').resize((tile, tile), Image.LANCZOS)
    x, y = (i % cols) * tile, (i // cols) * (tile + 16)
    sheet.alpha_composite(im, (x, y))
    ImageDraw.Draw(sheet).text((x + 4, y + tile + 2), p.stem, fill=(255, 255, 255, 255))
sheet.convert('RGB').save(out)
print('wrote', out)
