"""bind.py <actors.yml in> <out>: the three Mage rows for the new clips, blow times, strides, look and staff (text edit of those rows only)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Mage [ABC]\n  model: worlds/mm7/models/mm7_m274\.glb\n', b): continue
    for a, c in ((r'stride_length: 1\.49\b', 'stride_length: 1.294'), (r'run_stride_length: 2\.7427', 'run_stride_length: 1.846'), (r'max_yaw_degrees: 35', 'max_yaw_degrees: 25'), (r'(attack_melee:\n        impact: )0\.583', r'\g<1>0.6'), (r'(attack_ranged:\n        impact: )0\.583', r'\g<1>0.533'), (r'(cast:\n        impact: )1\.038', r'\g<1>0.733'), (r'(?m)^    attack_melee: Attack$', '    attack_melee: Strike'), (r'mm7_m274_staff\.glb', 'mm7_m274_staff_opus.glb'), (r'glow:\n        - palm_right\n        - staff_head\n', 'glow:\n        - palm_right\n'), (r'glow_scale: 0\.8', 'glow_scale: 1.0')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
