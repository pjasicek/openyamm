"""Install bookkeeping for the plate woman (lane L10, 2026-12-11): in rise_of_baa/bindings_draft.yml the block
'# >>> L7 plate_woman' .. '# <<< L7 plate_woman' is replaced by scripts/bindings_pw.yml (the L10 block); in
rise_of_baa/viewer/families.json L7's row plate_woman becomes superseded and the row plate_woman_n (this project,
installed) is added after it. Each file is rewritten through a temp file beside it. Idempotent.
Args: <numbers text> <summary text>"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROB = HERE.parent / 'rise_of_baa'


def replace_file(path, text):
    tmp = path.with_name(f'.{path.name}.tmp{os.getpid()}')
    tmp.write_text(text)
    os.replace(tmp, path)


# bindings
b = ROB / 'bindings_draft.yml'
s = b.read_text()
new = (HERE / 'scripts' / 'bindings_pw.yml').read_text().rstrip('\n') + '\n'
if '# >>> L10 plate_woman' in s:
    i, j = s.index('# >>> L10 plate_woman'), s.index('# <<< L10 plate_woman')
else:
    i, j = s.index('# >>> L7 plate_woman'), s.index('# <<< L7 plate_woman')
j = s.index('\n', j) + 1
s = s[:i] + new + s[j:]
replace_file(b, s)
print('BINDINGS block replaced', s.count('rob_plate_woman'), 'mentions')

# composite rows
f = ROB / 'viewer' / 'families.json'
d = json.loads(f.read_text())
fams = d['families']
old = next(x for x in fams if x['id'] == 'plate_woman')
old['status'] = 'superseded'
old['installed'] = False
if not old['summary'].startswith('Superseded'):
    old['summary'] = ('Superseded 2026-12-11 by the N model plate_woman_n (lane L10, rob_plate_woman_n_claude), installed '
                      'under the same name. ' + old['summary'].replace('Installed 2026-12-11 as', 'Was installed 2026-12-11 as'))
P = 'level_generation/creatures/rob_plate_woman_n_claude'
row = {
    'id': 'plate_woman_n',
    'name': 'Veteran, Zealot and Executioner of Baa',
    'group': 'Wave 2 · N (new models)',
    'kind': 'N',
    'lane': 'L10',
    'dir': 'rob_plate_woman_n_claude',
    'stem': 'rob_plate_woman',
    'base': 'new model on the MM9 EBORA skeleton and clips (donor rig, as the witch), the humanoid set\'s one-handed '
            'sword swing; three GLBs (rob_plate_woman, _b, _c) with a held sword each (rob_plate_woman_sword, _b_sword, '
            '_c_sword)',
    'installed': True,
    'status': 'installed',
    'default_clip': 'Standing',
    'numbers': sys.argv[1],
    'summary': sys.argv[2],
    'look': [
        'A\'s skirt: in Walking the thigh shows 2.9 cm through the slit between the front flap and the side tasset '
        '(accepted).',
        'A and B: a small notch under the nose and the jaw edge in close light (accepted).',
    ],
    'tiers': [
        {'skin': 'pw_a', 'label': 'Veteran of Baa (718)', 'maestro': 'xm1055', 'stem': 'rob_plate_woman',
         'export': f'{P}/export/rob_plate_woman.glb',
         'prop': ['assets_source/engine/models/rob_plate_woman_sword.glb', 'Sword'],
         'colours': 'silver scale and plate, kettle helm with a gold rim, blond hair, curved sabre'},
        {'skin': 'pw_b', 'label': 'Zealot of Baa (719)', 'maestro': 'xm1056', 'stem': 'rob_plate_woman_b',
         'export': f'{P}/export/rob_plate_woman_b.glb',
         'prop': ['assets_source/engine/models/rob_plate_woman_b_sword.glb', 'Sword'],
         'colours': 'blue scale armour, bareheaded, grey hair, wavy sword'},
        {'skin': 'pw_c', 'label': 'Executioner of Baa (723)', 'maestro': 'xm1057', 'stem': 'rob_plate_woman_c',
         'export': f'{P}/export/rob_plate_woman_c.glb',
         'prop': ['assets_source/engine/models/rob_plate_woman_c_sword.glb', 'Sword'],
         'colours': 'silver plate with gold trim, closed helm with a visor, spiked pauldrons, straight sword'},
    ],
    'pics': [
        ['review/sheet_v8_a.png', 'Veteran: standing and clips'],
        ['review/sheet_v8_b.png', 'Zealot: standing and clips'],
        ['review/sheet_v8_c.png', 'Executioner: standing and clips'],
        ['review/sheet_v8_a_close.png', 'Veteran: head, arms, skirt, feet'],
        ['review/sheet_v8_b_close.png', 'Zealot: head, arms, skirt, feet'],
        ['review/sheet_v8_c_close.png', 'Executioner: head, arms, skirt, feet'],
        ['review/sheet_v8_death.png', 'Death and Dead, every tier'],
        ['review/sheet_v8_c_neck.png', 'Executioner: back of the neck in the clips'],
    ],
}
fams[:] = [x for x in fams if x['id'] != 'plate_woman_n']
fams.insert(fams.index(old) + 1, row)
replace_file(f, json.dumps(d, indent=1, ensure_ascii=False) + '\n')
print('FAMILIES plate_woman superseded, plate_woman_n added')
