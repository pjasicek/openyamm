"""Pictures side by side with their names. usage: python contact.py <out.png> <columns> <width> <picture>..."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, columns, width, *names = sys.argv[1:]
columns, width = int(columns), int(width)
pictures = [Image.open(name).convert('RGBA') for name in names]
height = max(round(p.height * width / p.width) for p in pictures) + 16
sheet = Image.new('RGBA', (columns * width, -(-len(pictures) // columns) * height), (150, 170, 190, 255))
draw = ImageDraw.Draw(sheet)
for n, (name, picture) in enumerate(zip(names, pictures)):
    x, y = n % columns * width, n // columns * height
    picture = picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS)
    sheet.alpha_composite(picture, (x, y + 16))
    draw.text((x + 4, y + 2), Path(name).stem, fill=(0, 0, 0, 255))
sheet.convert('RGB').save(out)
