"""bind.py <actors.yml in> <out>: the nine rows that use mm7_m312.glb (worlds/mm7 or the Rise of Baa layer) for the new clips, blow, strides and look. Edits only those rows; everything else is copied byte for byte."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if '\n  model: worlds/mm7/models/mm7_m312.glb\n' not in b: continue
    baa = '    events:\n      attack_melee:\n        impact: 0.29\n' in b; assert baa == ('infected: true' in b)
    for a, c in ((r'(?m)^    stride_length: 1\.6$', '    stride_length: 1.0'), (r'(?m)^    run_stride_length: 2\.395$', '    run_stride_length: 1.40'), (r'(?m)^      max_pitch_degrees: 25$', '      max_pitch_degrees: 25\n      min_pitch_degrees: -20'),
                 (r'(?m)^    attack_melee: (Standing|Jog)$', '    attack_melee: Attack'), (r'(?m)^    attack_ranged: Standing$', '    attack_ranged: Attack')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    ev = '    events:\n      attack_melee:\n        impact: 0.80\n      attack_ranged:\n        impact: 0.80\n'
    if baa: b = b.replace('    events:\n      attack_melee:\n        impact: 0.29\n', ev)
    else: assert b.count('\n  clips:\n') == 1; b = b.replace('\n  clips:\n', '\n' + ev + '  clips:\n')
    parts[i] = b; n += 1
s = ''.join(parts); o, w = 'simulated dress; no weapon, no attack.', 'takes the scissors from the apron pocket to attack.'; assert s.count(o) + s.count(w) == (0 if 'BaaInfected' in s else 1); s = s.replace(o, w); assert n == 9, n; open(sys.argv[2], 'w').write(s); print('bound', n)
