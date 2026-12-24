"""bind.py <actors.yml in> <out>: the three rows of the mercenary for the new model: strides and blow time (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Human Mercenary [ABC]\n  model: worlds/mm8/models/mm8_m656\.glb\n', b): continue
    for a, c, want in ((r'(?m)^    stride_length: 1\.783$', '    stride_length: 1.75', 1), (r'(?m)^    run_stride_length: 3\.864$', '    run_stride_length: 3.16', 1), (r'(?m)^    sprint_stride_length: 4\.3848$', '    sprint_stride_length: 3.95', 1), (r'(?m)^        impact: 1\.126$', '        impact: 0.63', 2)):
        b, k = re.subn(a, c, b); assert k == want, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
