"""bind.py <actors.yml in> <out>: the three rows of the Magyar for the new model, as a proposal (text edit of those rows only; the input is only read): strides, contacts, sockets, the push of the left hand for the missile, sword."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
CAST = 'impact: 0.5, glow: [l_hand], glow_effect: openyamm:fx/casting_sparkles, release: l_hand'
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Barbarian [ABC]\n  model: worlds/mm6/models/mm6_bar1\.glb\n', b): continue
    for a, c in ((r'(?m)^    stride_length: \S+$', '    stride_length: 1.5038'), (r'(?m)^    run_stride_length: \S+$', '    run_stride_length: 2.7286'), (r'(?m)^    sprint_stride_length: \S+$', '    sprint_stride_length: 3.5028'),
                 (r'(?m)^      l_finger2: \{.*\}\n      r_hand: \{.*\}$', '      l_hand: {node: Socket_Palm_L, offset: [0, 0, 0]}'), (r'(?m)^    cast: Attack$', '    cast: Cast'), (r'(?m)^    attack_ranged: Attack$', '    attack_ranged: Cast'),
                 (r'(?m)^    # The blow \(the slice.*\n(    #.*\n)*', '    # Attack: the sword crosses the victim at 0.5 s of 1.267 s. Cast: the free left hand pushes the missile off at 0.5 s of 1.2 s.\n'),
                 (r'(?m)^      attack_melee: \{impact: 0\.87\}$', '      attack_melee: {impact: 0.5}'), (r'(?m)^      attack_ranged: \{.*\}$', '      attack_ranged: {' + CAST + '}\n      cast: {' + CAST + '}'), (r'mm6_bar1_sword\.glb', 'mm6_bar1_sword_opus.glb')):
        b, k = re.subn(a, c, b); assert k == 1, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
