"""MM7's 7pc20, MMMerge's girlb and the half-orc, each in pose A: python compare.py -> dolls/girlg/comparison.png"""
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'mm6_doll_heads_20261219'))
import compare_sheet as sheets  # noqa: E402

tiles = []
for row, label in ((59, 'MM7 (7pc20)'), (41, 'MMMerge girlb')):
    with tempfile.TemporaryDirectory() as folder:
        sheets.old_layers(row, '57ca766bf1', folder)
        tiles.append((label, sheets.tile(*sheets.doll_picture(row, folder))))
own = sheets.doll_picture(41, str(HERE / 'work/doll/final'))  # girlb's names and places
tiles.append(('OpenYAMM half-orc (girlg)', sheets.tile(*own)))
sheet = Image.new('RGB', (sum(picture.width + 40 for _, picture in tiles), 1050), sheets.SHEET)
draw, font, x = ImageDraw.Draw(sheet), ImageFont.truetype('arial.ttf', 20), 20
for label, picture in tiles:
    sheet.paste(picture, (x, 40))
    draw.text((x, 10), label, fill=sheets.LABEL, font=font)
    x += picture.width + 40
sheet.save(HERE / 'dolls/girlg/comparison.png')
