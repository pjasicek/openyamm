"""bind.py <actors.yml in> <out> [xeen]: the bindings of mm8_m620.glb for the new clips, strides, size and blow time (text edit, everything else untouched)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
ROLE = dict(standing='Standing', walking='Walking', attack_melee='Attack', attack_ranged='Attack', hit='Hit', dying='Death', dead='Dead', fidget='Fidget')
for i, b in enumerate(parts):
    if 'model: worlds/mm8/models/mm8_m620.glb' not in b: continue
    def put(pat, new):
        global b
        b, k = re.subn(pat, new, b); assert k == 1, (pat, k, b[:300])
    put(r'(?m)^  scale: .*$', '  scale: 121.6'); put(r'(?m)^    run: .*$', '    run: Running'); put(r'(?m)^    stride_length: .*$', '    stride_length: @WALK@'); put(r'(?m)^    run_stride_length: .*$', '    run_stride_length: @RUN@')
    for r, c in ROLE.items(): put(rf'(?m)^    {r}: .*$', f'    {r}: {c}')
    put(r'(?m)^  clips:$', '    events:\n      attack_melee:\n        impact: 0.9\n      attack_ranged:\n        impact: 0.9\n  clips:')
    b = b.replace('@WALK@', '1.41').replace('@RUN@', '2.5'); parts[i] = b; n += 1
print('bound', n); assert n; open(sys.argv[2], 'w').write(''.join(parts))
