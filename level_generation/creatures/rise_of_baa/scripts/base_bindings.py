#!/usr/bin/env python3
"""Print the installed actor bindings (actors.yml entries) that use given models, read only: the template for a T
family's draft binding.

    base_bindings.py <model file name> [...]"""
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[4]
for world in ('mm6', 'mm7', 'mm8'):
    path = REPO / 'assets_dev' / 'worlds' / world / 'models' / 'actors.yml'
    data = yaml.safe_load(path.read_text())
    entries = data if isinstance(data, list) else data.get('actors', data.get('models', []))
    for e in entries:
        if isinstance(e, dict) and any(str(e.get('model', '')).endswith(m) for m in sys.argv[1:]):
            print(f'# {path.relative_to(REPO)}')
            print(yaml.safe_dump([e], sort_keys=False, width=120))
