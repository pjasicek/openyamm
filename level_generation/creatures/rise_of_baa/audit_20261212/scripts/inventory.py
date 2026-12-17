#!/usr/bin/env python3
"""Inventory of the audit families: review viewer, its models (tiers) and clips with lengths.

    inventory.py [family ...]   -> prints a table, writes audit_20261212/inventory.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
ROB = AUDIT.parent
CREATURES = ROB.parent
FAMILIES = ['imp', 'devil', 'horned_demon', 'archpriest', 'spider', 'fire_elemental', 'plate_woman_n', 'bear',
            'archdevil', 'executioner', 'winged_priest', 'blooddrinker', 'eye', 'manticore', 'water_spirit', 'magog',
            'dire_wolf', 'cerberus', 'soldier', 'crusader', 'swordsman', 'plate_woman', 'dwarf', 'druid',
            'brute_goblin', 'servant', 'recruit', 'devotee', 'crossbowman', 'troll', 'wraith', 'crimson_lord', 'gorgon',
            'ancient_vampire', 'outlaw']


def main():
    rows = {f['id']: f for f in json.loads((ROB / 'viewer/families.json').read_text())['families']}
    want = sys.argv[1:] or FAMILIES
    out = {}
    for fam in want:
        row = rows.get(fam)
        if row is None:
            print(fam, 'NO ROW')
            continue
        proj = CREATURES / row['dir']
        viewer = proj / 'review/viewer'
        if (AUDIT / fam / 'viewer/manifest.json').exists():  # audit copy with the bound props added (make_viewer.py)
            viewer = AUDIT / fam / 'viewer'
        man = viewer / 'manifest.json'
        if not man.exists():
            print(fam, 'NO VIEWER', viewer)
            out[fam] = {'dir': row['dir'], 'viewer': None, 'status': row.get('status')}
            continue
        m = json.loads(man.read_text())
        clips = {k: v['duration'] for k, v in m['clips'].items()}
        models = [{'id': x['id'], 'label': x['label'], 'url': x['url'].split('?')[0], 'sha256': x['sha256']}
                  for x in m['models']]
        out[fam] = {'dir': row['dir'], 'viewer': str(viewer.relative_to(CREATURES.parents[1])), 'status': row.get('status'),
                    'stem': row.get('stem'), 'models': models, 'clips': clips,
                    'tiers': [t.get('skin') for t in row.get('tiers', [])]}
        print(fam, row['dir'], len(models), [x['id'] for x in models])
        print('   ', ' '.join(f'{k}={v:.2f}' for k, v in clips.items()))
    (AUDIT / 'inventory.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
