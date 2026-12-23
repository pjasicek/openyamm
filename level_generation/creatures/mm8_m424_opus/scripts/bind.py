"""bind.py <actors.yml in> <out>: the three rows of the dark elf man for the new model, clips, strides, blow time and dagger (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Dark Elf Pesant Male [ABC]\n  model: worlds/mm8/models/mm8_m424\.glb\n', b): continue
    for a, c in ((r'(?m)^  scale: 115\.22549242$', '  scale: 110.9'), (r'(?m)^    stride_length: 1\.2616$', '    stride_length: 1.516'), (r'(?m)^    run_stride_length: 2\.013467$', '    run_stride_length: 2.6896\n    events:\n      attack_melee:\n        impact: 0.667\n      attack_ranged:\n        impact: 0.667'), (r'(?m)^    walking: Walk2$', '    walking: Walking'),
                 (r'(?m)^    # Both native attack slots alias the walking frames\.\n    attack_melee: Walking\n    attack_ranged: Walking\n', '    attack_melee: Attack\n    attack_ranged: Attack\n'), (r'mm8_m424_dagger\.glb', 'mm8_m424_dagger_opus.glb')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
