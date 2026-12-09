#!/usr/bin/env python3
"""Hesper's kill experience per map, for the comparison with Kore (second pass, ruling 8).

Reads Hesper's installed table and its map projects; writes nothing (derive.py prints the result into TOTALS.md).
Rule, the same as for Kore: each placed monster at its row's experience; each spawn marker at the middle of its
slot's count and the family's B row. Rows without an attack (pods, eggs, hearts, columns, conduits, ganglia) are
summed apart: they pay experience when killed, but they are not fights.
"""
import collections
import pathlib

import yaml

REPO = pathlib.Path(__file__).resolve().parents[7]
HESPER = REPO / 'level_generation/projects/hesper_hive'
TABLE = REPO / 'assets_dev/worlds/hesper/data_tables/monster_data.txt'
SCENES = REPO / 'assets_dev/worlds/hesper/maps'


def rows():
    by_picture, by_id = {}, {}
    for line in TABLE.read_text(encoding='utf-8', errors='replace').splitlines():
        cells = line.split('\t')
        if cells and cells[0].isdigit():
            row = {'id': int(cells[0]), 'name': cells[1], 'picture': cells[2], 'level': int(cells[3]),
                   'hp': int(cells[4]), 'xp': int(cells[6]), 'fights': cells[18] not in ('0', '')}
            by_picture[cells[2]] = row
            by_id[row['id']] = row
    return by_picture, by_id


def sums():
    by_picture, by_id = rows()
    maps = yaml.safe_load((HESPER / 'world/source/maps.yml').read_text())['maps']
    out = {}
    for entry in maps:
        key = entry['key']
        slots = {index + 1: slot for index, slot in enumerate(entry.get('slots', []))}
        fight = fixtures = count = 0.0
        placed, markers = [], []
        ids = collections.Counter()          # row id -> how many the map holds (for the MAW desk check, K-29)
        objects = HESPER / 'maps' / key / 'objects.yml'
        scene = SCENES / (entry['stem'].split('.')[0] + '.scene.yml')
        if key.startswith('d') and objects.exists():
            data = yaml.safe_load(objects.read_text())
            placed = [by_picture.get(m['monster']) for m in data.get('monsters', [])]
            markers = [s['slot'] for s in data.get('spawns', [])]
        elif scene.exists():
            data = yaml.safe_load(scene.read_text())
            placed = [by_id.get(a['monster_info_id']) for a in data['initial_state']['actors']]
            markers = [s['index'] for s in data.get('spawns') or [] if s.get('type_id') == 3]
        else:
            continue
        for row in placed:
            if row is None:
                continue
            ids[row['id']] += 1
            if row['fights']:
                fight += row['xp']
                count += 1
            else:
                fixtures += row['xp']
        for index in markers:
            slot = slots.get(index)
            row = by_picture.get(slot['family'] + ' B') if slot else None
            if row is None:
                continue
            each = sum(slot['count']) / 2
            ids[row['id']] += each
            fight += row['xp'] * each
            count += each
        out[key] = {'name': entry['name'], 'stem': entry['stem'], 'xp': fight, 'fixtures_xp': fixtures,
                    'count': count, 'markers': len(markers), 'ids': ids,
                    'natives': [slot['family'] for slot in entry.get('slots', [])]}
    return out


if __name__ == '__main__':
    total = 0
    for key, value in sums().items():
        print(f"{key:10} {value['name']:22} fighting {value['count']:5.0f}  xp {value['xp'] / 1e6:6.2f} M  "
              f"fixtures {value['fixtures_xp'] / 1e6:5.2f} M  markers {value['markers']}")
        if key.startswith('d'):
            total += value['xp']
    print(f'dungeons d01-d14: {total / 1e6:.2f} M')
