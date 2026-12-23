"""bind.py <actors.yml in> <out>: the three bindings of mm8_m464.glb for the new clips, strides, looks and blow time (text edit, everything else untouched)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; ROLE = dict(standing='Standing', walking='Walking', attack_melee='Attack', attack_ranged='Attack', hit='Hit', dying='Death', dead='Dead', fidget='Fidget')
for i, b in enumerate(parts):
    if 'model: worlds/mm8/models/mm8_m464.glb' not in b: continue
    def put(pat, new):
        global b
        b, k = re.subn(pat, new, b); assert k == 1, (pat, k, b[:300])
    put(r'(?m)^    run: .*$', '    run: Running'); put(r'(?m)^    stride_length: .*$', '    stride_length: 1.1411'); assert 'run_stride_length' not in b and 'events:' not in b, 'already bound'; put(r'(?m)^(    stride_length: .*)$', r'\1\n    run_stride_length: 2.1425'); put(r'(?m)^      max_yaw_degrees: .*$', '      max_yaw_degrees: 45\n      min_pitch_degrees: -20')
    for r, c in ROLE.items(): put(rf'(?m)^    {r}: .*$', f'    {r}: {c}')
    put(r'(?m)^  clips:$', '    events:\n      attack_melee:\n        impact: 0.48\n      attack_ranged:\n        impact: 0.48\n  clips:'); parts[i] = b; n += 1
print('bound', n); assert n == 3; open(sys.argv[2], 'w').write(''.join(parts))
