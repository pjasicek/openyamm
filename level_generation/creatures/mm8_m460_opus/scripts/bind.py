"""bind.py <actors.yml in> <out>: the three rows of the cleric with staff for the new model: size, strides, look limits, blow times, Strike as the melee blow, the new staff file (text edit of those rows only).
Never writes into assets_dev: the lead installs (INSTALL.md)."""
import re, sys
assert 'assets_dev' not in sys.argv[2], 'write beside it, look at the difference, then rename (INSTALL.md)'
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Cleric \(human male\) [ABC]\n  model: worlds/mm8/models/mm8_m460\.glb\n', b): continue
    for a, c in ((r'(?m)^  scale: 110\.6059210330404$', '  scale: 104.9'), (r'(?m)^    stride_length: 1\.523$', '    stride_length: 1.247'), (r'(?m)^    run_stride_length: 1\.805$', '    run_stride_length: 1.80'), (r'(?m)^      max_yaw_degrees: 15$', '      max_yaw_degrees: 15'), (r'(?m)^      max_pitch_degrees: 8$', '      max_pitch_degrees: 8'),
                 (r'(?m)^        impact: 1\.278$', '        impact: 0.57'), (r'attack_ranged: \{impact: 1\.278,', 'attack_ranged: {impact: 0.58,'), (r'cast: \{impact: 1\.35,', 'cast: {impact: 1.43,'), (r'mm8_m460_staff\.glb', 'mm8_m460_staff_opus.glb')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    assert 'attack_melee: ' in b.split('\n  clips:\n')[1], 'no melee clip row'; b, k = re.subn(r'(?m)^    attack_melee: \w+$', '    attack_melee: Strike', b); assert k == 1, k
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
