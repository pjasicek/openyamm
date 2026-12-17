"""Writes the scenario that saves the class info capture party (Standard, MM6 New Sorpigal): 0 Hakon, a Barbarian,
1 Sigrun, a Thane (the Jarl line's second step), 2 Ari, a Marksman, 3 Kate, a Knight (a base class), 4 Ilsa, an
Archsummoner (the Summoner line's last step).

python3 -I make_fixture.py; then bash captures.sh fixture
"""
from pathlib import Path

HERE = Path('/home/pjasicek/github/OpenYAMM/build/tmp_class_info')

MEMBERS = [
    ('Hakon', 'Barbarian', [('Fury', 4, 1), ('Axe', 4, 1)]),
    ('Sigrun', 'Thane', [('Runes', 7, 2), ('Mace', 7, 2)]),
    ('Ari', 'Marksman', [('Bow', 4, 1)]),
    ('Kate', 'Knight', [('Sword', 4, 1)]),
    ('Ilsa', 'Archsummoner', [('Summoning', 10, 4)]),
]

lines = [
    '# The class info capture party (level_generation/ui/class_info_20261211/scripts/make_fixture.py).',
    'id: class_info.fixture',
    'title: "Class info: capture party"',
    'world: mm6',
    'mode: faithful',
    'tags: [advanced_classes]',
    'steps:',
    '  - new_game_flow:',
    '      start_map: oute3.odm',
    '      ruleset: {id: standard}',
    '      party:',
    '        gold: 1000',
    '        food: 10',
    '        members:',
]
for name, class_name, skills in MEMBERS:
    lines += [
        f'          - name: {name}',
        f'            class: {class_name}',
        '            level: 20',
        '            skills:',
    ]
    lines += [f'              - {{name: {skill}, level: {level}, mastery: {mastery}}}' for skill, level, mastery in skills]
    lines.append('            equipment: {}')
lines += [
    '  - set_pose: {map: oute3.odm, x: -9728, y: -11319, z: 200, yaw_degrees: 0, pitch: 0}',
    '  - clear_hostiles: {radius: 8000}',
    '  - advance_runtime: {seconds: 0.2}',
    f'  - save_game: {{name: class_info, path: {HERE}/class_info.oysav}}',
]
HERE.mkdir(parents=True, exist_ok=True)
(HERE / 'fixture.yml').write_text('\n'.join(lines) + '\n')
print('wrote', HERE / 'fixture.yml')
