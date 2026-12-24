#!/usr/bin/env python3
"""Writes data_leadb.js: the five characters of lead B's batch (24 December 2026), old against new.

Page: opus_wave/viewer/index.html?set=leadb. Old bindings come from the last commit before the batch, old models from each project's
work/before_install. All five are installed; two extra entries show the necromancer woman's outfit and the bandit's attack against the versions
they replaced on the same day.
"""
import json
import subprocess

from build_data import CREATURES, HERE, ROLES, ROOT, UP, glb, rows, side as full_side
import build_data

BEFORE = 'b995ddb0c4'
INSTALLED_294 = CREATURES / 'mm7_m294_opus/work/before_reduce/source_mm7_m294.glb'
OLD_ATTACK = CREATURES / 'mm7_m226_opus/work/before_attack_fix/mm7_m226.glb'
OUTFIT_PICTURES = [('outfit_final/1_beside_original.png', 'In the game: original above, new outfit below'), ('outfit_final/2_tiers.png', 'In the game: all three colours'),
                   ('outfit_final/5_arms.png', 'In the game: arms'), ('outfit_final/4_legs.png', 'In the game: legs')]
BATCH = [  # id, model, name, world, what to look at, pictures
    ('mm8_m444', 'mm8_m444', 'Wererat', 'MM8', 'Installed. New body, clothes and movements; the sword is the old one. Known: from behind, detail 1 shows a small notch in the hem of the left trouser leg.',
     [('installed_old_new.png', 'In the game: old and new'), ('installed_fight.png', 'In the game: fight'), ('B_ingame_lods.png', 'Test copy in the game: distance versions')]),
    ('mm7_m226', 'mm7_m226', 'Bandit', 'MM7', 'Installed, with the lighter distance versions. New falchion.',
     [('installed_old_new.png', 'In the game: old and new'), ('installed_fight.png', 'In the game: fight'), ('B_ingame_faces.png', 'Test copy in the game: faces')]),
    ('mm7_m226_attack', 'mm7_m226', 'Bandit: new attack', 'MM7', 'Only the attack differs. Left: until this afternoon. Right: installed now: no stop after the cut, slower wind-up, front foot lands before the hit.',
     [('attack_fix/before_after_front.png', 'Frame by frame from the front'), ('attack_fix/before_after_side.png', 'Frame by frame from the side'), ('attack_fix/before_after_quarter.png', 'Frame by frame, three-quarter')]),
    ('mm8_m472', 'mm8_m472', 'Necromancer', 'MM8', 'Installed, with the new chest plate (six muscles). Known: in Detail 2 and Far, small angular steps at ear and jaw when you look from close up.',
     [('D_close.png', 'Chest plate: original, new, and until this afternoon'), ('D_tiers.png', 'In the game: all three colours'), ('installed_fight.png', 'In the game: fight (old plate)')]),
    ('mm7_m294', 'mm7_m294', 'Necromancer woman', 'MM7', 'Installed: nothing torn, net stockings, lighter distance versions. Known: when she walks, her right arm brushes through the hanging cape.',
     OUTFIT_PICTURES),
    ('mm7_m294_outfit', 'mm7_m294', 'Necromancer woman: outfit', 'MM7', 'Only the outfit and the distance versions differ. Left: until this afternoon. Right: installed now.',
     OUTFIT_PICTURES),
    ('mm6_thf', 'mm6_thf', 'Thief', 'MM6', 'Installed. New body, clothes, cloak and movements. Known: when he lies dead, the cloak has a jagged fold at his left hip.',
     [('stopP2_jerkin.png', 'Jerkin: original and game, below without the cloak'), ('stopB_tiers.png', 'In the game: all three colours'), ('stopB_fight.png', 'In the game: fight')]),
]


def triangles(document):
    try:
        return full_triangles(document)
    except StopIteration:       # no distance versions yet
        return [sum(document['accessors'][p['indices']]['count'] // 3 for p in document['meshes'][0]['primitives'])]


full_triangles, build_data.triangles = build_data.triangles, triangles


def main():
    result = []
    for key, model, name, world, look, pictures in BATCH:
        actors = f'assets_dev/worlds/{world.lower()}/models/actors.yml'
        before = subprocess.run(['git', '-C', str(ROOT), 'show', f'{BEFORE}:{actors}'], capture_output=True, text=True, check=True).stdout
        new_rows, old_rows = rows((ROOT / actors).read_text(), model), rows(before, model)
        source = ROOT / f'assets_source/worlds/{world.lower()}/models'
        saved = {p.name: p for p in (CREATURES / f'{model}_opus/work/before_install/assets_source').rglob('*.glb')}
        old, new = saved.get(f'{model}.glb', source / f'{model}.glb'), source / f'{model}.glb'
        if model == 'mm7_m294':
            new = source / f'{model}.glb'
        if key == 'mm7_m294_outfit':
            old, old_rows = INSTALLED_294, new_rows
        if key == 'mm7_m226_attack':
            old, new, old_rows = OLD_ATTACK, source / f'{model}.glb', new_rows
        tiers = []
        for row in new_rows:
            if row['skin'] not in [t['skin'] for t in tiers]:
                tiers.append({'skin': row['skin'], 'label': row['descriptor']})
        review = CREATURES / f'{model}_opus/review'
        missing = [file for file, _ in pictures if not (review / file).exists()]
        assert not missing, (model, missing)
        result.append({'id': key, 'name': name, 'world': world, 'look': look, 'tiers': tiers,
                       'old': full_side(model, old, old_rows, lambda f: source / f if key == 'mm7_m226_attack' else saved.get(f, source / f)),
                       'new': full_side(model, new, new_rows, lambda f: source / f),
                       'pictures': [[UP + str((review / file).relative_to(ROOT)), text] for file, text in pictures]})
    target = HERE / 'data_leadb.js'
    target.write_text('// Written by build_leadb.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                      + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], len(r['tiers']), 'tiers', r['old']['triangles'], r['new']['triangles'], r['new']['clips'], r['new']['extra'], [a['node'] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
