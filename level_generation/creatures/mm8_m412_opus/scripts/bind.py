"""bind.py <actors.yml in> <out>: the pirate's six bindings for the new clips, strides, blow time and size (text edit, everything else untouched)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if 'model: worlds/mm8/models/mm8_m412.glb' not in b: continue
    for a, c in ((r'(?m)^  scale: 139\.88269812886614$', '  scale: 133.6'), (r'(?m)^    run: (Jog|Walking)$', '    run: Running'), (r'(?m)^    stride_length: 1\.4998$', '    stride_length: 1.66'), (r'(?m)^    run_stride_length: .*$', '    run_stride_length: 3.2'), (r'(?m)^    walking: Walk2$', '    walking: Walking')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k, b[:300])
    if '    sprint: Sprint' in b: b, k = re.subn(r'(?m)^    sprint_stride_length: .*$', '    sprint_stride_length: 3.2', b); assert k == 1
    else: b, k = re.subn(r'(?m)^(    run_stride_length: .*)$', r'\1\n    sprint: Sprint\n    sprint_stride_length: 3.2', b); assert k == 1
    b, k = re.subn(r'max_yaw_degrees: 45', 'max_yaw_degrees: 38', b); assert k == 1
    b, k = re.subn(r'impact: 1\.105', 'impact: 0.76', b); assert k == 2, k; parts[i] = b; n += 1
assert n == 6, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
