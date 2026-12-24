"""bind.py <actors.yml in> <out>: the three rows of the necromancer (monster) for the new model: clips, strides and blow times (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Necromancer \(monster\) [ABC]\n  model: worlds/mm8/models/mm8_m472\.glb\n', b): continue
    for a, c in ((r'(?m)^    run: Run2$', '    run: Running'), (r'(?m)^    walking: Walk2$', '    walking: Walking'), (r'(?m)^    stride_length: 1\.239$', '    stride_length: 1.24'), (r'(?m)^    run_stride_length: 1\.571$', '    run_stride_length: 1.6'),
                 (r'attack_melee: \{impact: 1\.0\}', 'attack_melee: {impact: 0.67}'), (r'attack_ranged: \{impact: 1\.0,', 'attack_ranged: {impact: 0.67,'), (r'cast: \{impact: 1\.0,', 'cast: {impact: 0.73,')):
        b, k = re.subn(a, c, b); assert k == 1 or k == 0 and b.count(c) == 1, (a, k)      # 0: the row is already bound to this model
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
