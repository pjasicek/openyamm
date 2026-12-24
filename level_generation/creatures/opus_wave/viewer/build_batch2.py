#!/usr/bin/env python3
"""Writes data_batch2.js: the five characters of lead A's second batch (24 December 2026), old against new.

Page: opus_wave/viewer/index.html?set=batch2. The old bindings come from the last commit before the batch, the old models from each project's
work/before_install, so this stops working once those folders are cleaned. Run again after an install.
"""
import json
import subprocess

import yaml

from build_data import CREATURES, HERE, ROLES, ROOT, UP, rows, side

BEFORE = 'b995ddb0c4'
BATCH = [  # model, name, world, what to look at, pictures
    ('mm7_m154', 'Archer', 'MM7', 'New bow and arrow of his own. He turns his head less than before, so that a helmet horn never goes through the arrows.',
     [('stop_b/installed_old_new.png', 'In the game: old and new'), ('stop_b/installed_shot.png', 'In the game: shooting')]),
    ('mm7_m422', 'Vampire', 'MM7', 'New body, clothes and movements.',
     [('stop_b/old_new.png', 'Test copy in the game: old and new'), ('stop_b/game_faces.png', 'Test copy in the game: faces'), ('stop_b/game_fight.png', 'Test copy in the game: fight')]),
    ('mm8_m416', 'Pirate woman', 'MM8', 'New crossbow, bolt and quiver. Look at the right hand on the crossbow. Known: a thin dark gap at the right elbow close up, and the right wrist bends far for a moment in Hit.',
     [('installed/1_old_new.png', 'In the game: old left, new right'), ('installed/2_shot.png', 'In the game: shooting'), ('installed/3_dead.png', 'In the game: dead')]),
    ('mm7_m218', 'Elven warrior', 'MM7', 'New spear and a new thrust. The vines are finer than on the old one. Known: a dark patch on the little fingers very close up; the violet and red cloth is a little light.',
     [('installed/old_new_close.png', 'In the game: old above, new below'), ('installed/old_new_faces.png', 'Faces in the game'), ('installed/old_new_fight.png', 'Fight: old above, new below'), ('installed/old_new_dead.png', 'Dead: old and new')]),
    ('mm8_m656', 'Mercenary', 'MM8', 'New sword and scabbard, new overhead chop. His colours are brighter than on the old one. Known: studs look angular close up, and three flaps at the hem are a little soft.',
     [('installed/close.png', 'In the game: new above, old below'), ('stopb/game_faces.png', 'Test copy in the game: faces'), ('installed/fight.png', 'Fight, new only'), ('installed/dead.png', 'Dead: new above, old below')]),
]


def main():
    result = []
    for model, name, world, look, pictures in BATCH:
        actors = f'assets_dev/worlds/{world.lower()}/models/actors.yml'
        before = subprocess.run(['git', '-C', str(ROOT), 'show', f'{BEFORE}:{actors}'], capture_output=True, text=True, check=True).stdout
        new_rows, old_rows = rows((ROOT / actors).read_text(), model), rows(before, model)
        source = ROOT / f'assets_source/worlds/{world.lower()}/models'
        saved = {p.name: p for p in (CREATURES / f'{model}_opus/work/before_install/assets_source').rglob('*.glb')}
        tiers = []
        for row in new_rows:
            if row['skin'] not in [t['skin'] for t in tiers]:
                tiers.append({'skin': row['skin'], 'label': row['descriptor']})
        review = CREATURES / f'{model}_opus/review'
        missing = [file for file, _ in pictures if not (review / file).exists()]
        assert not missing, (model, missing)
        result.append({'id': model, 'name': name, 'world': world, 'look': look, 'tiers': tiers,
                       'old': side(model, saved[f'{model}.glb'], old_rows, lambda f: saved.get(f, source / f)),
                       'new': side(model, source / f'{model}.glb', new_rows, lambda f: source / f),
                       'pictures': [[UP + str((review / file).relative_to(ROOT)), text] for file, text in pictures]})
    (HERE / 'data_batch2.js').write_text('// Written by build_batch2.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                         + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], len(r['tiers']), 'tiers', r['old']['triangles'], r['new']['triangles'], r['new']['clips'], [a['node'] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
