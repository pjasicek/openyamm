"""bind.py <actors.yml in> <out> [rows.yml]: the three rows of the necromancer (307, 308, 309) for the new model: strides, blow time and look limits (text edit of those rows only; rows already bound stay as they are). rows.yml = only the changed rows, for the lead."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); rows = []
for i, b in enumerate(parts):
    if '\n  model: worlds/mm7/models/mm7_m294.glb\n' not in b: continue
    for a, c, times in ((r'(?m)^    stride_length: .*$', '    stride_length: 1.5361', 1), (r'(?m)^    run_stride_length: .*$', '    run_stride_length: 2.5944', 1), (r'(?m)^      max_yaw_degrees: (?:50|35)$', '      max_yaw_degrees: 35', 1),
                        (r'(?m)^      max_pitch_degrees: 25$(?:\n      min_pitch_degrees: -12$)?', '      max_pitch_degrees: 25\n      min_pitch_degrees: -12', 1), (r'impact: 0\.7(?:22|33)', 'impact: 0.733', 3)): b, k = re.subn(a, c, b); assert k == times, (a, k, b[:300])
    parts[i] = b; rows.append(b)
assert len(rows) == 3, len(rows); open(sys.argv[2], 'w').write(''.join(parts)); print('bound', len(rows))
if len(sys.argv) > 3: open(sys.argv[3], 'w').write(''.join(rows))
