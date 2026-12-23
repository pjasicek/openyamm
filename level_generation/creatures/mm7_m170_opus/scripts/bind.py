"""bind.py <actors.yml in> <out>: the three Cleric Moon rows for the new clips, blow times, strides and look (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Cleric Moon [ABC]\n  model: worlds/mm7/models/mm7_m170\.glb\n', b): continue
    for a, c in ((r'\n  scale: 125\.8\n', '\n  scale: 97.0\n'), (r'\brun: Jog\b', 'run: Run'), (r'\n    stride_length: 1\.343', '\n    stride_length: 1.43'), (r'run_stride_length: 1\.8\b', 'run_stride_length: 1.87'), (r'(attack_melee:\n        impact: )0\.538', r'\g<1>0.6'), (r'(attack_ranged:\n        impact: )0\.538', r'\g<1>0.633'), (r'(cast:\n        impact: )0\.801', r'\g<1>0.833'), (r'(?m)^    walking: Walk2$', '    walking: Walk'), (r'(?m)^    attack_ranged: Attack$', '    attack_ranged: Shoot')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
