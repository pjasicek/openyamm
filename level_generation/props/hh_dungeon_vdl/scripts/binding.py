#!/usr/bin/env python3
"""Lane V-DL: write ../binding.yml from the maps' needs (../needs/<key>.json, written by the gens through
level_generation/projects/hesper_hive/maps/vdl.py). Every binding names an installed model (worlds/hesper/models/);
the script refuses one whose GLB is not in the shared root yet (a binding without its model breaks every windowed
load of a map that places it). Run before build.py (which merges bindings into the world's decoration tables).
"""
import json
from pathlib import Path
import sys

import yaml

HERE = Path(__file__).resolve().parent
PROP = HERE.parent
REPO = PROP.parents[2]
ROOT_MODELS = REPO / 'output/hesper_hive/root/worlds/hesper/models'

HINTS = {'hh_vdl_rib': 'Bone rib', 'hh_vdl_tusk': 'Ivory tusk', 'hh_brood_eggsac': 'Glowing egg sac',
         'hh_crown_spikes': 'Horn crest', 'hh_vdl_crucible': 'Horned crucible',
         'hh_vdl_ward_cage': 'Ward Heart rib cage'}


def body_radius(name, model, height):
    """The collision cylinder of the bones a party would walk through (OY-864): the great horns at their foot, and the
    Brood Throne's root trunks. Ribs, tusks and crests trim edges and ceilings and stay without one."""
    if model == 'hh_vdl_horn':
        return round(0.075 * height)
    return 208 if name == 'hh_vdl_root_1312' else 0


def main():
    needs = {}
    for path in sorted((PROP / 'needs').glob('*.json')):
        for name, spec in json.loads(path.read_text()).items():
            if name in needs and needs[name] != spec:
                sys.exit(f'{name}: two maps need it with different specs: {needs[name]} / {spec}')
            needs[name] = spec
    rows = []
    for name in sorted(needs):
        spec = needs[name]
        model = spec['model']
        if not (ROOT_MODELS / f'{model}.glb').exists():
            sys.exit(f'{name}: worlds/hesper/models/{model}.glb is not installed in the root')
        hint = next((v for k, v in HINTS.items() if model.startswith(k)), 'Bone')
        entry = {'name': name, 'model': f'worlds/hesper/models/{model}.glb', 'height': spec['height'],
                 'yaw': 'facing'}
        if spec.get('collision_model'):
            entry['collision'] = 'model'
            entry['collision_model'] = spec['collision_model']
        row = {'hint': hint, 'radius': body_radius(name, model, spec['height']), 'height': spec['height']}
        if spec.get('light'):
            row['light'] = spec['light']
        entry['row'] = row
        rows.append(entry)
    header = ('# Lane V-DL (level_generation/projects/hesper_hive/lanes/V-DL.md): sized bindings of the dungeon look\n'
              '# pass\'s bone decorations (scripts/make_bones.py) and of other lanes\' models it places, written by\n'
              '# scripts/binding.py from needs/<map>.json (the gens, maps/vdl.py); do not edit. Indoor only.\n')
    text = header + yaml.safe_dump({'indoor_decorations': rows}, sort_keys=False, width=120)
    (PROP / 'binding.yml').write_text(text)
    print(f'binding.yml: {len(rows)} bindings')


main()
