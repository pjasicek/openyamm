"""bind.py <actors.yml in> <out>: the three golem rows for the new model: gaits, strides, blow time (text edit of those rows only). The input is only read."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; assert sys.argv[1] != sys.argv[2] and 'assets_dev' not in sys.argv[2]
ROWS = ((r'(?m)^    run: Walking$', '    run: Running', 1), (r'(?m)^    stride_length: 1\.1923$', '    stride_length: 1.38', 1), (r'(?m)^    run_stride_length: 1\.678$', '    run_stride_length: 2.0', 1), (r'(?m)^    sprint_stride_length: 3\.1567$', '    sprint_stride_length: 2.45', 1), (r'impact: 0\.968', 'impact: 0.80', 2))
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Golem [ABC]\n  model: worlds/mm7/models/mm7_m254\.glb\n', b): continue
    for a, c, want in ROWS: b, k = re.subn(a, c, b); assert k == want, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
