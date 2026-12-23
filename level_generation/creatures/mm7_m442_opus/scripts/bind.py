"""bind.py <actors.yml in> <out>: the nine rows that use mm7_m442.glb (worlds/mm7 or the Rise of Baa layer) for the new clips, blow, strides and look. Edits only those rows; everything else is copied byte for byte."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; ev = '    events:\n      attack_melee:\n        impact: 0.900\n'
for i, b in enumerate(parts):
    if '\n  model: worlds/mm7/models/mm7_m442.glb\n' not in b: continue
    baa = '    events:\n      attack_melee:\n        impact: 0.29\n'
    for a, c in ((r'(?m)^    stride_length: 1\.571$', '    stride_length: 1.29'), (r'(?m)^    run_stride_length: 1\.5766$', '    run_stride_length: 1.47'), (r'(?m)^      max_pitch_degrees: 35$', '      max_pitch_degrees: 20'), (r'(?m)^    attack_melee: (Walking|Jog)$', '    attack_melee: Attack')): b, k = re.subn(a, c, b); assert k == 1, (a, k)
    if baa in b: b = b.replace(baa, ev)
    else: assert b.count('\n  clips:\n') == 1; b = b.replace('\n  clips:\n', '\n' + ev + '  clips:\n')
    parts[i] = b; n += 1
assert n == 9, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
