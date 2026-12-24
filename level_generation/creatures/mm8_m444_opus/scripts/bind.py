"""bind.py <actors.yml in> <out>: the three rows of the wererat in human form for the new model: size, clips, strides and one blow time (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Wererat Human Form Male [ABC]\n  model: worlds/mm8/models/mm8_m444\.glb\n', b): continue
    for a, c in ((r'(?m)^  scale: 102\.94420141670047$', '  scale: 112.04'), (r'(?m)^    run: Jog$', '    run: Running'), (r'(?m)^    stride_length: 1\.9284$', '    stride_length: 1.72'), (r'(?m)^    run_stride_length: 3\.4034$', '    run_stride_length: 3.1'), (r'(?m)^    sprint_stride_length: 4\.5328$', '    sprint_stride_length: 4.3'),
                 (r'(?m)^    walking: Walk2$', '    walking: Walking'), (r'(?m)^      attack_melee:\n        impact: 1\.389$', '      attack_melee:\n        impact: 0.467\n      attack_ranged:\n        impact: 0.467'), (r'cast: \{impact: 1\.389,', 'cast: {impact: 0.467,')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
