#!/usr/bin/env python3
"""Writes integration/actors.yml: the orc family's bindings on xeen_orc.glb (skins, scales and attachments per row).
Clip times from scripts/clip_timing.py and hand_track.py: Attack = the underhand spear thrust with a lunge, blow at
0.616 s; Cast (the shaman) = the left palm thrust forward, release at 0.30 s from Socket_LeftPalm (the palm reaches
full extension at 0.27 s and holds to 0.67 s), glow on the palm and the staff crystal. Strides from stride.py
(planted-foot speed): walk 1.33 m, run 1.42 m."""
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[1]
M = 'worlds/xeen/models/'
ATT = {'spear': {'model': M + 'xeen_orc_spear.glb', 'node': 'Spear'}, 'sword': {'model': M + 'xeen_orc_sword.glb', 'node': 'Sword'},
       'staff': {'model': M + 'xeen_orc_staff.glb', 'node': 'Staff'}, 'shield': {'model': M + 'xeen_orc_shield.glb', 'node': 'Shield'},
       'helm': {'model': M + 'xeen_orc_helm.glb', 'node': 'Helm'}}
ROWS = [  # descriptor, skin, scale, scale_reference, attachments, caster
    ('Xeen Orc A', 'orc_a', 110.0, None, ('spear', 'shield'), False),
    ('Xeen Orc B', 'orc_b', 110.0, 'Xeen Orc A', ('spear', 'shield'), False),
    ('Xeen Orc C', 'orc_c', 112.0, 'Xeen Orc A', ('sword',), False),
    ('Xeen Drum-Master', 'orc_dm', 116.0, 'Xeen Orc A', ('spear', 'shield'), False),
    ('Xeen Orc Warband A', 'orc_e', 112.0, None, ('sword', 'shield'), False),
    ('Xeen Orc Warband B', 'orc_sh', 112.0, 'Xeen Orc Warband A', ('staff', 'helm'), True),
    ('Xeen Orc Warband C', 'orc_cap', 118.0, 'Xeen Orc Warband A', ('sword', 'shield'), False),
    ('Xeen Orc Warband D', 'orc_snog', 108.0, None, (), False),
    ('Xeen Shaalth', 'orc_sha', 126.0, 'Xeen Orc Warband A', ('staff', 'helm'), False),   # D43's look; his row casts nothing
]
out = []
for desc, skin, scale, ref, att, caster in ROWS:
    anim = {'sockets': {'palm_left': 'Socket_LeftPalm', 'palm_right': 'Socket_RightPalm'}}
    if caster:
        anim['sockets']['staff_crystal'] = 'Socket_StaffCrystal'
        anim['cast'] = 'Cast'
    anim.update({'run': 'Running', 'stride_length': 1.33, 'run_stride_length': 1.42, 'upper_body_root': 'B_Spine',
                 'look': {'nodes': ['B_Neck', 'B_Head'], 'max_yaw_degrees': 45, 'max_pitch_degrees': 25},
                 'events': {'attack_melee': {'impact': 0.616}, 'attack_ranged': {'impact': 0.616}}})
    if caster:
        anim['events']['cast'] = {'impact': 0.3, 'glow': ['palm_left', 'staff_crystal'], 'release': 'palm_left'}
    e = {'descriptor': desc, 'model': M + 'xeen_orc.glb', 'scale': scale}
    if ref:
        e['scale_reference'] = ref
    e.update({'yaw_offset': -1.570796327, 'skin': skin, 'animation': anim,
              'clips': {'standing': 'Standing', 'walking': 'Walking', 'attack_melee': 'Attack', 'attack_ranged': 'Attack',
                        'hit': 'Hit', 'dying': 'Death', 'dead': 'Dead', 'fidget': 'Fidget'}})
    if att:
        e['attachments'] = [dict(ATT[a]) for a in att]
    out.append(e)
head = ('# Xeen orc family on the new orc (xeen_orc_claude, N2 of devdocs/xeen/MODEL_REMAKE_PLAN.md): one body, nine skins\n'
        '# (regions: leotard, helmet, skin, gloves), attachments per row (spear, sword, staff, round shield, skull helm).\n'
        '# Merge with: python3 level_generation/creatures/xeen_tiers_claude/bind.py integration/actors.yml\n')
(ROOT / 'integration' / 'actors.yml').write_text(head + yaml.dump({'actors': out}, sort_keys=False, width=120))
print('BINDINGS', len(out))
