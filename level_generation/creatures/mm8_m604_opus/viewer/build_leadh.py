#!/usr/bin/env python3
"""Writes data_leadh.js: lead H's characters (26 December 2026), installed models against the new ones.

Page: opus_wave/viewer/index.html?set=leadh. The new side reads ready/ of each project (GLBs, and the row patch applied to
a temporary copy of actors.yml), so nothing has to be installed. The old side reads work/before_install once it exists,
else assets_source. A character without ready/ is left out.
"""
import json
import subprocess
import tempfile
from pathlib import Path

from build_data import CREATURES, HERE, ROLES, ROOT, UP, rows, side

BEFORE = '3c04ca9afb'       # last commit before the batch
BATCH = [  # model, name, world, what to look at, pictures (paths in review/); filled in when a candidate is ready
    ('mm8_m604', 'Ether Knight', 'MM8', 'Not installed.', []),
]


def patched(actors, patch):
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / 'actors.yml'
        subprocess.run(['patch', '-s', '-o', str(out), str(ROOT / actors), str(patch)], check=True)
        return out.read_text()


def main():
    result = []
    for model, name, world, look, pictures in BATCH:
        project = CREATURES / f'{model}_opus'
        ready = project / 'ready'
        if not (ready / f'{model}.glb').exists():
            print(model, 'left out: no ready/ yet')
            continue
        actors = f'assets_dev/worlds/{world.lower()}/models/actors.yml'
        before = subprocess.run(['git', '-C', str(ROOT), 'show', f'{BEFORE}:{actors}'], capture_output=True, text=True, check=True).stdout
        whole = ready / 'actors_rows.yml'  # the new rows themselves, or a patch of actors.yml
        patch = next((ready / n for n in ('actors_rows.patch', 'actors.diff') if (ready / n).exists()), None)
        backup = project / 'work/before_install'
        installed = (backup / 'actors.yml').exists()  # the install: the rows are live and the old model is source_<model>.glb
        saved = {p.name.removeprefix('source_'): p for p in backup.rglob('*.glb') if not {'assets_dev', 'cooked'} & set(p.relative_to(backup).parts)}
        old_rows, new_rows = rows(before, model), rows((ROOT / actors).read_text() if installed else patched(actors, patch) if patch else whole.read_text(), model)
        source = ROOT / f'assets_source/worlds/{world.lower()}/models'
        old, new = lambda f: saved.get(f, source / f), lambda f: ready / f
        review = project / 'review'
        missing = [file for file, _ in pictures if not (review / file).exists()]
        assert not missing, (model, missing)
        result.append({'id': model, 'name': name, 'world': world, 'look': look.replace('Not installed.', 'Installed; left is the model before.') if installed else look, 'tiers': [{'skin': r['skin'], 'label': r['descriptor']} for r in new_rows],
                       'old': side(model, old(f'{model}.glb'), old_rows, old), 'new': side(model, new(f'{model}.glb'), new_rows, new),
                       'pictures': [[UP + str((review / file).relative_to(ROOT)), text] for file, text in pictures]})
    (HERE / 'data_leadh.js').write_text('// Written by build_leadh.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                        + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], [t['skin'] for t in r['tiers']], r['old']['triangles'], r['new']['triangles'], r['new']['clips'], r['new']['extra'], r['new']['stride'], r['new']['impact'], [a['url'][-40:] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
