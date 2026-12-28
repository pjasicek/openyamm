"""bind.py <actors.yml in> <out>: the three skeleton rows for the new model (text edit of those rows only; the input is only read)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; assert sys.argv[1] != sys.argv[2] and 'assets_dev' not in sys.argv[2]
ROWS = ((r'(?m)^    run: Jog$', '    run: Running'), (r'(?m)^    stride_length: 1\.5398$', '    stride_length: 1.52'), (r'(?m)^    run_stride_length: 2\.5469$', '    run_stride_length: 2.75'), (r'(?m)^    sprint_stride_length: 3\.6026$', '    sprint_stride_length: 3.45'),
        (r'attack_melee: \{impact: 0\.912\}', 'attack_melee: {impact: 0.60}'), (r'(?m)^    walking: Walk2$', '    walking: Walking'), (r'mm6_ske_sword\.glb\n      node: Sword', 'mm6_ske_sword_opus.glb\n      node: Sword\n      skin: ske_%s'),
        (r'(?m)^    # A 0\.2 s ready pause, .*\n    # the 1\.5 s Attack .*$', '    # The cutlass is drawn behind the head and comes down once: the blow (edge leading, longest reach) lands 0.60 s into\n    # the 1.43 s Attack when the game strikes; the rest follows during the recovery.'))
for i, b in enumerate(parts):
    k = re.match(r'- descriptor: Skeleton ([ABC])\n  model: worlds/mm6/models/mm6_ske\.glb\n', b)
    if not k: continue
    for a, c in ROWS: b, m = re.subn(a, c.replace('%s', k[1].lower()), b); assert m == 1, (a, m)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
