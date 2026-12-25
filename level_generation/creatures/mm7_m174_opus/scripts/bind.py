"""bind.py <actors.yml in> <out>: the three rows of the cleric of the Sun for the new model, as a proposal (text edit of those rows only; the input is only read): scale, clips, strides, socket and glow of the rays, limits of the head's turn."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Cleric Sun [ABC]\n  model: worlds/mm7/models/mm7_m174\.glb\n', b): continue
    for a, c in ((r'(?m)^  scale: 148\.0$', '  scale: 118.7'), (r'(?m)^    run: \S+$', '    run: Running'), (r'(?m)^    stride_length: \S+$', '    stride_length: 1.215'), (r'(?m)^    run_stride_length: \S+$', '    run_stride_length: 1.62'), (r'(?m)^    walking: \S+$', '    walking: Walking')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    b, k = re.subn(r'(?m)^      palm_right: Socket_Palm_R$', '      palm_right: Socket_Palm_R\n      rays: Socket_Rays', b); assert k == 1
    b, k = re.subn(r'(?m)^(      attack_ranged:\n        impact: \S+\n)', r'\1        effect: {id: "openyamm:fx/sun_crown", socket: rays, start: 0.4, end: 0.85}\n', b); assert k == 1      # the sprite's rays light up with the blow, about half as strong as the palm (scripts/sun_crown.yml)
    for a, c in ((r'(?m)^      max_yaw_degrees: \S+$', '      max_yaw_degrees: 30'), (r'(?m)^      max_pitch_degrees: \S+$', '      max_pitch_degrees: 8')): b, k = re.subn(a, c, b); assert k == 1, (a, k)      # look_limits.py: at 40 and 15 the chin sank into the mantle
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
