"""Task 3: doors on MM6 outdoor maps whose house has nobody living in it.

    python3 -I tools/empty_houses.py  -> data/empty_houses.json and a printed table

A house counts as occupied when any of these names it: an npc.txt row's location column (2D Location), the NPC list of
house_animations.txt, an evt.MoveNPC(npc, house) in any MM6/engine/ruleset script, or MAW's npc_extra_houses.yml.
"""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import REPO, MapData, face_normal, load_events, load_houses, load_maps, load_residents  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
STEMS = ['oute3', 'outc2', 'outd3', 'outd1', 'oute2', 'outb2', 'outa1', 'outa2', 'outa3', 'outb1', 'outb3', 'outc1',
         'outc3', 'outd2', 'oute1']


def moved_npcs():
    """house -> [(npc, script)] from evt.MoveNPC(npc, house) anywhere."""
    result = defaultdict(list)
    roots = [REPO / 'assets_dev' / 'worlds' / 'mm6' / 'events', REPO / 'assets_dev' / 'engine' / 'events',
             REPO / 'assets_dev' / 'engine' / 'rulesets']
    for root in roots:
        for path in root.rglob('*.lua'):
            for npc, house in re.findall(r'evt\.MoveNPC\((\d+),\s*(\d+)\)', path.read_text(errors='replace')):
                if int(house):
                    result[int(house)].append((int(npc), path.name))
    return result


def maw_houses():
    path = REPO / 'assets_dev' / 'engine' / 'rulesets' / 'maw' / 'data' / 'npc_extra_houses.yml'
    extra = (yaml.safe_load(path.read_text()) or {}).get('extra_houses') or {}
    result = defaultdict(list)
    for npc, houses in extra.items():
        for house in houses:
            result[int(house)].append(int(npc))
    return result


def main():
    houses = load_houses()
    maps = load_maps()
    residents, npcs = load_residents()
    moved = moved_npcs()
    maw = maw_houses()
    report = []
    for stem in STEMS:
        data = MapData(stem)
        events = load_events(stem)
        faces = data.event_faces()
        map_id = next((i for i, f in maps.items() if f == f'{stem}.odm'), None)
        for event, info in sorted(events.items()):
            for house in info['houses']:
                row = houses.get(house, {})
                if row.get('type') != 'House':
                    continue
                occupants = sorted(residents.get(house, set()))
                hits = faces.get(event, [])
                if not hits:
                    centre, normal, model = None, None, None
                else:
                    m, f, c = hits[0]
                    model_rec = data.models[m]
                    face = model_rec['faces'][f]
                    pts = [model_rec['vertices'][i] for i in face['vertex_indices'][:face['vertex_count']]]
                    normal = [round(float(v), 2) for v in face_normal(pts)]
                    centre = [round(v) for v in c]
                    model = m
                body_lines = [ln.strip() for ln in info['body'].split('\n')[1:-1]]
                extra_logic = [ln for ln in body_lines if 'EnterHouse' not in ln and ln]
                report.append({
                    'map': stem, 'map_id': map_id, 'house': house, 'house_map_column': row.get('map'),
                    'picture': row.get('picture'), 'event': event, 'event_name': info['name'],
                    'door': centre, 'door_normal': normal, 'bmodel': model,
                    'bmodel_name': data.models[model]['name'] if model is not None else None,
                    'faces_with_event': len(hits),
                    'occupants': [(n, npcs[n]['name'], npcs[n]['notes'][:60]) for n in occupants if n in npcs],
                    'moved_in': moved.get(house, []), 'maw_extra': maw.get(house, []),
                    'handler_extra': extra_logic, 'script': info['source'],
                })
    (HERE / 'data' / 'empty_houses.json').write_text(json.dumps(report, indent=1))
    per_map = defaultdict(lambda: [0, 0])
    for r in report:
        empty = not r['occupants'] and not r['moved_in'] and not r['maw_extra']
        per_map[r['map']][0] += 1
        per_map[r['map']][1] += empty
        if empty:
            print(f"EMPTY {r['map']} house {r['house']} ev {r['event']} door {r['door']} n {r['door_normal']} "
                  f"bmodel {r['bmodel']} {r['bmodel_name']} faces {r['faces_with_event']} extra {r['handler_extra']}")
    for stem, (total, empty) in per_map.items():
        print(f'{stem}: {total} House doors, {empty} empty')


if __name__ == '__main__':
    main()
