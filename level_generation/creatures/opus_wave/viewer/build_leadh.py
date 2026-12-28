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
    ('mm8_ratman', 'Ratman', 'MM8', 'Not installed. New attack of 28 December: faster (1.23 s), with a lunge. The slash from the wind-up behind the head, the long low walk, the tail, the fall onto the back. Known: the whiskers are gone from the second far level on; at the far levels a few pixels show through between the fingers.',
     [('attack/moments_side.jpg', 'Attack from the side: installed, former, new'), ('attack/victim_eyes.jpg', 'Attack from the eyes of the victim: installed, former, new'), ('lods/final_in_game.jpg', 'In the game: all three ranks at 2, 5, 10 and 20 m'), ('lods/LOD1.jpg', 'First far level beside the full model'), ('lods/LOD2.jpg', 'Second far level beside the full model'), ('lods/LOD3.jpg', 'Third far level beside the full model'), ('lods/level_switches.png', 'The moments of the switch')]),
    ('mm8_m604', 'Ether Knight', 'MM8', 'Not installed. New head of 28 December: narrow eyes with lids, cheekbones, set mouth, warmer skin. New attack: faster (1.33 s), with a step and the whole body in the cut. The mantle and the cloth strips in motion, the dropped sword beside the body. Known: the edge of the front strip dips a little into the thigh in the walk; the chin goes up to 5 mm into the collar in the fall; the ranks are hard to tell apart in a dark tomb at 20 m.',
     [('gold_four.png', 'The gold: sprite, first, second and present version'), ('lods/LOD1.jpg', 'First far level beside the full model'), ('lods/LOD2.jpg', 'Second far level beside the full model'), ('lods/LOD3.jpg', 'Third far level beside the full model'), ('lods/level_switches.png', 'The moments of the switch')]),
    ('mm7_m254', 'Golem', 'MM7', 'Not installed. Calmer gold of 28 December. Attack from the front, the headcloth on the collar when the head turns, the fall onto the back. Known: a faint patch edge on the right shoulder close up; a few skin-coloured pixels at the right hip far away.',
     [('lods/final_in_game.jpg', 'In the game: day and dungeon at 2, 5, 10 and 20 m, corpses, attack'), ('lods/LOD1.jpg', 'First far level beside the full model'), ('lods/LOD2.jpg', 'Second far level beside the full model'), ('lods/LOD3.jpg', 'Third far level beside the full model')]),
    ('mm8_m612', 'Gog', 'MM8', 'Not installed. New face and calm scaled skin without dark patches (28 December). Also the gog of MM7 (same model, own rows). Claw blow, fire from both palms, the tail in the walk and in the fall. Known: with the head turned to its limit the right tusk goes 1.7 cm into the shoulder in the blow; far away the thin tail breaks into single pixels, as before.',
     [('claude/installed_and_new_2m.jpg', 'In the game at 2 m: installed and new, all three ranks'), ('lods/LOD1.jpg', 'First far level beside the full model'), ('lods/LOD2.jpg', 'Second far level beside the full model'), ('lods/LOD3.jpg', 'Third far level beside the full model'), ('lods/level_switches.png', 'The moments of the switch')]),
    ('mm8_m520', 'Cyclops', 'MM8', 'Not installed. Also the first cyclops of Xeen (same model, own rows). The rock is pushed out of the ground, lifted over the head and thrown; the fall onto the back. Skin lighter and sand-coloured since 28 December. Known: the upper arms turn fast in the lift; the knee has a tight crease in the deep bend; far away the coloured wrist cords fade.',
     [('lods/Z1_rock_rises.png', 'The rock comes out of the ground'), ('lods/lod1.jpg', 'First far level beside the full model'), ('lods/lod2.jpg', 'Second far level beside the full model'), ('lods/lod3.jpg', 'Third far level beside the full model'), ('lods/switches.png', 'The moments of the switch')]),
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
        # a model used by two worlds has one patch per world
        patch = next((ready / n for n in ('actors_rows.patch', f'actors_rows_{world.lower()}.patch') if (ready / n).exists()), None)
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
