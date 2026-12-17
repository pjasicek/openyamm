#!/usr/bin/env python3
"""One-off edit of bindings_l8.py (lane L8, 2026-12-10): a family may bind an installed base model as it is
("model" and per-tier skins in the spec; the Dire Wolf Yearling uses MM8's Dire Wolf A sprite, so its draft binds
mm8_wolf with skin wolf_a and no new model)."""
import os
from pathlib import Path

p = Path(__file__).resolve().parent / 'bindings_l8.py'
t = p.read_text()
old = "        e = {'descriptor': name, 'monster_ids': [mid], 'model': f'engine/models/rob_{fam}.glb',\n"
new = "        e = {'descriptor': name, 'monster_ids': [mid], 'model': spec.get('model', f'engine/models/rob_{fam}.glb'),\n"
assert old in t
t = t.replace(old, new, 1)
old = """    lines = [f'# >>> L8 {fam}',
             f'# --- Rise of Baa {", ".join(t[0] for t in spec["tiers"])} (lane L8, {spec["route"]}; project',
             f'#     level_generation/creatures/{spec["project"]}/). Installed 2026-12-10 (user: "Approve, install T '
             f'families"): assets_source/engine/models/rob_{fam}.glb.',"""
new = """    lines = [f'# >>> L8 {fam}',
             f'# --- Rise of Baa {", ".join(t[0] for t in spec["tiers"])} (lane L8, {spec["route"]}; project',
             f'#     level_generation/creatures/{spec["project"]}/). ' + spec.get('status', 'Installed 2026-12-10 (user: '
             f'"Approve, install T families"): assets_source/engine/models/rob_{fam}.glb.'),"""
assert old in t
t = t.replace(old, new, 1)
old = "    'zombie': {"
new = """    'dire_wolf': {'base': ('mm8', 'Dire Wolf A'), 'project': 'none (no model)', 'route': 'MM8\\'s own wolf as it is',
                  'model': 'worlds/mm8/models/mm8_wolf.glb',
                  'status': 'No new model: Rise of Baa draws 910-912 with MM8\\'s Dire Wolf A sprite (m513, no tint).',
                  'note': 'Open decision dire_wolf (composite viewer): bind as is (recommended) or a younger-looking T.',
                  'tiers': [('Dire Wolf Yearling', 910, 'wolf_a'), ('Dire Wolf Yearling (911)', 911, 'wolf_a'),
                            ('Dire Wolf Yearling (912)', 912, 'wolf_a')]},
    'zombie': {"""
assert old in t
t = t.replace(old, new, 1)
tmp = p.with_name('.bindings_l8.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
