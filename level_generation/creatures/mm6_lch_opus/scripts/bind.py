"""bind.py <actors.yml in> <out> [descriptor regex]: the lich rows (MM6 BLich A-C; Xeen rows with "Xeen Lich|Sandro") for the new clips, blow times, strides and scale. Text edit of those rows only."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.search(r'(?m)^  model: worlds/mm6/models/mm6_lch\.glb$', b): continue
    for a, c in ((r'(?m)^  scale: 111\.6$', '  scale: 105.42'), (r'run: Jog', 'run: Running'), (r'(?m)^    stride_length: 1\.588$', '    stride_length: 1.7039'), (r'run_stride_length: 2\.5016', 'run_stride_length: 2.6303'),
                 (r'(attack_melee:\s*\{?impact: )0\.765', r'\g<1>0.633'), (r'(attack_ranged:\s*\{?impact: )0\.765', r'\g<1>0.633'), (r'(cast:\s*\{?impact: )0\.723', r'\g<1>0.633'), (r'(?m)^    attack_ranged: Attack$', '    attack_ranged: Cast')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    if '{impact: 0.633, glow: [palm_right, palm_left]}' in b: b = b.replace('{impact: 0.633, glow: [palm_right, palm_left]}', '{impact: 0.633, glow: [palm_left, palm_right], release: palm_left}')
    else: b, k = re.subn(r'(attack_ranged:\n\s+impact: 0\.633\n\s+glow:\n)(\s+)- palm_right\n\s+- palm_left\n', lambda m: m[1] + m[2] + '- palm_left\n' + m[2] + '- palm_right\n' + m[2][:-0 or None] + 'release: palm_left\n', b); assert k == 1
    parts[i] = b; n += 1
open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
