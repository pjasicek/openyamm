#!/usr/bin/env python3
"""Writes data_leadd.js: lead D's characters (25 December 2026), installed models against the new ones.

Page: opus_wave/viewer/index.html?set=leadd. The new side reads ready/ of each project (GLBs, and the row patch applied to
a temporary copy of actors.yml), so nothing has to be installed. The old side reads work/before_install once it exists,
else assets_source. A character without ready/ is left out.
"""
import json
import subprocess
import tempfile
from pathlib import Path

from build_data import CREATURES, HERE, ROLES, ROOT, UP, rows, side

BEFORE = '93da15f95c'       # last commit before the batch
BATCH = [  # model, name, world, what to look at, pictures
    ('mm7_m174', 'Cleric of the Sun', 'MM7', 'Not installed. The crown of flames at the attack is a game effect and is missing here; see the pictures. Known: in the fall a shin shows through the hem for a few frames.',
     [('stopb/game_close.png', 'In the game: close'), ('stopb/game_attack.png', 'In the game: attack with the crown of flames'), ('stopb/game_faces.png', 'In the game: faces')]),
    ('mm6_mfp', 'Cutpurse in a sari', 'MM6', 'Not installed. Knife attack: she draws, stabs and puts the knife away. Known: cloth and braid sink up to 3 cm into the body when she falls.',
     [('stopC/game_close.png', 'In the game: close'), ('stopC/game_fight.png', 'In the game: fight'), ('stopC/game_faces.png', 'In the game: faces')]),
    ('mm6_dwa1', 'Dwarf', 'MM6', 'Not installed. New axe and shorter, heavier steps. Known: when he falls, the hem of the tunic still settles a little after the body lies still.',
     [('stopb/game_close.png', 'In the game: close'), ('stopb/game_fight.png', 'In the game: fight'), ('stopb/game_faces.png', 'In the game: faces')]),
    ('mm6_bar1', 'Magyar swordswoman', 'MM6', 'Not installed. Three blade colours, own casting gesture. Known: when she lies dead, the corners of the front scale piece sink about 5 cm into the hip.',
     [('final/1_game_front.png', 'In the game: front'), ('final/2_game_sword.png', 'In the game: sword'), ('stopB/game_close.png', 'In the game: new above, installed below (before the last touches)')]),
    ('mm6_natm', 'Cannibal', 'MM6', 'Not installed. Spear thrust, cast with the shield hand. Known: the thighs are painted plainer than the rest; in the wind-up of the cast the upper arm presses into the armpit.',
     [('stopB/game_close.png', 'In the game: new above, installed below'), ('stopB/game_attack.png', 'In the game: attack'), ('stopB/game_faces.png', 'In the game: faces')]),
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
        installed = (backup / 'actors.yml').exists()  # install_leadd.sh: the rows are live and the old model is source_<model>.glb
        saved = {p.name.removeprefix('source_'): p for p in backup.rglob('*.glb') if not {'assets_dev', 'cooked'} & set(p.relative_to(backup).parts)}
        old_rows, new_rows = rows(before, model), rows((ROOT / actors).read_text() if installed else patched(actors, patch) if patch else whole.read_text(), model)
        source = ROOT / f'assets_source/worlds/{world.lower()}/models'
        old, new = lambda f: saved.get(f, source / f), lambda f: ready / f
        review = project / 'review'
        missing = [file for file, _ in pictures if not (review / file).exists()]
        assert not missing, (model, missing)
        result.append({'id': model, 'name': name, 'world': world, 'look': look.replace('Not installed.', 'Installed 25 December; left is the model before.') if installed else look, 'tiers': [{'skin': r['skin'], 'label': r['descriptor']} for r in new_rows],
                       'old': side(model, old(f'{model}.glb'), old_rows, old), 'new': side(model, new(f'{model}.glb'), new_rows, new),
                       'pictures': [[UP + str((review / file).relative_to(ROOT)), text] for file, text in pictures]})
    (HERE / 'data_leadd.js').write_text('// Written by build_leadd.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                        + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], [t['skin'] for t in r['tiers']], r['old']['triangles'], r['new']['triangles'], r['new']['clips'], r['new']['extra'], r['new']['stride'], r['new']['impact'], [a['url'][-40:] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
