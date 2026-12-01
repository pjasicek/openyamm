#!/usr/bin/env python3
"""Write integration/actors.yml: the five ninja descriptors on xeen_ninja.glb with the sword attachment, one skin each,
clip roles, stride lengths and the action events from work/clip_timing.json (Attack impact = the sword hand at 95 % of
its forward travel in the cut; AttackRanged = the left-hand star throw, glow on and release from Socket_LeftPalm).
Merge with ../xeen_tiers_claude/bind.py integration/actors.yml (inside the bindings lock). Args: none"""
import json
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[1]
T = json.load(open(ROOT / 'work/clip_timing.json'))
SCALE = 100.0
SKINS = {'Xeen Ninja A': 'xnin_a', 'Xeen Ninja B': 'xnin_b', 'Xeen Ninja C': 'xnin_c', 'Xeen Ninja D': 'xnin_d',
         'Xeen Clan Master': 'xnin_m'}
out = []
for d, skin in SKINS.items():
    out.append({
        'descriptor': d, 'model': 'worlds/xeen/models/xeen_ninja.glb', 'scale': SCALE, 'yaw_offset': -1.570796327,
        'animation': {
            'sockets': {'palm_right': 'Socket_RightPalm', 'palm_left': 'Socket_LeftPalm'},
            'run': 'Running', 'stride_length': 1.72, 'run_stride_length': 2.06, 'upper_body_root': 'B_Spine',
            'look': {'nodes': ['B_Neck', 'B_Head'], 'max_yaw_degrees': 45, 'max_pitch_degrees': 25},
            'events': {'attack_melee': {'impact': T['attack_impact_s']},
                       'attack_ranged': {'impact': T['cast_impact_s'], 'glow': ['palm_left'], 'release': 'palm_left'}}},
        'clips': {'standing': 'Standing', 'walking': 'Walking', 'attack_melee': 'Attack', 'attack_ranged': 'AttackRanged',
                  'hit': 'Hit', 'dying': 'Death', 'dead': 'Dead', 'fidget': 'Fidget'},
        'skin': skin,
        'attachments': [{'model': 'worlds/xeen/models/xeen_ninja_sword.glb', 'node': 'Sword'}]})
hdr = ('# Xeen Ninja (xeen_ninja_claude, MODEL_REMAKE_PLAN N6): Clouds image 24, one model, five skins (region ramps on\n'
       '# the blue suit and the black under-layers, body and head): xnin_a Ninja (native blue), xnin_b Shadow Ninja\n'
       '# (charcoal), xnin_c Ninja Master (black and red), xnin_d Clan Survivor (moss green, umber), xnin_m Clan Master\n'
       '# (crimson, black). Ninja-to in the right fist (attachment xeen_ninja_sword.glb on the Sword node); the stars\n'
       '# leave Socket_LeftPalm. Scale 100 units per metre (1.74 m to the crown, 1.78 m to the hood peaks).\n')
(ROOT / 'integration/actors.yml').write_text(hdr + yaml.dump({'actors': out}, sort_keys=False, width=120))
print('INTEGRATION', len(out), T['attack_impact_s'], T['cast_impact_s'])
