"""bind.py <actors.yml in> <out>: the three rows of the dwarf for the new model, as a proposal (text edit of those rows only; the input is only read)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: BDwarf [ABC]\n  model: worlds/mm6/models/mm6_dwa1\.glb\n', b): continue
    for a, c, m in ((r'(?m)^  scale: \S+$', '  scale: 102.8', 1), (r'(?m)^    stride_length: \S+$', '    stride_length: 0.9592', 1), (r'(?m)^    run_stride_length: \S+$', '    run_stride_length: 1.522', 1), (r'(?m)^    sprint_stride_length: \S+$', '    sprint_stride_length: 2.0055', 1), (r'(?m)^      max_pitch_degrees: \S+$', '      max_pitch_degrees: 6\n      min_pitch_degrees: -2', 1), (r'(?m)^        impact: \S+$', '        impact: 0.633', 2), (r'mm6_dwa1_axe\.glb', 'mm6_dwa1_axe_opus.glb', 1)):
        b, k = re.subn(a, c, b); assert k == m, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
