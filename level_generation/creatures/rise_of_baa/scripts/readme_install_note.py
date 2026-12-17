#!/usr/bin/env python3
"""Lane L8: record an engine install in a T family's README: the status line becomes "installed" and an "Installed"
section (sha256 of the engine source and cooked copy, binding draft, validation) is written or replaced.

    readme_install_note.py <family> [...]"""
import hashlib
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
LOG = REPO / 'level_generation/creatures/rise_of_baa/work_l8_validate_actor_models.log'
VALIDATION = next(line.split(': ', 1)[1].strip() for line in LOG.read_text().splitlines()
                  if line.startswith('Actor models'))
EXTRA = {
    'earth_elemental': '- Tier C (Magma) glows: only its skin material carries the emission (crack mask, '
                       'pulse); check it in game with bloom on and off.\n',
    'titan': '- The sword is its own attachment, `engine/models/rob_titan_sword.glb` (the MM7 sword with an '
             'emissive blade), installed beside it.\n',
    'bat': '- Cook sidecar: `assets_source/engine/models/rob_bat.cook.yml` (copy of `mm6_bat.cook.yml`, back_faces keep) was '
           'put beside the source before the install (install_model.py copies only the GLB; cook_models.py reads the '
           'sidecar). The cooked copy keeps every triangle (3,537 / 1,763 / 883 / 441), as mm6_bat\'s does.\n',
    'zombie': '- Tiers A and B only. Tier C (Plague Zombie): the user chose parts + repaint (shirt, helmet, boot, pickaxe '
              'prop with a socket, Meshy repaint of C); rob_zombie is reinstalled when C is done.\n',
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


for fam in sys.argv[1:]:
    readme = REPO / f'level_generation/creatures/rob_{fam}_claude/README.md'
    text = readme.read_text()
    text = re.sub(r'Status: \*\*candidate, not installed\*\*[^.]*\.',
                  'Status: **installed** in the engine 2026-12-10 (user approved the T pilot: "Approve, install T '
                  'families").', text, count=1)
    src = REPO / f'assets_source/engine/models/rob_{fam}.glb'
    dev = REPO / f'assets_dev/engine/models/rob_{fam}.glb'
    section = (f'## Installed (2026-12-10)\n\n'
               f'- `python3 tools/install_model.py level_generation/creatures/rob_{fam}_claude/export/rob_{fam}.glb '
               f'--engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).\n'
               f'- Source `assets_source/engine/models/rob_{fam}.glb` sha256 `{sha(src)}` (= export); cooked '
               f'`assets_dev/engine/models/rob_{fam}.glb` sha256 `{sha(dev)}`.\n'
               + EXTRA.get(fam, '') +
               f'- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 {fam}` (`scripts/bindings_l8.py`: the '
               f'base\'s binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.\n'
               f'- `openyamm --headless-validate-actor-models --all-worlds`: {VALIDATION} '
               f'(no complaint about the unbound model).\n'
               f'- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.\n')
    if '## Installed (2026-12-10)' in text:
        text = re.sub(r'## Installed \(2026-12-10\)\n.*?(?=\n## |\Z)', section, text, flags=re.S)
    else:
        text = text.replace('\n## Open', '\n' + section + '\n## Open', 1) if '\n## Open' in text else text + '\n' + section
    readme.write_text(text)
    print('README', fam)
