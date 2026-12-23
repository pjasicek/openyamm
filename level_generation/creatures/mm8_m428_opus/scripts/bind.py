"""bind.py <actors.yml in> <out> [walk stride] [run stride]: the three rows of the dark elf woman for the new model (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); w, r = (sys.argv[3:5] + ['0.9753', '1.5465'][len(sys.argv[3:5]):]); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Dark Elf Pesant Female [ABC]\n  model: worlds/mm8/models/mm8_m428\.glb\n', b): continue
    for a, c in ((r'scale: 118\.685078', 'scale: 110.754375'), (r'    run: Walking\n', '    run: Running\n'), (r'(?m)^    stride_length: 1\.2143$', f'    stride_length: {w}'), (r'(?m)^    run_stride_length: 1\.558$', f'    run_stride_length: {r}\n    events:\n      attack_melee:\n        impact: 0.567\n      attack_ranged:\n        impact: 0.567'),
                 (r'(?m)^    # Wimp AI never attacks.*\n    attack_melee: Walking\n    attack_ranged: Walking\n', '    attack_melee: Attack\n    attack_ranged: Attack\n'), (r"(?m)^  # The male peasant's dagger.*\n", ''), (r'mm8_m424_dagger\.glb', 'mm8_m428_dagger_opus.glb')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
