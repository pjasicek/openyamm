"""bind.py <actors.yml in> <out>: the three rows of the dark elf warrior for the new model: scale, clip and node names, strides, blow times (text edit of those rows only). SCALE: the old model's height in the game stays."""
import re, sys
from pathlib import Path
SCALE = __import__('json').loads((Path(__file__).resolve().parents[1] / 'scripts/tune.json').read_text())['scale']
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Dark Elf Warrior [ABC]\n  model: worlds/mm8/models/mm8_m432\.glb\n', b): continue
    for a, c, want in ((r'(?m)^  scale: 120\.3479285988$', f'  scale: {SCALE}', 1), (r'(?m)^    run: Jog$', '    run: Running', 1), (r'(?m)^    cast: Attack$', '    cast: Cast', 1), (r'(?m)^    stride_length: 1\.9152$', '    stride_length: 1.62', 1), (r'(?m)^    run_stride_length: 2\.6637$', '    run_stride_length: 2.50', 1), (r'(?m)^    sprint: Running$', '    sprint: Sprint', 1), (r'(?m)^    sprint_stride_length: 3\.509$', '    sprint_stride_length: 2.72', 1),
                       (r'(?m)^      palm_left: Socket_Spell$', '      palm_left: Spell', 1), (r'(?m)^        impact: 0\.973$', '        impact: 0.57', 2), (r'cast: \{impact: 0\.973,', 'cast: {impact: 0.57,', 1), (r'glow_effect: openyamm:fx/casting_sparkles\}', 'glow_effect: openyamm:fx/casting_sparkles, glow_scale: 0.7}', 1), (r'(?m)^    walking: Walk2$', '    walking: Walking', 1), (r'(?m)^    node: Socket_Sword$', '    node: Sword', 1), (r'(?m)^  - model: worlds/mm8/models/mm8_m432_sword\.glb$', '  - model: worlds/mm8/models/mm8_m432_sword_opus.glb', 1)):
        b, k = re.subn(a, c, b); assert k == want, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
