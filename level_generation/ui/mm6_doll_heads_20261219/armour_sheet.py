"""Dolls wearing body armour, as the engine draws it: what of the outfit shows beside each armour?

usage: python armour_sheet.py <out.png> <item,item,...|all> <row[:layer dir]>... [--box x0,y0,x1,y1] [--scale F]
A layer dir (e.g. work/x/final or a folder with the original layers) replaces the installed layers of that doll.
"""
import sys
from dataclasses import replace
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools' / 'mm9_import_discovery'))
import render_paperdoll_equipment_preview as rp  # noqa: E402

TABLES = rp.ENGINE_TABLE_ROOT


def armours():
    items = rp.read_items(TABLES / 'items.txt', 'engine')
    return {i: item for i, item in items.items() if item.equip_stat == 'Armor'}


def placement(item_id, doll_type):
    """The reviewed shift of item_visuals.txt, which the game adds to the picture's own point."""
    for line in (TABLES / 'item_visuals.txt').read_text(encoding='utf-8').splitlines():
        cells = line.split('\t')
        if cells[0] == 'placement' and cells[1:4] == [str(item_id), str(doll_type), 'Armor']:
            return int(cells[4]), int(cells[5])
    return 0, 0


def worn(item, row, layers=None, weapon=True, shift=None):
    dolls = rp.read_character_dolls(TABLES / 'character_data.txt')
    types = rp.read_doll_types(TABLES / 'doll_types.txt')
    points = rp.read_complex_picture_offsets(TABLES / 'complex_item_pictures.txt').get(item.id)
    shifts = rp.read_portrait_picture_adjustments(TABLES / 'complex_item_picture_offsets.txt')
    roots = rp.declared_icon_roots()
    if layers:
        roots.insert(0, (Path(layers).resolve(), 2))
    # without a shield the game hangs the closed left hand (CharacterDollLayout::restingLeftHand); the preview would
    # draw the open hand at the hip, which no longer shows on these dolls and lies under every skirt
    doll = replace(dolls[row], left_hand_open_asset=dolls[row].left_hand_closed_asset)
    types = {i: replace(t, left_hand_fingers=t.left_hand_closed) for i, t in types.items()}
    base = points[doll.doll_type] if points and doll.doll_type < len(points) else None
    own = shifts.get((row, item.id), (0, 0))
    more = placement(item.id, doll.doll_type) if shift is None else shift
    return rp.render_preview(item, doll, types[doll.doll_type], base, (own[0] + more[0], own[1] + more[1]), weapon,
                             'runtime', rp.AssetIndex(roots))


def option(name, default):
    if name in sys.argv:
        at = sys.argv.index(name)
        value = sys.argv[at + 1]
        del sys.argv[at:at + 2]
        return value
    return default


def main():
    box = [int(v) for v in option('--box', '60,60,330,500').split(',')]
    scale = float(option('--scale', '1'))
    out, wanted, *rows = sys.argv[1:]
    items = armours()
    ids = list(items) if wanted == 'all' else [int(v) for v in wanted.split(',')]
    width, height = round((box[2] - box[0]) * scale), round((box[3] - box[1]) * scale)
    sheet = Image.new('RGB', (width * len(ids), (height + 24) * len(rows)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(14)
    for r, spec in enumerate(rows):
        row, _, layers = spec.partition(':')
        for c, i in enumerate(ids):
            picture, report = worn(items[i], int(row), layers or None)
            sheet.paste(picture.convert('RGB').crop(box).resize((width, height), Image.LANCZOS),
                        (c * width, r * (height + 24) + 24))
            draw.text((c * width + 4, r * (height + 24) + 4), f'{row} {i} {items[i].name}'[:30], font=font,
                      fill='white' if not report.issues else 'orange')
    sheet.save(out)


if __name__ == '__main__':
    main()
