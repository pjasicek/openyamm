#!/usr/bin/env python3
"""Writes data.js for the old/new viewer of the wave: models, bindings (old ones from git HEAD), colour tiers and pictures.

Run from anywhere after an install: python3 level_generation/creatures/opus_wave/viewer/build_data.py
"""
import json
import subprocess
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CREATURES = ROOT / 'level_generation/creatures'
UP = '../../../../'
WAVE = [  # model, name, what to look at
    ('mm7_m246', 'Goblin soldier', 'MM7', 'All new. Broader and heavier than the old one. You kept the original goblin once before (3 December), so compare the two. Repaired today after your notes: narrower stance, less sway, thigh out of the belly.'),
    ('mm7_m442', 'Goblin woman', 'MM7', 'Broader and sturdier than the old one. New sickle attack; the old one only walked.'),
    ('mm7_m190', 'Dwarven soldier', 'MM7', 'Beard, mail and hands are new; the axe is the old one. Calmer walk and run today.'),
    ('mm7_m312', 'Dwarf woman', 'MM7', 'New scissors attack. Nine looks: try them all. Eyes at a distance and the walk repaired today.'),
    ('mm7_m274', 'Sorcerer', 'MM7', 'New staff, two attacks and a cast.'),
    ('mm7_m170', 'Cleric of the Moon', 'MM7', 'Also the body of clerics in co-op.'),
    ('mm6_lch', 'Lich', 'MM6', 'In the game he nearly always casts, so you may never see the melee attack there.'),
    ('mm6_arc1', 'Archer woman', 'MM6', 'New head after your feedback: a younger, softer face and the old deep red bob. She tilts her head much less when running. Close up, there are tiny dark spots at the corners of the mouth.'),
    ('mm8_lizardman_peasant', 'Lizardman villager', 'MM8', 'New claw attack; the old one had none. Steadier head today.'),
    ('mm8_m424', 'Dark elf man', 'MM8', 'Older, sterner face. New dagger attack; the old one only walked. Stands with both arms down since today.'),
    ('mm8_m428', 'Dark elf woman', 'MM8', 'New dagger attack; the old one only walked.'),
    ('mm8_m620', 'Ragged human', 'MM8', 'New attack with bare fists; the old one had none.'),
    ('mm8_m464', 'Vampire townswoman', 'MM8', 'New claw attack; the old one only walked.'),
    ('mm8_m412', 'Pirate', 'MM8', 'Feet and cutlass repaired this morning, steadier head today. When he lies dead on a slope, the hook sinks into the ground.'),
]
ROLES = [('standing', 'Standing'), ('walking', 'Walk'), ('run', 'Run'), ('sprint', 'Sprint'), ('attack_melee', 'Attack, close'),
         ('attack_ranged', 'Attack, ranged'), ('cast', 'Cast'), ('hit', 'Hit'), ('fidget', 'Fidget'), ('dying', 'Death'), ('dead', 'Dead')]
STRIDE = {'walking': 'stride_length', 'run': 'run_stride_length', 'sprint': 'sprint_stride_length'}
PICTURES = [('installed_old_new.png', 'In the game: old left, new right'), ('fix2/installed.png', 'In the game: before the repair left, now right'),
            ('B_ingame_faces.png', 'Faces in the game'), ('installed_nine_faces.png', 'All nine faces in the game'),
            ('face_before_after.png', 'Face before and after the last paint'), ('lod_ears_before_after.png', 'Distance versions: ears before and after'),
            ('installed_side_lods.png', 'Distance versions from the side')]


def rows(text, model):
    data = yaml.load(text, yaml.CSafeLoader)
    data = data.get('actors') if isinstance(data, dict) and 'actors' in data else data
    if isinstance(data, dict):
        data = next(value for value in data.values() if isinstance(value, list))
    return [row for row in data if str(row.get('model', '')).endswith(f'/{model}.glb')]


def glb(path):
    raw = path.read_bytes()
    return json.loads(raw[20:20 + int.from_bytes(raw[12:16], 'little')])


def seconds(document):
    accessors = document['accessors']
    return {a['name']: round(max(accessors[s['input']]['max'][0] for s in a['samplers']), 4) for a in document['animations']}


def triangles(document):
    count = lambda i: sum(document['accessors'][p['indices']]['count'] // 3 for p in document['meshes'][i]['primitives'])
    main = next((i for i, m in enumerate(document['meshes']) if (m.get('extras') or {}).get('openyamm_lods')), None)
    if main is None:  # a candidate before its far levels are built: near level only
        return [max(map(count, range(len(document['meshes']))))]
    return [count(i) for i in [main] + document['meshes'][main]['extras']['openyamm_lods']]


def side(model, path, bindings, find):
    first = bindings[0]
    animation = first.get('animation') or {}
    document = glb(path)
    clips = {**first['clips'], **{key: animation[key] for key in ('run', 'sprint', 'cast') if animation.get(key)}}
    lengths = seconds(document)
    return {
        'url': UP + str(path.relative_to(ROOT)),
        'scale': first['scale'],
        'clips': {role: clips[role] for role, _ in ROLES if clips.get(role) in lengths},
        'extra': sorted(name for name in lengths if name not in clips.values()),
        'seconds': lengths,
        'stride': {role: animation[key] for role, key in STRIDE.items() if animation.get(key)},
        'impact': {role: event['impact'] for role, event in (animation.get('events') or {}).items() if 'impact' in event},
        'attachments': [{'url': UP + str(find(Path(a['model']).name).relative_to(ROOT)), 'node': a['node']}
                        for a in first.get('attachments') or []],
        'triangles': triangles(document),
    }


def main():
    result = []
    for model, name, world, look in WAVE:
        actors = f'assets_dev/worlds/{world.lower()}/models/actors.yml'
        head = subprocess.run(['git', '-C', str(ROOT), 'show', f'HEAD:{actors}'], capture_output=True, text=True, check=True).stdout
        new_rows, old_rows = rows((ROOT / actors).read_text(), model), rows(head, model)
        source = ROOT / f'assets_source/worlds/{world.lower()}/models'
        backup = CREATURES / f'{model}_opus/work/before_install'
        # The backups hold the cooked copies too; only the sources carry readable textures.
        saved = {p.name: p for p in backup.rglob('*.glb') if not {'assets_dev', 'cooked'} & set(p.relative_to(backup).parts)}
        tiers = []
        for row in new_rows:
            if row['skin'] not in [t['skin'] for t in tiers]:
                tiers.append({'skin': row['skin'], 'label': row['descriptor']})
        review = CREATURES / f'{model}_opus/review'
        result.append({
            'id': model, 'name': name, 'world': world, 'look': look, 'tiers': tiers,
            'old': side(model, saved[f'{model}.glb'], old_rows, lambda f: saved.get(f, source / f)),
            'new': side(model, source / f'{model}.glb', new_rows, lambda f: source / f),
            'pictures': [[UP + str((review / file).relative_to(ROOT)), text] for file, text in PICTURES if (review / file).exists()],
        })
    (HERE / 'data.js').write_text('// Written by build_data.py; do not edit.\nexport const ROLES = ' + json.dumps(ROLES) + ';\nexport const DATA = '
                                  + json.dumps(result, indent=1) + ';\n')
    print(len(result), 'characters')


if __name__ == '__main__':
    main()
