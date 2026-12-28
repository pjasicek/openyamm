"""bind.py <actors.yml in> <out>: the three rows of the MM7 lich for the new model and staff, as a proposal (text edit of those rows only; the input is only read)."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Lich [ABC]\n  model: worlds/mm7/models/mm7_m270\.glb\n', b): continue
    for a, c, m in ((r'(?m)^    stride_length: \S+$', '    stride_length: 1.23', 1), (r'(?m)^    run_stride_length: \S+$', '    run_stride_length: 1.55', 1), (r'offset: \[0, 0\.575, 0\]', 'offset: [0, 0.546, 0]', 1), (r'impact: 0\.906', 'impact: 0.633', 3), (r'(?m)^    walking: \S+$', '    walking: Walking', 1), (r'mm7_m270_staff\.glb', 'mm7_m270_staff_opus.glb', 1), (r'glow_effect: openyamm:fx/casting_sparkles\}', 'glow_effect: openyamm:fx/casting_sparkles, release: staff_head}', 2)):
        b, k = re.subn(a, c, b); assert k == m, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
