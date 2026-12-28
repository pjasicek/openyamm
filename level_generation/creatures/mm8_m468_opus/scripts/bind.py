"""bind.py <actors.yml in> <out>: the three rows of the vampire for the new model, as a proposal (text edit of those rows only; the input is only read): strides, times of the blow and the cast; also writes export/actors_rows.yml, those rows alone."""
import re, sys
from pathlib import Path
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; rows = []; assert 'assets_dev' not in sys.argv[2]
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Vampire \(monster\) [ABC]\n  model: worlds/mm8/models/mm8_m468\.glb\n', b): continue
    for a, c in ((r'(?m)^    stride_length: \S+$', '    stride_length: 1.738'), (r'(?m)^    run_stride_length: \S+$', '    run_stride_length: 3.228'), (r'(?m)^    sprint_stride_length: \S+$', '    sprint_stride_length: 3.064'), (r'attack_melee: \{impact: \S+\}', 'attack_melee: {impact: 0.5}'), (r'attack_ranged: \{impact: \S+\}', 'attack_ranged: {impact: 0.5}'), (r'cast: \{impact: [0-9.]+', 'cast: {impact: 0.6')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; rows.append(re.split(r'(?m)^(?=#)', b)[0].rstrip() + '\n'); n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); (Path(__file__).resolve().parents[1] / 'export/actors_rows.yml').write_text('\n'.join(rows)); print('bound', n)
