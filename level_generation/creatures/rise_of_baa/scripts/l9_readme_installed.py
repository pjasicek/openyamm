#!/usr/bin/env python3
"""Lane L9: mark a family's README installed: the "## State ...: candidate built and gated; waiting for ..." heading
becomes "## State (2026-12-11): installed", with an install paragraph under it.
Usage: l9_readme_installed.py <family> <engine sha256> <grip note>"""
import re
import sys
from pathlib import Path

fam, sha, grip = sys.argv[1:4]
p = Path(__file__).resolve().parents[2] / f'rob_{fam}_claude' / 'README.md'
text = p.read_text()
head = re.search(r'^## State \(2026-12-11\): candidate built and gated; waiting for "install rob_\w+"$', text, re.M)
assert head, 'state heading not found'
note = (f'## State (2026-12-11): installed\n\n'
        f'Installed 2026-12-11 (coordinator: "install rob_{fam}") with `rise_of_baa/scripts/l9_install.sh`: '
        f'`tools/install_model.py export/rob_{fam}.glb --engine` → `assets_source/engine/models/rob_{fam}.glb` '
        f'(sha256 {sha}, equal to the gated export; `review/gates/final/install_sha256.txt`), runtime copy in '
        f'`assets_dev/engine/models/`. {grip} The viewer is rebuilt from the engine copy '
        f'(`review/viewer/rob_{fam}_<t>_installed.glb`, check_viewer passed, '
        f'`review/gates/final/check_viewer_installed.log`); composite row published (`work/row.json`, '
        f'check_composite.mjs: every family ready). Draft binding: `rise_of_baa/bindings_draft.yml` block "L9 {fam}" '
        f'(the base\'s scale, clips, events and prop; MonList height and radius equal the base\'s). Lease released.\n\n'
        f'Before the install:')
text = text[:head.start()] + note + text[head.end():]
p.write_text(text)
print('UPDATED', p)
