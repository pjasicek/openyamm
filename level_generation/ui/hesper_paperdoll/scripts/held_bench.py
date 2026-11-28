"""Held weapons, shields and bows of the Hesper hive on every portrait of every body type, both hands where the item
allows, stacked as the game does (lane KP; the fitting bench has no weapon slot, so this ports its stacking and the
engine's placement):

    python3 scripts/held_bench.py <item id>[=<grip x>,<grip y>] [...] [--set plate|mail|hide] [--out <dir>]
    python3 scripts/held_bench.py --compare <out.jpg> <item id>[=<x>,<y>] [...]   like-item beside the Hesper item

Placement (GameplayScreenRuntime::resolveCharacterEquipmentRenderRect): a main-hand item's Equip X/Y goes on the right
hand's fingers anchor (fingers x + half the portrait's fingers width, closed-hand y + the type's main-hand offset); a
shield's on the closed left hand + the shield offset; an off-hand weapon is drawn a quarter turn counter-clockwise
with its grip on the closed left hand + off-hand offset + shield offset; a bow is centred on the bow offset. Order
(character.yml z): bow 51, cloak 52, body 60, hands 65, armour and helm 66, boots and belt 67, held items 70, fingers
75 (the right fingers over a main-hand item; the left hand's hold layer over an off-hand weapon or a two-handed
grip). The portraits are the bench's (bench.js), their assets the engine's character_data. Writes one screen per item
x hand x type x portrait and a sheet per item x hand x type to output/hesper_hive/KP/review/held/<item>/, and
held.json with the grip, the icon's alpha at the grip and the hand anchor per screen.
"""
import csv
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import cuffs
import dolls as D
import paperdoll as P

HIVE = D.ROOT / 'level_generation/projects/hesper_hive'
ROOT_ICONS = D.ROOT / 'output/hesper_hive/root/worlds/hesper/icons_x2'
OUT = D.ROOT / 'output/hesper_hive/KP/review/held'
SETS = {'plate': 11300, 'mail': 11301, 'hide': 11302}
SET_PIECES = {'helm': 11304, 'belt': 11305, 'cloak': 11306, 'boots': 11308}
DOLL_NAMES = {0: 'Human male', 1: 'Human female', 2: 'Minotaur', 3: 'Troll', 4: 'Dwarf'}
CHARACTERS = D.preview.read_character_dolls(D.TABLES / 'character_data.txt')


def table(path):
    return {row[0]: row for row in csv.reader(open(path, encoding='latin-1'), delimiter='\t') if row and row[0].isdigit()}


HIVE_ITEMS = table(HIVE / 'world/data_tables/items.txt')
ENGINE_ITEMS = table(D.TABLES / 'items.txt')
HIVE_POINTS = {}
for row in csv.reader(open(HIVE / 'world/data_tables/complex_item_pictures.txt'), delimiter='\t'):
    if len(row) > 13 and row[1].isdigit():
        HIVE_POINTS[int(row[1])] = [(int(row[4 + 2 * t] or 0), int(row[5 + 2 * t] or 0)) for t in range(5)]


def doll_types():
    rows = list(csv.reader(open(D.TABLES / 'doll_types.txt'), delimiter='\t'))
    names = ['right_open', 'right_closed', 'right_fingers', 'left_closed', 'left_open', 'left_fingers', 'off_offset',
             'main_offset', 'bow_offset', 'shield']
    result = {}
    for row in rows[1:]:
        if row and row[0].isdigit():
            result[int(row[0])] = {name: (int(row[8 + 2 * i]), -int(row[9 + 2 * i])) for i, name in enumerate(names)}
    return result


TYPES = doll_types()


def icon_layer(name):
    """An item icon at physical scale: the hive's x2 icon, else the engine's (any tier)."""
    path = ROOT_ICONS / f'{name}.png'
    if not path.exists():
        path = HIVE / 'art/ui/install/icons_x2' / f'{name}.png'
    if path.exists():
        return Image.open(path).convert('RGBA')
    return D.layer(name)


def item(item_id):
    row = HIVE_ITEMS.get(str(item_id)) or ENGINE_ITEMS[str(item_id)]
    return {'id': item_id, 'icon': row[1], 'name': row[2], 'stat': row[4], 'skill': row[5],
            'grip': (int(row[14] or 0), int(row[15] or 0))}


def asset(name):
    if name in ('', 'none', 'null'):
        return None
    path = D.ASSETS.find(name)
    return None if path is None else D.preview.load_layer(path, color_key=True, tier=D.ASSETS.tier(path))


def put(canvas, layer, point):
    if layer is not None:
        canvas.alpha_composite(layer, (point[0] * D.SCALE, point[1] * D.SCALE))


