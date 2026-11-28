"""Contact sheets of a piece's bench screens (paperdoll.py bench): one per body type and pose, every portrait of the
type cropped to the piece with a margin, labelled with the portrait.

    python3 scripts/bench_sheets.py <piece>       -> output/hesper_hive/KP/review/bench/<piece>/sheet_t<N>_<pose>.jpg
"""
import json
import sys

from PIL import Image, ImageDraw

import paperdoll as P

COLUMNS = 8
MARGIN = 36            # physical pixels around the piece


def main():
    name = sys.argv[1]
    folder = P.BENCH_REVIEW / name
    report = json.loads((folder / 'bench.json').read_text())
    fitted = P.WORK / name / 'fitted'
    piece = P.pieces()[name]
    for type_key, entry in report['types'].items():
        t = int(type_key)
        x, y = (value * 2 for value in entry['point'])
        boxes = []
        for weapon in (False, True):
            with Image.open(fitted / f"{name}{P.suffix(piece['slot'], t, weapon)}.png") as art:
                left, top, right, bottom = art.getbbox()
            boxes.append((x + left, y + top, x + right, y + bottom))
        box = (max(0, min(b[0] for b in boxes) - MARGIN), max(0, min(b[1] for b in boxes) - MARGIN),
               min(350, max(b[2] for b in boxes) + MARGIN), min(756, max(b[3] for b in boxes) + MARGIN))
        scale = min(1.0, 260 / (box[3] - box[1]))
        for pose, data in entry['poses'].items():
            cells = []
            for shot in data['shots']:
                with Image.open(folder / shot['file']) as image:
                    cell = image.crop(box)
                cell = cell.resize((round(cell.width * scale), round(cell.height * scale)), Image.Resampling.LANCZOS)
                framed = Image.new('RGB', (cell.width, cell.height + 14), (22, 22, 26))
                framed.paste(cell, (0, 14))
                ImageDraw.Draw(framed).text((2, 1), shot['portrait'][:24], fill=(230, 230, 230))
                cells.append(framed)
            width, height = cells[0].size
            columns = min(COLUMNS, len(cells))
            rows = (len(cells) + columns - 1) // columns
            sheet = Image.new('RGB', (columns * width, rows * height), (22, 22, 26))
            for index, cell in enumerate(cells):
                sheet.paste(cell, ((index % columns) * width, (index // columns) * height))
            path = folder / f'sheet_t{t}_{pose}.jpg'
            sheet.save(path, quality=88)
    print(folder)


if __name__ == '__main__':
    main()
