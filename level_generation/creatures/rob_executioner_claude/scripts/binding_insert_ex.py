#!/usr/bin/env python3
"""Put the expanded executioner binding block (scripts/binding_ex_expanded.yml) into rise_of_baa/bindings_draft.yml
after the "# <<< L2 archdevil" line, or replace an existing "L2 executioner" block in place. Atomic write; the whole
draft must still parse. Usage: binding_insert_ex.py"""
import os
from pathlib import Path
import yaml
F = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/bindings_draft.yml')
block = Path(__file__).with_name('binding_ex_expanded.yml').read_text()
text = F.read_text()
start, end = '# >>> L2 executioner\n', '# <<< L2 executioner\n'
if start in text:
    a = text.index(start); b = text.index(end) + len(end)
    text = text[:a] + block + text[b:]
else:
    anchor = '# <<< L2 archdevil\n'
    i = text.index(anchor) + len(anchor)
    text = text[:i] + '\n' + block + text[i:]
data = yaml.safe_load(text)
n = sum(1 for e in data if isinstance(e, dict) and str(e.get('descriptor', '')).startswith('Archdevil Executioner'))
assert n == 3, n
tmp = F.with_suffix('.yml.tmp')
tmp.write_text(text)
os.replace(tmp, F)
print('BINDING executioner entries', n, 'draft entries', len(data))