def worn(item_id, slot, t, weapon):
    """A set piece's doll file and its table point, or None (a minotaur wears no helm or boots)."""
    if t == 2 and slot in ('helm', 'boots'):
        return None
    row = HIVE_ITEMS[str(item_id)]
    piece_slot = {'armor': 'Armor', 'helm': 'Helm', 'belt': 'Belt', 'cloak': 'Cloak', 'boots': 'Boots'}[slot]
    layer = icon_layer(row[1] + P.suffix(piece_slot, t, weapon))
    return layer, HIVE_POINTS[item_id][t]


def compose(character_id, main=None, off=None, bow=None, armour='plate'):
    """The doll of one portrait with the held items, in the game's order; returns the image and the hand anchors."""
    doll = CHARACTERS[character_id]
    t = doll.doll_type
    kind = TYPES[t]
    background = asset(doll.background_asset)
    canvas = Image.new('RGBA', (D.WIDTH, D.HEIGHT), (20, 20, 20, 255))
    if background is not None:
        canvas.alpha_composite(background.crop((0, 0, D.WIDTH, D.HEIGHT)))
    report = {}
    if bow is not None:
        layer = icon_layer(bow['icon'])
        point = (kind['bow_offset'][0] - layer.width // D.SCALE // 2, kind['bow_offset'][1] - layer.height // D.SCALE // 2)
        put(canvas, layer, point)
        report['bow_point'] = point
    pieces = {slot: worn(item_id, slot, t, main is not None)
              for slot, item_id in {'armor': SETS[armour], **SET_PIECES}.items()}
    if pieces['cloak']:
        put(canvas, *pieces['cloak'])
    put(canvas, asset(doll.body_asset), (doll.body_x, doll.body_y))
    put(canvas, asset(doll.right_hand_hold_asset if main else doll.right_hand_open_asset),
        kind['right_closed'] if main else kind['right_open'])
    two_handed = main is not None and off is None and (
        main['stat'] == 'Weapon2' or (main['skill'] == 'Spear'))      # Spear below Master grips with both hands
    if off is not None:
        if off['stat'] == 'Shield':
            put(canvas, asset(doll.left_hand_closed_asset), kind['left_closed'])
    elif not two_handed:
        put(canvas, asset(doll.left_hand_open_asset), kind['left_fingers'])
    for slot in ('armor', 'helm', 'boots', 'belt'):
        if pieces[slot]:
            put(canvas, *pieces[slot])
    if main is not None:
        layer = icon_layer(main['icon'])
        fingers = asset(doll.right_hand_fingers_asset)
        anchor_x = (kind['right_fingers'][0] + round(fingers.width / D.SCALE * 0.5) if fingers is not None
                    else kind['right_closed'][0] + kind['main_offset'][0])
        anchor = (anchor_x, kind['right_closed'][1] + kind['main_offset'][1])
        put(canvas, layer, (anchor[0] - main['grip'][0], anchor[1] - main['grip'][1]))
        report['main_anchor'] = anchor
    if off is not None:
        layer = icon_layer(off['icon'])
        if off['stat'] == 'Shield':
            anchor = (kind['left_closed'][0] + kind['shield'][0], kind['left_closed'][1] + kind['shield'][1])
            put(canvas, layer, (anchor[0] - off['grip'][0], anchor[1] - off['grip'][1]))
        else:
            width = layer.width // D.SCALE
            anchor = (kind['left_closed'][0] + kind['off_offset'][0] + kind['shield'][0],
                      kind['left_closed'][1] + kind['off_offset'][1] + kind['shield'][1])
            put(canvas, layer.transpose(Image.Transpose.ROTATE_90),
                (anchor[0] - off['grip'][1], anchor[1] - (width - off['grip'][0])))
        report['off_anchor'] = anchor
    if main is not None:
        put(canvas, asset(doll.right_hand_fingers_asset), kind['right_fingers'])
    if two_handed or (off is not None and off['stat'] != 'Shield'):
        put(canvas, asset(doll.left_hand_hold_asset), kind['left_open'])
    return canvas, report


def hands(entry):
    """The hands an item can be held in: main for every weapon, off for one-handed daggers and swords (Dagger Expert,
    Sword Master) and, under MAW, axes held by a minotaur or dwarf (types 2, 4); a shield the off hand; a bow its
    slot."""
    if entry['stat'] == 'Shield':
        return {'off': (0, 1, 2, 3, 4)}
    if entry['stat'] == 'Missile':
        return {'bow': (0, 1, 2, 3, 4)}
    result = {'main': (0, 1, 2, 3, 4)}
    if entry['stat'] in ('Weapon', 'WeaponW') and entry['skill'] in ('Dagger', 'Sword'):
        result['off'] = (0, 1, 2, 3, 4)
    elif entry['skill'] == 'Axe':
        result['off'] = (2, 4)
    return result


def alpha_at(entry, point=None):
    layer = icon_layer(entry['icon'])
    x, y = point or entry['grip']
    x, y = min(max(0, x * D.SCALE), layer.width - 1), min(max(0, y * D.SCALE), layer.height - 1)
    return layer.getchannel('A').getpixel((x, y))


def bench(entries, armour, out_root):
    bodies = {doll['t']: doll['bodies'] for doll in cuffs.bench_data()['dolls']}
    for entry in entries:
        out = out_root / str(entry['id'])
        out.mkdir(parents=True, exist_ok=True)
        record = {'id': entry['id'], 'name': entry['name'], 'icon': entry['icon'], 'stat': entry['stat'],
                  'skill': entry['skill'], 'grip': entry['grip'], 'alpha_at_grip': alpha_at(entry), 'set': armour,
                  'hands': {}}
        for hand, types in hands(entry).items():
            record['hands'][hand] = {}
            for t in types:
                cells = []
                shots = []
                for index, body in enumerate(bodies[t]):
                    keywords = {hand: entry}
                    canvas, report = compose(body['id'], armour=armour, **keywords)
                    name = f'{hand}_t{t}_{index:02d}.jpg'
                    canvas.convert('RGB').save(out / name, quality=86)
                    shots.append({'file': name, 'portrait': body['name'], **report})
                    cell = canvas.convert('RGB').resize((D.WIDTH // 2, D.HEIGHT // 2), Image.Resampling.LANCZOS)
                    framed = Image.new('RGB', (cell.width, cell.height + 14), (22, 22, 26))
                    framed.paste(cell, (0, 14))
                    ImageDraw.Draw(framed).text((2, 1), body['name'][:28], fill=(230, 230, 230))
                    cells.append(framed)
                columns = min(8, len(cells))
                rows = (len(cells) + columns - 1) // columns
                width, height = cells[0].size
                sheet = Image.new('RGB', (columns * width, rows * height), (22, 22, 26))
                for index, cell in enumerate(cells):
                    sheet.paste(cell, ((index % columns) * width, (index // columns) * height))
                sheet.save(out / f'sheet_{hand}_t{t}.jpg', quality=86)
                record['hands'][hand][str(t)] = shots
        (out / 'held.json').write_text(json.dumps(record, indent=1) + '\n')
        print(entry['id'], entry['name'], 'grip', entry['grip'], 'alpha', record['alpha_at_grip'],
              {hand: list(types) for hand, types in hands(entry).items()})


def parse(argument):
    item_id, _, grip = argument.partition('=')
    entry = item(int(item_id))
    if grip:
        entry['grip'] = tuple(int(value) for value in grip.split(','))
    return entry


def compare(output, entries):
    """For each item: its like-item and the item itself, each held on the five representative dolls."""
    rows = []
    for entry in entries:
        hand = next(iter(hands(entry)))
        spec = next(spec for spec in __import__('yaml').safe_load(
            (HIVE / 'world/source/items.yml').read_text())['items'].values() if spec['id'] == entry['id'])
        like = item(spec['like'])
        cells = []
        for label, held in (('MM ' + like['name'], like), (entry['name'] + f" grip {entry['grip']}", entry)):
            for t in range(5):
                character = D.DOLLS[t].id
                canvas, _ = compose(character, armour='mail', **{hand: held})
                cell = canvas.convert('RGB').crop((0, 120, D.WIDTH, D.HEIGHT - 120)).resize((175, 258))
                ImageDraw.Draw(cell).text((2, 2), f'{label[:30]}', fill=(255, 255, 0))
                cells.append(cell)
        row = Image.new('RGB', (175 * 10, 258), (20, 20, 20))
        for index, cell in enumerate(cells):
            row.paste(cell, (175 * index, 0))
        rows.append(row)
    sheet = Image.new('RGB', (175 * 10, 258 * len(rows)))
    for index, row in enumerate(rows):
        sheet.paste(row, (0, 258 * index))
    sheet.save(output, quality=88)
    print(output)


def main():
    arguments = sys.argv[1:]
    if arguments[0] == '--compare':
        return compare(arguments[1], [parse(value) for value in arguments[2:]])
    armour, out = 'plate', OUT
    if '--set' in arguments:
        index = arguments.index('--set')
        armour = arguments[index + 1]
        del arguments[index:index + 2]
    if '--out' in arguments:
        index = arguments.index('--out')
        out = Path(arguments[index + 1])
        del arguments[index:index + 2]
    bench([parse(value) for value in arguments], armour, out)


if __name__ == '__main__':
    main()
