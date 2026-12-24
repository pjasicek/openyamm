#!/usr/bin/env python3
"""Contact sheet of previews: python3 -I sheet.py <out.jpg> <columns> <width> <png>..."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, columns, width, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
height = round(width * 900 / 1200)
sheet = Image.new('RGB', (columns * width, -(-len(files) // columns) * (height + 18)), '#222')
draw = ImageDraw.Draw(sheet)
for i, file in enumerate(files):
    x, y = i % columns * width, i // columns * (height + 18)
    sheet.paste(Image.open(file).convert('RGB').crop((200, 0, 1400, 900)).resize((width, height), Image.LANCZOS), (x, y + 18))
    draw.text((x + 4, y + 3), Path(file).stem, fill='#fff')
sheet.save(out, quality=90)
