"""bind.py <actors.yml in> <out>: the three skeleton warrior rows for the new model (text edit of those rows only; the input is only read)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; assert sys.argv[1] != sys.argv[2] and 'assets_dev' not in sys.argv[2]
ROWS = ((r'(?m)^    run: Jog$', '    run: Running'), (r'(?m)^    stride_length: 1\.4508$', '    stride_length: 1.50'), (r'(?m)^    run_stride_length: 1\.2224$', '    run_stride_length: 2.30'),
        (r'(?m)^    sprint_stride_length: 1\.6588$', '    sprint_stride_length: 3.00'), (r'Bip01 Spine1', 'B_Spine1'), (r'Bip01 Head', 'B_Head'), (r'max_yaw_degrees: 45', 'max_yaw_degrees: 24'),
        (r'max_pitch_degrees: 25', 'max_pitch_degrees: 15\n      min_pitch_degrees: -2'), (r'attack_melee: \{impact: 0\.75\}', 'attack_melee: {impact: 0.767}'), (r'attack_ranged: \{impact: 0\.75\}', 'attack_ranged: {impact: 0.767}'),
        (r'(?m)^    fidget: Fidget(Long)?$', '    fidget: Fidget'), (r'mm7_m398_sword\.glb', 'mm7_m398_sword_opus.glb'), (r'mm7_m398_arrows\.glb', 'mm7_m398_arrows_opus.glb'), (r'mm7_m398_arrows_flank\.glb', 'mm7_m398_arrows_flank_opus.glb'))
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Skeleton Warrior [ABC]\n  model: worlds/mm7/models/mm7_m398\.glb\n', b): continue
    for a, c in ROWS: b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
