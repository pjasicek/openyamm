"""Contact sheets of the finalists beside version A, whole captures scaled: python3 check.py <output folder>"""
import sys

from kit import *

OUTDIR = Path(sys.argv[1])
ROWS = [[Image.open(ROOT / 'captures' / f'badge-{m}.jpg').convert('RGB') for m in MODES]] + \
    [[Image.open(HERE / f'final{n}_{m}.png').convert('RGB') for m in MODES] for n in (1, 2)]


def sheet(name, size, crop, zoom=1):
    cell = (crop[2] - crop[0]) * zoom, (crop[3] - crop[1]) * zoom
    out = Image.new('RGB', ((cell[0] + 10) * 2, (cell[1] + 10) * len(ROWS)))
    for y, row in enumerate(ROWS):
        for x, image in enumerate(row):
            part = (image.resize(size, Image.LANCZOS) if size != image.size else image).crop(crop)
            out.paste(part.resize(cell, Image.LANCZOS) if zoom != 1 else part, (x * (cell[0] + 10), y * (cell[1] + 10)))
    out.save(OUTDIR / f'{name}.png')


sheet('at_1x', (1600, 900), (0, 0, 520, 200))
sheet('at_720p', (1280, 720), (0, 0, 416, 160))
sheet('at_phone', (800, 450), (0, 0, 260, 100))
sheet('enlarged', (1600, 900), (370, 4, 480, 146), 5)
