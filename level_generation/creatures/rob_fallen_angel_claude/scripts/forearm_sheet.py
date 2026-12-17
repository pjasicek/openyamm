"""Forearm fix: a labelled sheet of PNGs. Usage: forearm_sheet.py <out png> <columns> <cell px> <title> <png>...
A missing PNG leaves a grey cell. The label of each cell is its file stem."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, cols, cell, title = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
files = sys.argv[5:]
rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cell, rows * (cell + 22) + 26), (40, 40, 44))
d = ImageDraw.Draw(sheet)
d.text((6, 6), title, fill=(255, 255, 255))
for i, f in enumerate(files):
    x, y = (i % cols) * cell, 26 + (i // cols) * (cell + 22)
    if Path(f).exists():
        sheet.paste(Image.open(f).convert('RGB').resize((cell, cell), Image.LANCZOS), (x, y + 22))
    d.text((x + 4, y + 4), Path(f).stem[-60:], fill=(230, 230, 120))
sheet.save(out)
print('SHEET', out, sheet.size)
