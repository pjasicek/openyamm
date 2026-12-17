#!/usr/bin/env python3
"""Lane L9, one-off: mark rob_ancient_vampire's README installed (its heading differs from l9_readme_installed.py's)
and record the base-shape departure the coordinator asked for (2026-12-11)."""
from pathlib import Path

p = Path(__file__).resolve().parents[2] / 'rob_ancient_vampire_claude' / 'README.md'
text = p.read_text()
old = '## State (2026-12-11): candidate built with its head set; waiting for "install rob_ancient_vampire"\n'
assert old in text
new = ('## State (2026-12-11): installed\n\n'
       'Installed 2026-12-11 (coordinator: "ANCIENT VAMPIRE: install") with `tools/install_model.py --engine` as '
       '`assets_source/engine/models/rob_ancient_vampire.glb` (sha256 32d7fcca91cb3aeec80b0b05c965816b88d51951ee8f4e3201192644e0306d92, '
       'equal to `export/rob_ancient_vampire.glb` and to the final gates\' `review/gates/final/sha256.txt`; '
       '`review/gates/final/install_sha256.txt`). Viewer rebuilt from the engine copy, check_viewer passed; composite row '
       'published (check_composite.mjs: every family ready). Draft binding: `rise_of_baa/bindings_draft.yml` block '
       '"L9 ancient_vampire" (monster 741, the MM9 Nosferatu\'s clips, events and script clips, scale 100 kept). '
       'Lease released.\n\n'
       'Base-shape departure (coordinator, 2026-12-11): Maestro xm1219\'s spiked sleeves (long fringed sleeves with '
       'spikes hanging from the arms) are not modelled; the base Nosferatu robe\'s shape is kept and only repainted '
       '(`review/vs_maestro_a.png`).\n\n'
       '### Candidate notes\n')
p.write_text(text.replace(old, new))
print('UPDATED', p)
