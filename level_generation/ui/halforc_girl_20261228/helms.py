"""The doll wearing helms, as the engine draws it: python helms.py <out.png> <row> [all | item,item,...]"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'mm6_doll_heads_20261219'))
import armour_sheet as a  # noqa: E402

BOX, SIZE = (110, 85, 250, 235), (220, 236)


def main():
    out, row, wanted = sys.argv[1], int(sys.argv[2]), (sys.argv[3:] or ['all'])[0]
    items = {i: x for i, x in a.rp.read_items(a.TABLES / 'items.txt', 'engine').items() if x.equip_stat == 'Helm'}
    chosen, seen = [], set()
    for i, item in items.items():
        picture = getattr(item, 'picture', None) or getattr(item, 'pic_file', None) or i
        if (wanted == 'all' and picture not in seen) or str(i) in wanted.split(','):
            seen.add(picture)
            chosen.append(item)
    columns = 12
    sheet = Image.new('RGB', (columns * SIZE[0], -(-len(chosen) // columns) * (SIZE[1] + 18)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for n, item in enumerate(chosen):
        x, y = n % columns * SIZE[0], n // columns * (SIZE[1] + 18)
        picture, report = a.worn(item, row)
        sheet.paste(picture.convert('RGB').crop(BOX).resize(SIZE, Image.LANCZOS), (x, y + 18))
        draw.text((x + 4, y + 3), f'{item.id} {item.name}'[:32], fill='orange' if report.issues else 'white')
    sheet.save(out)
    print(len(chosen), 'helms')


main()
