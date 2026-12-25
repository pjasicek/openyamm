"""bind.py <actors.yml in> <out>: the three rows of the dragon hunter for the new model: scale (he stands as tall as the native sprite, 196.9), strides, look limits, blow time (text edit of those rows only). The input is only read."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; assert sys.argv[1] != sys.argv[2] and 'assets_dev' not in sys.argv[2]
ROWS = ((r'(?m)^  scale: 116\.6104\d*$', '  scale: 111.76', 1), (r'\bJog\b', 'Running', 1), (r'(?m)^    stride_length: 1\.7252\d*$', '    stride_length: 1.60', 1), (r'(?m)^    run_stride_length: 3\.2029$', '    run_stride_length: 3.205', 1), (r'(?m)^    sprint_stride_length: 4\.2567$', '    sprint_stride_length: 4.03', 1), (r'max_yaw_degrees: 45', 'max_yaw_degrees: 25', 1), (r'max_pitch_degrees: 25', 'max_pitch_degrees: 12', 1), (r'impact: 0\.436', 'impact: 0.60', 2))
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Dragon Hunter [ABC]\n  model: worlds/mm8/models/mm8_m456\.glb\n', b): continue
    if '  scale: 111.76\n' in b: n += 1; continue      # already installed (25 Dec 2026)
    for a, c, want in ROWS: b, k = re.subn(a, c, b); assert k == want, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
