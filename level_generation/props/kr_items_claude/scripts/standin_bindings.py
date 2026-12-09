#!/usr/bin/env python3
"""Wave 1: every one of Kore's 47 item icons bound to a ground model (P.md section 5 and P_INVENTORY.md 6; the user
met the magenta placeholder on a dungeon floor, GI). An icon whose own model is not installed borrows the engine
ground model of its `like` item (baseline/systems/items.yml): the like item's "Pic File" in the engine's items.txt,
then that icon's row in assets_dev/engine/world_items/items.yml (model, length, bounds), unchanged.

Writes ../items_binding.yml (schema openyamm.itemModels.v1, the rows lane W's build merges into
worlds/kore/world_items/items.yml). Rows of icons with their own installed model (OWN, filled as wave 1's item
models land) are kept as written by the item route; the rest are stand-ins and say so.

    python3 scripts/standin_bindings.py
"""
import os
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
ITEMS = REPO / 'level_generation/projects/web_world2/kore/baseline/systems/items.yml'
ENGINE_TABLE = REPO / 'assets_dev/engine/data_tables/items.txt'
ENGINE_MODELS = REPO / 'assets_dev/engine/world_items/items.yml'
OUT = HERE / 'items_binding.yml'
LEDGER = HERE / 'ledger.json'   # icons whose own model is installed (scripts/install_kr.py writes it)
BOUNDS = {}                    # bounds of own rows as item_model_shapes.py last wrote them (kept across rewrites)


def own_rows():
    """The ledger's installed icons, with the bounds the current binding file already holds for them."""
    import json
    import re
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    old = OUT.read_text() if OUT.exists() else ''
    rows = {}
    for icon, entry in ledger.items():
        row = {'model': entry['model'], 'length': entry['length'], 'bounds': None}
        m = re.search(r'icon: ' + re.escape(icon) + r', model: ' + re.escape(entry['model']) +
                      r', length: [0-9.]+, bounds: \[([^\]]+)\]', old)
        if m:
            row['bounds'] = [float(v) for v in m.group(1).split(',')]
        rows[icon] = row
    return rows


def main():
    OWN = own_rows()
    pics = {}
    for line in ENGINE_TABLE.read_text(errors='replace').splitlines()[1:]:
        cells = line.split('\t')
        if len(cells) > 1 and cells[0].strip().isdigit():
            pics[int(cells[0])] = cells[1].strip()
    models = {r['icon']: r for r in yaml.safe_load(ENGINE_MODELS.read_text())['items']}
    items = yaml.safe_load(ITEMS.read_text())['items']
    lines = ['schema: openyamm.itemModels.v1',
             '# Lane P (level_generation/props/kr_items_claude/scripts/standin_bindings.py): every Kore item icon bound.',
             '# A stand-in row borrows the engine ground model of the item\'s `like` (baseline/systems/items.yml) until',
             '# its own model is installed (tools/install_model.py --world-items --world kore).',
             'items:']
    seen, standins = set(), 0
    for key, item in items.items():
        if not isinstance(item, dict) or item['icon'] in seen:
            continue
        icon = item['icon']
        seen.add(icon)
        if icon in OWN:
            r = OWN[icon]
            note = f"{item['id']} {key}: own model (lane P, kr_items_claude)"
        else:
            like_icon = pics.get(int(item['like']))
            r = models.get(like_icon)
            if r is None:
                raise SystemExit(f'{icon}: like item {item["like"]} (icon {like_icon}) has no engine ground model')
            note = f"{item['id']} {key}: stand-in, the model of like item {item['like']} ({like_icon})"
            standins += 1
        if r.get('bounds'):
            bounds = ', '.join(f'{v:g}' for v in r['bounds'])
            lines.append(f"  - {{icon: {icon}, model: {r['model']}, length: {r['length']:g}, bounds: [{bounds}]}}"
                         f"   # {note}")
        else:   # a fresh install: tools/item_model_shapes.py adds the bounds next
            lines.append(f"  - {{icon: {icon}, model: {r['model']}, length: {r['length']:g}}}   # {note}")
    tmp = OUT.with_suffix('.tmp')
    tmp.write_text('\n'.join(lines) + '\n')
    os.replace(tmp, OUT)
    print(f'{OUT}: {len(seen)} icons, {standins} stand-ins')


main()
