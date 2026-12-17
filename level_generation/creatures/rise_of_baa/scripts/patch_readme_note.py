#!/usr/bin/env python3
"""One-off edit of readme_install_note.py (lane L8, batch 3): the validation line comes from the latest
rise_of_baa/work_l8_validate_actor_models.log instead of batch 2's numbers; extra notes for the Earth Elemental's
glow and the Titan's sword. Atomic write."""
import os
from pathlib import Path

p = Path(__file__).resolve().parent / 'readme_install_note.py'
t = p.read_text()
old = ("               f'- `openyamm --headless-validate-actor-models --all-worlds`: 1,378 descriptors on 416 models, 0 refused '\n"
       "               f'(no complaint about the unbound model).\\n'\n")
new = ("               f'- `openyamm --headless-validate-actor-models --all-worlds`: {VALIDATION} '\n"
       "               f'(no complaint about the unbound model).\\n'\n")
assert old in t
t = t.replace(old, new, 1)
old = "EXTRA = {\n"
new = ("LOG = REPO / 'level_generation/creatures/rise_of_baa/work_l8_validate_actor_models.log'\n"
       "VALIDATION = next(line.split(': ', 1)[1].strip() for line in LOG.read_text().splitlines()\n"
       "                  if line.startswith('Actor models'))\n"
       "EXTRA = {\n"
       "    'earth_elemental': '- Tier C (Magma) glows: only its skin material carries the emission (crack mask, '\n"
       "                       'pulse); check it in game with bloom on and off.\\n',\n"
       "    'titan': '- The sword is its own attachment, `engine/models/rob_titan_sword.glb` (the MM7 sword with an '\n"
       "             'emissive blade), installed beside it.\\n',\n")
t = t.replace(old, new, 1)
tmp = p.with_name('.readme_install_note.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)
print('ok')
