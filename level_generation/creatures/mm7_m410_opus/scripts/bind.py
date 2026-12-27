"""bind.py <actors.yml in> <out>: the three rows of the thief for the new model: strides, blow time, the new dagger on two nodes, hand and sheath (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Thief [ABC]\n  model: worlds/mm7/models/mm7_m410\.glb\n', b): continue
    for a, c, want in ((r'(?m)^    stride_length: 1\.863$', '    stride_length: 1.66', 1), (r'(?m)^    run_stride_length: 3\.2109$', '    run_stride_length: 3.10', 1), (r'(?m)^    sprint_stride_length: 4\.3333$', '    sprint_stride_length: 3.35', 1), (r'(?m)^        impact: 0\.92$', '        impact: 0.767', 2),
                       (r'(?m)^  - model: worlds/mm7/models/mm7_m410_dagger\.glb\n    node: Dagger$', '  - model: worlds/mm7/models/mm7_m410_dagger_opus.glb\n    node: Dagger\n  - model: worlds/mm7/models/mm7_m410_dagger_opus.glb\n    node: Dagger_Sheathed', 1)):
        b, k = re.subn(a, c, b); assert k == want, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
