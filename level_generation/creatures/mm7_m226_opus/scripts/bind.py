"""bind.py <actors.yml in> <out> [rows.yml]: the three rows of the bandit (256 Robber, 257 Raider, 258 Bandit) for the new model: clips, strides, blow time, look limits and his own falchion (text edit of those rows
only; the rise_of_baa rows with the old falchion stay). rows.yml = only the changed rows, for the lead."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; rows = []
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Fighter Leather [ABC]\n  model: worlds/mm7/models/mm7_m226\.glb\n', b): continue
    for a, c in ((r'(?m)^    run: Jog$', '    run: Running'), (r'(?m)^    stride_length: 1\.639$', '    stride_length: 1.66'), (r'(?m)^    run_stride_length: 3\.129$', '    run_stride_length: 3.1'), (r'(?m)^    sprint_stride_length: 4\.1051$', '    sprint_stride_length: 3.35'),
                 (r'(?m)^      max_yaw_degrees: 60$', '      max_yaw_degrees: 45'), (r'(?m)^      max_pitch_degrees: 35$', '      max_pitch_degrees: 20'), (r'mm7_m226_sword\.glb', 'mm7_m226_sword_opus.glb')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    b, k = re.subn(r'(?m)^        impact: 1\.032$', '        impact: 0.6', b); assert k == 2, k
    parts[i] = b; rows.append(b); n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
if len(sys.argv) > 3: open(sys.argv[3], 'w').write(''.join(rows))
