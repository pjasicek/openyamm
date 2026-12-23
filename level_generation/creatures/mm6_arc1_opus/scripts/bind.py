"""bind.py <actors.yml in> <out>: the bindings of mm6_arc1.glb (BArcher A, B, C) for the new clips: run clip, strides, release time. Text edit, everything else untouched."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if 'model: worlds/mm6/models/mm6_arc1.glb\n' not in b: continue
    for pat, new in ((r'(?m)^    run: .*$', '    run: Running'), (r'(?m)^    stride_length: .*$', '    stride_length: 1.35'), (r'(?m)^    run_stride_length: .*$', '    run_stride_length: 2.25'),
                     (r'(?m)^      attack_melee: \{impact: [\d.]+', '      attack_melee: {impact: 1.0'), (r'(?m)^      attack_ranged: \{impact: [\d.]+', '      attack_ranged: {impact: 1.0'), (r'(?m)^      cast: \{impact: [\d.]+', '      cast: {impact: 1.0')):
        b, k = re.subn(pat, new, b); assert k == 1, (pat, k, b[:300])
    b, k = re.subn(r'(?m)^(      cast: \{impact: 1\.0, glow: \[arrow_release\])(?!, glow_scale)', r'\1, glow_scale: 0.4', b); assert k == 1 or 'glow_scale: 0.4' in b      # she aims at the party: the full glow hid head and chest
    parts[i] = b; n += 1
print('bound', n); assert n == 3; open(sys.argv[2], 'w').write(''.join(parts))
