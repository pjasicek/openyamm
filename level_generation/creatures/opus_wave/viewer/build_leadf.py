#!/usr/bin/env python3
"""Writes data_leadf.js: lead F's characters (26 December 2026), installed models against the new ones.

Page: opus_wave/viewer/index.html?set=leadf. The new side reads ready/ of each project (GLBs, and the row patch applied to
a temporary copy of actors.yml), so nothing has to be installed. The old side reads work/before_install once it exists,
else assets_source. A character without ready/ is left out.
"""
import json
import subprocess
import tempfile
from pathlib import Path

from build_data import CREATURES, HERE, ROLES, ROOT, UP, rows, side

BEFORE = '8becddffa6'       # last commit before the batch
BATCH = [  # model, name, world, what to look at, pictures (paths in review/)
    ('mm6_mer1', 'Merchant', 'MM6', 'Not installed. Finished 27 December: new paint, hands, death gesture and club grip as on the sprite, light distance versions. Known: the violet and the red robe are much darker than the sprite in the tomb (the shader darkens dark colours there); pointed hair edge over the ears; small corner in the right flank during the blow; the shaft cuts the belt loop when drawn; eyes stay open on the corpse.',
     [('claude/stopE/game_board.png', 'In the game: standing, corpse, blow, hit, death, run'), ('claude/stopE/point5_colours.png', 'Colours by day and in the tomb beside the sprite'), ('claude/stopE/point1_death.png', 'Death: before, now, sprite'), ('claude/stopE/switch.png', 'The three distance switches')]),
    ('mm7_m470', 'Ghoul', 'MM7', 'Not installed. Finished 27 December: new paint, claws, hair, corpse on the floor, light distance versions. Known: skin by day brighter than the sprite; one bend in the mane while idling; eyes angular from below; right arm thin in the bracer mouth when bent hard; toes merge on the raised foot at the second distance.',
     [('claude/stopD/game_day_dungeon.png', 'In the game: the version before the last fixes, now, original sprite'), ('claude/stopD/d_corpse.png', 'The corpse: sprite, before, now'), ('claude/stopD/d_hand.png', 'Claws: sprite, before, now'), ('claude/stopE/switch_LOD1_LOD2.png', 'Second distance switch, nearer level left')]),
    ('mm7_m430', 'Wight', 'MM7', 'Not installed. Finished 27 December: new paint, black claws, robe that streams out in the blow and swings up in the hit as on the sprite, torn hem without a plate, light distance versions. Known: skull brighter than the sprite by day, red robe darker in the dungeon; sleeve openings wider than on the sprite; a small light fold in the dagger sleeve during the blow; one sleeve end passes through the robe for a frame or two in the fall; shoulders a fifth thinner from the side; coarse fists at the last two distances.',
     [('claude/stopE/lining_board.jpg', 'In the game by day and in the dungeon: new left, original sprite right'), ('claude/stopE/point_2_attack.jpg', 'The blow: sprite above, new below'), ('claude/stopE/point_3_hit.jpg', 'The hit reaction: sprite above, new below'), ('claude/stopE/level_switches.jpg', 'The three distance switches')]),
    ('mm7_m438', 'Zombie', 'MM7', 'Not installed. Finished 27 December: new paint, torn trousers and shin, corpse on the floor, light distance versions. Known: skin darker than the sprite in the dungeon; the club arm rises a little early in the walk; torn arm thinner from the side; round cheek hole and small jags on the headband close up; the sprite spits blood while idling, which needs a game effect.',
     [('claude/stopE/game_day.jpg', 'In the game by day: original sprite, installed, new'), ('claude/stopE/game_dungeon.jpg', 'In the game: dungeon'), ('claude/stopE/08_corpse.jpg', 'The corpse with heights over the floor'), ('claude/stopE/switch.jpg', 'The distance versions')]),
    ('mm8_m440', 'Ogre', 'MM8', 'Not installed. Finished 27 December: neck behind the helmet and chest corrected, new face, paint, mail skirt and club grip, full swing over the shoulder, corpse on the floor, light distance versions. Known: a sharp corner of the skirt at the raised left hip in the blow, a small one at the belt in the walk; thigh shows for a moment beside the loincloth; the club almost rests behind the shoulder; ragged eye openings close up; arm pelts bulkier than on the sprite; a little lighter than the sprite by day; flat helmet at the last distance; the attack is a quarter second longer than a test expects.',
     [('claude/e/8_game.png', 'In the game: day and dungeon beside the sprite, blow, death, corpse'), ('claude/e/6_paint.png', 'Face, shoulders, guards'), ('claude/e/2_wind_up.png', 'The swing'), ('claude/e/1_corpse.png', 'The corpse'), ('claude/e/7_switch.png', 'The distance versions')]),
]


def patched(actors, patch):
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / 'actors.yml'
        subprocess.run(['patch', '-s', '-o', str(out), str(ROOT / actors), str(patch)], check=True)
        return out.read_text()


def main():
    result = []
    for model, name, world, look, pictures in BATCH:
        project = CREATURES / f'{model}_astra'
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
    (HERE / 'data_leadf.js').write_text('// Written by build_leadf.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                        + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], [t['skin'] for t in r['tiers']], r['old']['triangles'], r['new']['triangles'], r['new']['clips'], r['new']['extra'], r['new']['stride'], r['new']['impact'], [a['url'][-40:] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
