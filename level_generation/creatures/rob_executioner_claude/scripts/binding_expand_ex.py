#!/usr/bin/env python3
"""binding_ex.yml with its YAML anchors written out (the draft's other blocks repeat every key; no anchors there):
prints the expanded block (header comments kept, entries re-emitted in the draft's style) and checks it parses to
the same data. Usage: binding_expand_ex.py > out"""
from pathlib import Path
import yaml
src = Path(__file__).with_name('binding_ex.yml').read_text()
data = yaml.safe_load(src)
head = [ln for ln in src.splitlines() if ln.startswith('#') and 'L2 executioner' not in ln]
out = ['# >>> L2 executioner'] + head


def emit(key, val, ind):
    pad = ' ' * ind
    if isinstance(val, dict):
        if all(not isinstance(v, (dict, list)) for v in val.values()) and key in ('attack_melee', 'attack_ranged'):
            out.append(f'{pad}{key}: {{' + ', '.join(f'{k}: {v}' for k, v in val.items()) + '}')
            return
        out.append(f'{pad}{key}:')
        for k, v in val.items():
            emit(k, v, ind + 2)
    elif isinstance(val, list):
        if all(not isinstance(v, (dict, list)) for v in val):
            out.append(f'{pad}{key}: [' + ', '.join(str(v) for v in val) + ']')
        else:
            out.append(f'{pad}{key}:')
            for item in val:
                first = True
                for k, v in item.items():
                    out.append(f'{pad}  - {k}: {v}' if first else f'{pad}    {k}: {v}')
                    first = False
    else:
        out.append(f'{pad}{key}: {val}')


for entry in data:
    first = True
    for k, v in entry.items():
        if first:
            out.append(f'- {k}: {v}')
            first = False
        else:
            emit(k, v, 2)
out.append('# <<< L2 executioner')
text = '\n'.join(out) + '\n'
assert yaml.safe_load(text) == data, 'expanded block differs'
print(text, end='')
