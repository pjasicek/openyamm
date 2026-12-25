"""bind.py <actors.yml in> <out>: the three rows Fighter Chain A, B, C for the new model: clip names, strides, blow time, look limits, scimitar. A text edit of those rows only."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
E = [(r'(?m)^    run: Jog$', '    run: Running', 1), (r'(?m)^    stride_length: 1\.8373$', '    stride_length: 1.619', 1), (r'(?m)^    run_stride_length: 3\.3105$', '    run_stride_length: 2.999', 1), (r'(?m)^    sprint_stride_length: 4\.3626$', '    sprint_stride_length: 3.700', 1),
     (r'(?m)^        impact: 1\.063$', '        impact: 0.77', 2), (r'(?m)^    walking: Walk2$', '    walking: Walking', 1), (r'(?m)^      max_yaw_degrees: 60\n      max_pitch_degrees: 35$', '      max_yaw_degrees: 45\n      max_pitch_degrees: 25\n      min_pitch_degrees: -10', 1), (r'mm7_m222_sword\.glb', 'mm7_m222_sword_opus.glb', 1)]
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Fighter Chain [ABC]\n  model: worlds/mm7/models/mm7_m222\.glb\n', b): continue
    for a, c, want in E: b, k = re.subn(a, c, b); assert k == want, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
