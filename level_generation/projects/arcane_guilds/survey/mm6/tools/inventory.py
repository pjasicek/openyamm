"""Dump per-map inventories (BModels with vertex bounds and events, entities, spawns, actors) to data/<stem>_inventory.json.

    python3 -I tools/inventory.py oute3 outc2 [--near <bmodel index> ...]
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey_lib import MapData, load_events, load_houses, vertex_bounds  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'data'


def inventory(stem):
    data = MapData(stem)
    events = load_events(stem)
    houses = load_houses()
    models = []
    for model in data.models:
        lo, hi = vertex_bounds(model)
        if lo is None:
            continue
        evs = sorted({data.face_events.get((model['index'], f['index']), 0) for f in model['faces']} - {0})
        models.append({'index': model['index'], 'name': model['name'], 'min': lo, 'max': hi,
                       'faces': model['face_count'],
                       'events': [{'event': e, 'name': (events.get(e) or {}).get('name'),
                                   'houses': [(h, houses.get(h, {}).get('type'), houses.get(h, {}).get('name'))
                                              for h in (events.get(e) or {}).get('houses', [])]} for e in evs]})
    entities = [{'name': e.get('name'), 'deco': e.get('decoration_list_id'), 'pos': e.get('position'),
                 'events': [e.get('event_id_primary') or 0, e.get('event_id_secondary') or 0],
                 'overlay': e.get('overlay')} for e in data.entities]
    spawns = [{'pos': s.get('position'), 'radius': s.get('radius'), 'type': s.get('type_id'),
               'index': s.get('index')} for s in data.spawns]
    actors = [{'npc_id': a.get('npc_id'), 'name': a.get('name'), 'monster': a.get('monster_id'),
               'pos': a.get('position'), 'hostility': a.get('hostility_type')} for a in data.actors]
    return data, {'stem': stem, 'models': models, 'entities': entities, 'spawns': spawns, 'actors': actors}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stems', nargs='+')
    parser.add_argument('--near', type=int, nargs='*', default=[])
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    for stem in args.stems:
        _, inv = inventory(stem)
        (OUT / f'{stem}_inventory.json').write_text(json.dumps(inv, indent=1))
        print(stem, len(inv['models']), 'models', len(inv['entities']), 'entities', len(inv['spawns']), 'spawns',
              len(inv['actors']), 'actors')
        byindex = {m['index']: m for m in inv['models']}
        for index in args.near:
            if index not in byindex:
                continue
            g = byindex[index]
            print(f"  near {index} {g['name']} {g['min']} {g['max']}")
            for m in inv['models']:
                if m['index'] == index:
                    continue
                gap_x = max(m['min']['x'] - g['max']['x'], g['min']['x'] - m['max']['x'])
                gap_y = max(m['min']['y'] - g['max']['y'], g['min']['y'] - m['max']['y'])
                if gap_x <= 64 and gap_y <= 64:
                    print(f"    touches {m['index']} {m['name']} x {m['min']['x']}..{m['max']['x']} "
                          f"y {m['min']['y']}..{m['max']['y']} z {m['min']['z']}..{m['max']['z']} faces {m['faces']}"
                          f" events {[e['event'] for e in m['events']]}")


if __name__ == '__main__':
    main()
