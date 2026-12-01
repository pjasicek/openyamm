#!/usr/bin/env python3
"""integration/actors.yml: the Clouds ogres (Xeen Ogre A, B, C and the Ogre Chieftain, X32) on xeen_ogre.glb.
Scale 105: the hunched Standing clip tops at 1.69 m -> 177 units (the rows' collision height); bind pose 1.80 m -> 189.
Strides from work/clip_timing.json-era measurements (README): walk 2.03 m per 1.433 s cycle (the root travel removed by
inplace.py), run 2.54 m per 0.867 s (planted-foot speed x cycle, stride.py). Impact from work/clip_timing.json.
The Darkside rows (Ogre D-G, Graalg) stay on xeen_ogr and are not written here."""
import json
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[1]
T = json.load(open(ROOT / 'work/clip_timing.json'))
SKINS = {'Xeen Ogre A': 'ogre_a', 'Xeen Ogre B': 'ogre_b', 'Xeen Ogre C': 'ogre_c', 'Xeen Ogre Chieftain': 'ogre_chieftain'}
acts = []
for d, skin in SKINS.items():
    acts.append({
        'descriptor': d, 'model': 'worlds/xeen/models/xeen_ogre.glb', 'scale': 105.0, 'yaw_offset': -1.570796327,
        'skin': skin,
        'animation': {'run': 'Running', 'stride_length': 2.03, 'run_stride_length': 2.54, 'upper_body_root': 'B_Spine',
                      'events': {'attack_melee': {'impact': round(T['attack_impact_s'], 3)}},
                      'look': {'nodes': ['B_Neck', 'B_Head'], 'max_yaw_degrees': 35, 'max_pitch_degrees': 20}},
        'clips': {'standing': 'Standing', 'walking': 'Walking', 'attack_melee': 'Attack', 'attack_ranged': 'Attack',
                  'hit': 'Hit', 'dying': 'Death', 'dead': 'Dead', 'fidget': 'Fidget'}})
(ROOT / 'integration').mkdir(exist_ok=True)
yaml.safe_dump({'actors': acts}, open(ROOT / 'integration/actors.yml', 'w'), sort_keys=False, width=120)
print('BINDINGS', list(SKINS))
