#!/usr/bin/env python3
"""Writes data_leade.js: lead E's characters (26 December 2026), installed models against the new ones.

Page: opus_wave/viewer/index.html?set=leade. The new side reads ready/ of each project (GLBs, and the row patch applied to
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
    ('mm6_natf', 'Cannibal woman', 'MM6', 'Not installed. Dressed like the sprite: breast piece, pelt and loin cloth instead of the full dress of the installed model. Known: feathers and pelt lighter than the sprite; she ducks less than the sprite when hit; crown of the hair a little flat; small dark flecks in the belt at the back; bright collar rim.',
     [('claude/final/01_five_views.png', 'Beside the sprite'), ('claude/final/02_attack_film.png', 'Attack'), ('claude/final/03_hit_beside_native.png', 'Hit beside the sprite'), ('claude/final/04_game_day.png', 'In the game by day'), ('claude/final/04_game_dungeon.png', 'In a dungeon'), ('claude/final/05_levels.png', 'The four levels')]),
    ('mm8_m632', 'Dark dwarf', 'MM8', 'Not installed. Known: mail lies over the edge of the belt when he leans; the left ankle is a little thick; the right wrist is bent hard at the crossbow.',
     [('claude/final/five_views.png', 'Beside the sprite'), ('claude/final/head.png', 'Head'), ('claude/final/hands.png', 'Hands'), ('claude/final/attack_right.png', 'Attack from his right'), ('claude/final/game_day.png', 'In the game by day'), ('claude/final/game_dungeon.png', 'In a dungeon'), ('claude/final/levels.png', 'The four levels')]),
    ('mm7_m214', 'Elf archer', 'MM7', 'Not installed. Completely new head. Known: the arrow cuts a few millimetres into the closing hand; hips of the corpse 4 cm above the floor; the fur edge has small teeth at one metre; thin pale lines along the locks of the brown-haired look; flat toe ends.',
     [('claude/stop_c/body_five.jpg', 'Beside the sprite'), ('claude/stop_c/head_eight.jpg', 'Head'), ('claude/stop_c/film_attack.jpg', 'The shot'), ('claude/stop_c/film_death.jpg', 'Death'), ('claude/stop_c/game_day.jpg', 'In the game by day'), ('claude/stop_c/game_dark.jpg', 'In a dungeon'), ('claude/stop_c/levels.jpg', 'Far levels')]),
    ('mm7_7m452', 'Goblin man', 'MM7', 'Not installed. Finished with its far levels. Nine looks: try them all. Completely new texture and a real attack (the old model played Standing). Known: the toes slide back 4 to 5 cm just before lift-off in walk and run; soft tone borders at shoulders and nape; a loose hair triangle below the topknot in the blow; lighter than the sprite by day.',
     [('claude/final/five_views.png', 'Beside the sprite'), ('claude/stop_b/materials_one_metre.png', 'Materials at one metre (before the last round)'), ('claude/final/nine_looks.png', 'Nine looks'), ('claude/final/attack_frames.png', 'Attack'), ('claude/final/recovery_before_now.png', 'After the blow, before and now'), ('claude/final/game_day_dungeon.png', 'In the game'), ('claude/final/levels.png', 'The four levels')]),
    ('mm7_m302', 'Dwarf man', 'MM7', 'Not installed. Finished with its far levels. Nine looks: try them all. New club blow (the old model played Standing), new walk, run and death. Known: the last level is ragged when enlarged; the arms fly up very fast at the start of Death; little swing of the beard in Hit; stepped sideburn; small X in the grain of the club end.',
     [('claude/final/body_five.jpg', 'Beside the sprite'), ('claude/final/high_findings.jpg', 'The High findings of the review, before and after'), ('claude/final/head_eight.jpg', 'Head'), ('claude/final/attack_every_key.jpg', 'Attack, every key'), ('claude/final/game_day.jpg', 'In the game by day'), ('claude/final/game_dungeon.jpg', 'In a dungeon'), ('claude/final/levels.jpg', 'The four levels')]),
]


def patched(actors, patch):
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / 'actors.yml'
        part = Path(folder) / 'part.patch'  # a patch may cover more files, such as the Rise of Baa rows
        part.write_text(''.join('--- a/' + p for p in patch.read_text().split('--- a/')[1:] if p.startswith(actors)))
        subprocess.run(['patch', '-s', '-o', str(out), str(ROOT / actors), str(part)], check=True)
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
    (HERE / 'data_leade.js').write_text('// Written by build_leade.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                        + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], [t['skin'] for t in r['tiers']], r['old']['triangles'], r['new']['triangles'], r['new']['clips'], r['new']['extra'], r['new']['stride'], r['new']['impact'], [a['url'][-40:] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
