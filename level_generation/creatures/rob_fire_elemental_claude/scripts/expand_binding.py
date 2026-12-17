"""Writes the L5 fire elemental block of rise_of_baa/bindings_draft.yml with every descriptor spelled out (the actor
files use no YAML anchors): replaces the lines between '# >>> L5 fire elemental' and '# <<< L5 fire elemental'
after the header comment. Usage: expand_binding.py <bindings_draft.yml>"""
import sys

ANIM = """  animation:
    cast: Attack
    run: Walking
    stride_length: 1.0
    gait_rate: [0.8, 1.5]
    upper_body_root: Spine
    blend_seconds: 0.3
    sockets: {}
    events:
      attack_melee: {impact: 0.303}
      attack_ranged: {impact: 0.303}
  clips:
    standing: Standing
    walking: Walking
    attack_melee: Attack
    attack_ranged: Attack
    hit: Hit
    dying: Death
    dead: Dead
    fidget: Standing
"""
ROWS = [('Smoldering Elemental', 808, 'rob_a'), ('Flame Elemental', 809, 'rob_b'), ('Energy Elemental', 810, 'rob_c')]

path = sys.argv[1]
lines = open(path).read().split('\n')
a = lines.index('# >>> L5 fire elemental'); b = lines.index('# <<< L5 fire elemental')
head = [ln for ln in lines[a:b] if ln.startswith('#')]
body = []
for k, (name, mid, skin) in enumerate(ROWS):
    body.append(f'- descriptor: {name}\n  monster_ids: [{mid}]\n  model: engine/models/rob_fire_elemental.glb\n'
                f'  scale: 69.9997\n' + ('  scale_reference: Smoldering Elemental\n' if k else '') +
                f'  yaw_offset: -1.570796327\n  height: 160\n  radius: 60\n  skin: {skin}\n' + ANIM)
new = lines[:a] + head + ''.join(body).rstrip('\n').split('\n') + lines[b:]
open(path, 'w').write('\n'.join(new))
print('L5 fire elemental block:', len(ROWS), 'descriptors')
