#!/usr/bin/env python3
"""Writes data_leadc.js: the five characters of lead C's batch (24 December 2026), installed models against the new ones.

Page: opus_wave/viewer/index.html?set=leadc. The new side reads export/ and proposed_rows.yml of each project, so nothing has to be installed.
The old side reads work/before_install once it exists, else assets_source.
"""
import json
import subprocess

from build_data import CREATURES, HERE, ROLES, ROOT, UP, rows, side

BEFORE = '93da15f95c'       # last commit before the batch
RENAMED = {'mm8_m456.glb': 'mm8_m456_opus.glb', 'mm8_m456_sword.glb': 'mm8_m456_sword_opus.glb'}    # installed name: name in export/
BATCH = [  # model, name, world, what to look at, pictures
    ('mm8_m432', 'Dark elf warrior', 'MM8', 'Not installed. New, stronger attack and closed shoulders since 25 December. Known: after the blow he looks past you for a moment; when he lies dead, his head rests on his arm, about 10 cm above the ground.',
     [('stopb/game_tiers_sprites.png', 'All three beside the sprites'), ('stopb/game_close.png', 'In the game: close'), ('stopb/game_fight.png', 'In the game: fight')]),
    ('mm7_m410', 'Thief', 'MM7', 'Not installed. New dagger attack. Known: when he stands right in front of you, hand and dagger are below the picture at the hit.',
     [('stopb/game_close.png', 'In the game: close'), ('stopb/game_fight.png', 'In the game: fight'), ('stopb/game_faces.png', 'In the game: faces')]),
    ('mm7_m222', 'Soldier woman', 'MM7', 'Not installed. New attack since 25 December: both hands over the helmet, the whole body drives a deep cut. Known: for a moment in the death the shoulder plate cuts into the sleeve; the helmet looks dull in the dark.',
     [('stop_b/beside_sprite.png', 'Beside the sprite'), ('stop_b/game_old_new.png', 'In the game: old and new'), ('stop_b/game_fight.png', 'In the game: fight')]),
    ('mm8_m456', 'Dragon hunter', 'MM8', 'Not installed. New attack since 25 December: arm clear of the face, cut carries through to his right. Known: very close up the green patches look a little like camouflage.',
     [('stopb/sprite_old_new.png', 'Sprite, before the repaint, now'), ('stopb/game_close.png', 'In the game: new above, installed below'), ('stopb/game_fight.png', 'In the game: fight (before the repaint)')]),
    ('mm8_m460', 'Cleric of the Sun', 'MM8', 'Not installed. New face, staff arm, strike and cast since 25 December. The robe no longer trembles. Known: in the run a front corner of the hem lifts for a moment.',
     [('B_tiers_beside_sprites.png', 'All three beside the sprites'), ('B_ingame_close.png', 'In the game: new above, installed below'), ('B_ingame_strike.png', 'In the game: staff strike (before the repaint)')]),
]


def main():
    result = []
    for model, name, world, look, pictures in BATCH:
        project = CREATURES / f'{model}_opus'
        actors = f'assets_dev/worlds/{world.lower()}/models/actors.yml'
        before = subprocess.run(['git', '-C', str(ROOT), 'show', f'{BEFORE}:{actors}'], capture_output=True, text=True, check=True).stdout
        old_rows, new_rows = rows(before, model), rows((project / 'proposed_rows.yml').read_text(), model)
        source = ROOT / f'assets_source/worlds/{world.lower()}/models'
        backup = project / 'work/before_install'
        saved = {p.name: p for p in backup.rglob('*.glb') if not {'assets_dev', 'cooked'} & set(p.relative_to(backup).parts)}
        old, new = lambda f: saved.get(f, source / f), lambda f: project / 'export' / RENAMED.get(f, f)
        review = project / 'review'
        missing = [file for file, _ in pictures if not (review / file).exists()]
        assert not missing, (model, missing)
        result.append({'id': model, 'name': name, 'world': world, 'look': look, 'tiers': [{'skin': r['skin'], 'label': r['descriptor']} for r in new_rows],
                       'old': side(model, old(f'{model}.glb'), old_rows, old), 'new': side(model, new(f'{model}.glb'), new_rows, new),
                       'pictures': [[UP + str((review / file).relative_to(ROOT)), text] for file, text in pictures]})
    (HERE / 'data_leadc.js').write_text('// Written by build_leadc.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                        + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], len(r['tiers']), 'tiers', r['old']['triangles'], r['new']['triangles'], r['new']['clips'], r['new']['extra'], [a['url'][-40:] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
