"""bind.py <actors.yml in> <out>: the three rows of the cutpurse for the new model, as a proposal (text edit of those rows only; the input is only read): strides, contact, limits of the head's turn, knife."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: PeasantF3 [ABC]\n  model: worlds/mm6/models/mm6_mfp\.glb\n', b): continue
    for a, c in ((r'(?m)^    stride_length: \S+$', '    stride_length: 1.1465'), (r'(?m)^    run_stride_length: \S+$', '    run_stride_length: 1.9247'), (r'(?m)^    sprint_stride_length: \S+$', '    sprint_stride_length: 2.3292'), (r'(?m)^      max_yaw_degrees: \S+$', '      max_yaw_degrees: 45'), (r'(?m)^      max_pitch_degrees: \S+$', '      max_pitch_degrees: 20'), (r'mm6_mfp_knife\.glb', 'mm6_mfp_knife_opus.glb')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    b, k = re.subn(r'\{impact: 0\.35\}', '{impact: IMPACT}', b); assert k == 3, k
    parts[i] = b.replace('IMPACT', '0.467'); n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
