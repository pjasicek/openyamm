"""bind.py <actors.yml in> <out>: the three rows of the MM6 thief for the new model: strides, look limits (text edit of those rows only; clips and hit times stay)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: BThief [ABC]\n  model: worlds/mm6/models/mm6_thf\.glb\n', b): continue
    for a, c in ((r'(?m)^    stride_length: 1\.9178$', '    stride_length: 1.54'), (r'(?m)^    run_stride_length: 2\.666$', '    run_stride_length: 2.45'), (r'(?m)^    sprint_stride_length: 3\.21$', '    sprint_stride_length: 3.05'), (r'(?m)^      max_yaw_degrees: 60\n      max_pitch_degrees: 35$', '      max_yaw_degrees: 40\n      max_pitch_degrees: 20\n      min_pitch_degrees: -8')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
