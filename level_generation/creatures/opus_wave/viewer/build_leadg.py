#!/usr/bin/env python3
"""Writes data_leadg.js: lead G's characters (26 and 27 December 2026), installed models against the new ones.

Page: opus_wave/viewer/index.html?set=leadg. The new side reads ready/ of each project, or export/ as long as there is no ready/ (GLBs, and the row patch applied to
a temporary copy of actors.yml), so nothing has to be installed. The old side reads work/before_install once it exists,
else assets_source. A character without GLB and rows (actors_rows.patch, actors.diff or actors_rows.yml beside the GLB) is left out.
"""
import json
import subprocess
import tempfile
from pathlib import Path

from build_data import CREATURES, HERE, ROLES, ROOT, UP, rows, side

BEFORE = '3c04ca9afb'       # HEAD on 27 December; none of the five is installed
BATCH = [  # model, name, world, what to look at, pictures (paths in review/; missing ones are named and left out)
    ('mm7_m398', 'Skeleton warrior', 'MM7', 'Not installed. Look at the high draw and the cut across in Attack, the heap in Death. Still seen: the jaw brushes the inside of the collar in the attack; at a distance the ribs are painted, not modelled.',
     [('dark/viewer.png', 'Sockets, mouth and boots: installed, before, and two lighter paints (b was taken)'), ('dark/levels.png', 'The distance levels with the new paint'), ('dark/final_tiers_3_18m.png', 'All three colours in the game, by day and in a dark tomb'), ('claude/lods_attack.png', 'Attack at every level (before the new paint)'), ('claude/hip_fixed.png', 'Last repair: thigh bone inside the cloth')]),
    ('mm6_ske', 'Skeleton', 'MM6', 'Not installed. Look at the new skull, the cutlass stroke from over the head and the fall. Still seen: four left fingertips turn fast when he is hit; the thin outer shin bone breaks into dots at a distance.',
     [('dark/before_after.png', 'The new skull: installed, before and after the lighter dark places'), ('head/1_one_metre.png', 'The skull in the game at 1 m: installed, our first one, the new one (before the lighter paint)'), ('dark/game_heads.png', 'Heads in the game'), ('reduce/levels_real_size.png', 'All distance levels at real size')]),
    ('mm8_m628', 'Skeleton archer', 'MM8', 'Not installed. Look at the draw and the shot in Attack and at the rolling fall. Still seen: a pixel or two of sky or red in the armhole at the farthest level; inside of coat and chest change brightness a little at the far switches.',
     [('dark/before_after.png', 'Installed, before and after the lighter dark places'), ('dark/game.png', 'In the game'), ('far/6_teeth_lod0_lod1.png', 'Teeth at the first distance switch (old dark paint)'), ('far/7_all_levels_real_size.png', 'All distance levels at real size')]),
    ('mm7_m270', 'Lich', 'MM7', 'Not installed. Look at the spell from the staff in Attack, the skirt in the walk and the fall. Still seen: the inside of the golden skirt gets lighter at the first distance switch, also under the raised skirt in the fall; two fingers turn fast in the attack.',
     [('dark/before_after.png', 'Hood, mouth and nose: installed, before, now'), ('dark/before_after_game.png', 'The same in the game by day'), ('mail_colour/viewer.png', 'Mail colour: with the patches, and without (the king became more golden afterwards)'), ('dark/attack_all_levels.png', 'Attack at every distance level'), ('dark/fall_all_levels.png', 'The fall at every distance level')]),
    ('mm8_m468', 'Vampire', 'MM8', 'Not installed. Look at the face up close, the claw stroke in Attack and the spell. Still seen: a few pixels of skin through the cloth in some frames; the far mouth is only a dark spot; the web spines get thinner at a distance.',
     [('reduce/face_old_before_new.png', 'The face: installed, our earlier one, now'), ('dark/tiers.png', 'All colours: installed, before and after the lighter dark places'), ('dark/day.png', 'In the game by day, 1 to 10 m'), ('reduce/fangs_lod0_lod1.png', 'Fangs at the distance switches, enlarged'), ('dark/all_levels_real_size.png', 'All distance levels at real size')]),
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
        ROWS = ('actors_rows.patch', 'actors.diff', 'actors_rows.yml')
        ready = next((d for d in (project / 'ready', project / 'export') if (d / f'{model}.glb').exists() and any((d / n).exists() for n in ROWS)), None)
        if ready is None:
            print(model, 'left out: no GLB with rows in ready/ or export/ yet')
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
        if missing:
            print(model, 'pictures missing:', missing)
        pictures = [p for p in pictures if p[0] not in missing]
        result.append({'id': model, 'name': name, 'world': world, 'look': look.replace('Not installed.', 'Installed; left is the model before.') if installed else look, 'tiers': [{'skin': r['skin'], 'label': r['descriptor']} for r in new_rows],
                       'old': side(model, old(f'{model}.glb'), old_rows, old), 'new': side(model, new(f'{model}.glb'), new_rows, new),
                       'pictures': [[UP + str((review / file).relative_to(ROOT)), text] for file, text in pictures]})
    (HERE / 'data_leadg.js').write_text('// Written by build_leadg.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES)
                                        + ';\nexport const DATA = ' + json.dumps(result, indent=1) + ';\n')
    for r in result:
        print(r['id'], [t['skin'] for t in r['tiers']], r['old']['triangles'], r['new']['triangles'], r['new']['clips'], r['new']['extra'], r['new']['stride'], r['new']['impact'], [a['url'][-40:] for a in r['new']['attachments']])


if __name__ == '__main__':
    main()
