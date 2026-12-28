"""bind.py <actors.yml in> <out>: the three skeleton archer rows for the new model (text edit of those rows only; the input is only read)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; assert sys.argv[1] != sys.argv[2] and 'assets_dev' not in sys.argv[2]
ROWS = ((r'(?m)^    run: WalkFast$', '    run: Run'), (r'(?m)^    stride_length: 1\.2501$', '    stride_length: 1.36'), (r'(?m)^    run_stride_length: 1\.8966$', '    run_stride_length: 2.34'), (r'(?m)^    walking: Walk2$', '    walking: Walk'),
        (r'offset: \[-0\.0001, -0\.0154, 0\.005\]', 'offset: [-0.035, -0.030, 0.0835]'), (r'(?m)^        impact: 0\.903$', '        impact: 0.900'), (r'attack_ranged: \{impact: 0\.903, release: bow\}', 'attack_ranged: {impact: 0.900, release: bow}'))
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Skeletons Archer [ABC]\n  model: worlds/mm8/models/mm8_m628\.glb\n', b): continue
    for a, c in ROWS: b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
