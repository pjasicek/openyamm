#!/usr/bin/env python3
"""Lane V-L's private test fields: a level ash plain on the 160-cell v2 grid with every built Vharakesh landmark at
its true cell and turn, so the paintings' cameras (registry SHOTS, true cells) work unchanged. One field per group
(each agent builds and installs its own; never the shared root). A field carries its own group's landmarks;
FIELD_ALL=1 adds every group's:

    tools/field.py <shelf|crown|hornholt>     writes output/hesper_hive/VL/field_<group>/{project,plan,sketch}.yml
"""
import os
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import registry  # noqa: E402

REPO = HERE.parents[5]
VL = REPO / 'output/hesper_hive/VL'
FIELDS = {'shelf': (9297, 'hh_vlshelf', 'V-L Shelf Field'), 'crown': (9296, 'hh_vlcrown', 'V-L Crown Field'),
          'hornholt': (9295, 'hh_vlhorn', 'V-L Hornholt Field')}
GROUND = 640
# Which groups' landmarks each field carries (FIELD_ALL=1: every group, for horizon views).
GROUPS_OF = {g: (registry.GROUPS if os.environ.get('FIELD_ALL') else (g,)) for g in FIELDS}


def dump(folder, name, data):
    (folder / name).write_text(yaml.safe_dump(data, sort_keys=False, width=118))


def main():
    group = sys.argv[1]
    mid, stem, title = FIELDS[group]
    folder = VL / f'field_{group}'
    folder.mkdir(parents=True, exist_ok=True)
    dump(folder, 'project.yml', {
        'format': 0, 'id': stem, 'name': title, 'world': 'hesper', 'kind': 'outdoor', 'profile': 'odm',
        'units': {'plan_grid': 512}, 'terrain': {'side': 160},
        'map_stats': {'id': mid, 'continent': 8, 'slots': [{'monster': 'HH Kreegan'}]},
    })
    dump(folder, 'plan.yml', {
        'format': 0,
        'pitch': 'Lane V-L test field: Vharakesh landmark models on a level plain for captures and paint-overs.',
        'entrances': [{'id': 'entrance:start', 'space': 'zone:field', 'kind': 'arrival', 'facing': 'n'}],
        'height_bands': [{'id': 'band:field', 'range': [GROUND - 64, GROUND + 64]}],
        'spaces': [{'id': 'zone:field', 'kind': 'zone'}],
        'sketch': {'file': 'sketch.yml', 'grid': 512},
    })
    dump(folder, 'sketch.yml', {
        'format': 0, 'grid': 512,
        'notes': 'Written by maps/vharakesh/landmarks/tools/field.py. Cells [x, y], x east, y south.',
        'heights': {'bands': [{'band': 'band:field', 'polygon': [[0, 0], [160, 0], [160, 160], [0, 160]]}]},
        'points': [{'id': 'entrance:start', 'at': [80, 80], 'facing': 'n'}],
        'structures': registry.structures(GROUPS_OF[group], base=str(folder), budget=3000),
    })
    print(folder, len(registry.structures(GROUPS_OF[group])), 'landmarks')


if __name__ == '__main__':
    main()
