"""bind.py <actors.yml in> <out>: the villager's three bindings for the new model: joints, strides, the claw blow at 0.80 s, Dead (text edit, everything else untouched)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if 'model: worlds/mm8/models/mm8_lizardman_peasant.glb' not in b: continue
    for a, c in ((r'(?m)^    stride_length: .*$', '    stride_length: 1.516'), (r'(?m)^    run_stride_length: .*$', '    run_stride_length: 2.888'), (r'(?m)^    sprint_stride_length: .*$', '    sprint_stride_length: 4.40'), (r'(?m)^    upper_body_root: .*$', '    upper_body_root: B_Spine'), (r'(?m)^      nodes: \[neck, Head\]$', '      nodes: [B_Neck, B_Head]'),
                 (r'(?m)^    # Both native attack slots alias the walking frames\.\n    attack_melee: Walk\n    attack_ranged: Walk$', '    attack_melee: Attack\n    attack_ranged: Attack'), (r'(?m)^    look:$', '    events:\n      attack_melee:\n        impact: 0.80\n      attack_ranged:\n        impact: 0.80\n    look:'), (r'(?m)^    dead: Corpse$', '    dead: Dead')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k, b[:300])
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
