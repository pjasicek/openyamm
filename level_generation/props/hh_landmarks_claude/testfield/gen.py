#!/usr/bin/env python3
"""Lane K8's private test field (hh_k8field.odm, map id 9298): every landmark on a level ash plain, for the
paint-over loop before Kreegfall exists. Installed only into the mount output/hesper_hive/K8/mount, never the root.

    python3 gen.py            writes project.yml, plan.yml, sketch.yml here
    ./build.sh                validate, build, install into the mount (slot 8)
"""
import os
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import landmarks  # noqa: E402

GROUND = 640


def dump(name, data):
    (HERE / name).write_text(yaml.safe_dump(data, sort_keys=False, width=118))


def main():
    dump('project.yml', {
        'format': 0, 'id': 'hh_k8field', 'name': 'K8 Landmark Field', 'world': 'hesper', 'kind': 'outdoor',
        'profile': 'odm', 'map_stats': {'id': 9298, 'continent': 8, 'slots': [{'monster': 'HH Kreegan'}]},
    })
    dump('plan.yml', {
        'format': 0,
        'pitch': 'Lane K8 test field: the Hesper landmark models on a level plain for captures and paint-overs.',
        'entrances': [{'id': 'entrance:start', 'space': 'zone:field', 'kind': 'arrival', 'facing': 'n'}],
        'height_bands': [{'id': 'band:field', 'range': [GROUND - 64, GROUND + 64]}],
        'spaces': [{'id': 'zone:field', 'kind': 'zone'}],
        'sketch': {'file': 'sketch.yml', 'grid': 512},
    })
    structures = landmarks.test_structures(int(os.environ.get('K8_BUDGET', '0')) or None)
    dump('sketch.yml', {
        'format': 0, 'grid': 512,
        'notes': 'Written by testfield/gen.py. Cells [x, y], x east, y south.',
        'heights': {'bands': [{'band': 'band:field', 'polygon': [[0, 0], [128, 0], [128, 128], [0, 128]]}]},
        'points': [{'id': 'entrance:start', 'at': [64, 64], 'facing': 'n'}],
        'structures': structures,
    })


if __name__ == '__main__':
    main()
