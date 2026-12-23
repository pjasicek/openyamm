"""bind.py <actors.yml in> <out>: the three dwarven soldier bindings for the new clips, strides, blow time and head limit (text edit, everything else untouched)."""
import json, re, sys
from pathlib import Path
B = json.loads((Path(__file__).parent / 'binding.json').read_text()); s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if 'model: worlds/mm7/models/mm7_m190.glb' not in b: continue
    for k in ('stride_length', 'run_stride_length', 'sprint_stride_length', 'max_yaw_degrees', 'max_pitch_degrees'): b, c = re.subn(rf'(?m)^(\s+{k}: ).*$', rf'\g<1>{B[k]}', b); assert c == 1, (k, c)
    b, c = re.subn(r'(impact: )[\d.]+', rf'\g<1>{B["impact"]}', b); assert c == 2, c; parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
