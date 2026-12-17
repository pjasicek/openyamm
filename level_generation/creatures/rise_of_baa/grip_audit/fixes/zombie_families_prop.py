#!/usr/bin/env python3
"""Grip fixes: the zombie's tiers A and B in viewer/families.json show their held club, the thinned forearm
(engine/models/rob_zombie_forearm.glb on the Sword joint), as tier C shows its pickaxe. Edits the file in place,
keeping its indentation; prints the tiers changed."""
import json
from pathlib import Path

P = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/viewer/families.json')
text = P.read_text()
doc = json.loads(text)
rows = doc if isinstance(doc, list) else doc.get('families', doc)
row = next(r for r in rows if r.get('id') == 'zombie')
for t in row['tiers']:
    if t['skin'] in ('rob_zombie_a', 'rob_zombie_b'):
        t['prop'] = ['assets_source/engine/models/rob_zombie_forearm.glb', 'Sword']
        print('prop', t['skin'], t['prop'])
indent = 1 if text.startswith('[\n {') or text.startswith('{\n "') else 2
P.write_text(json.dumps(doc, indent=indent, ensure_ascii=False) + ('\n' if text.endswith('\n') else ''))
