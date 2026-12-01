#!/usr/bin/env python3
"""Write integration/actors.yml: the two jester descriptors on xeen_jester.glb (Clouds image 10), one skin each, clip
roles, stride lengths and the kick's impact from work/clip_timing.json.
- Xeen Madman B (Mad Fool, 11231): skin xjst_a, opaque, on the floor.
- Xeen Spirit A (Polter-Fool, 11260): skin xjst_p, the see-through spectral tier (BLEND), the same clips, on the
  floor: Xeen's own data has the Polter-Fool on foot (monster 78, flying 0), so the row gets `fly: N` (bind_rows.py)
  instead of the borrowed sheet ghost's Y, and no hover (a z_offset would also float the corpse).
Merge with ../xeen_tiers_claude/bind.py integration/actors.yml (inside the bindings lock). Args: none"""
import json
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[1]
T = json.load(open(ROOT / 'work/clip_timing.json'))
SCALE = 100.0          # units per metre: 1.60 m to the crown under the cap, 1.72 m to the back point
WALK, RUN = 3.04, 2.08   # stride.py on rig_v5: Walking is two Mixamo cycles (2.0 s, 1.52 m/s), Running 0.733 s
ROWS = {'Xeen Madman B': 'xjst_a', 'Xeen Spirit A': 'xjst_p'}
out = []
for d, skin in ROWS.items():
    e = {'descriptor': d, 'model': 'worlds/xeen/models/xeen_jester.glb', 'scale': SCALE, 'yaw_offset': -1.570796327}
    e['animation'] = {
        'sockets': {'palm_right': 'Socket_RightPalm', 'palm_left': 'Socket_LeftPalm'},
        'run': 'Running', 'stride_length': WALK, 'run_stride_length': RUN,
        'upper_body_root': 'B_Spine',
        'look': {'nodes': ['B_Neck', 'B_Head'], 'max_yaw_degrees': 45, 'max_pitch_degrees': 25},
        'events': {'attack_melee': {'impact': T['attack_impact_s']}}}
    e['clips'] = {'standing': 'Standing', 'walking': 'Walking', 'attack_melee': 'Attack', 'attack_ranged': 'Attack',
                  'hit': 'Hit', 'dying': 'Death', 'dead': 'Dead', 'fidget': 'Fidget'}
    e['skin'] = skin
    out.append(e)
hdr = ('# Xeen jester (xeen_jester_claude, D-243 / MODEL_REMAKE_PLAN N11): Clouds image 10, a juggler in a grey diamond\n'
       '# check suit and a three-pointed belled cap; three juggling balls on bones Ball_R/G/B (cascade in Standing,\n'
       '# Walking and Fidget, held in Running, tossed in Attack and Hit, dropped in Death). xjst_a Mad Fool (opaque);\n'
       '# xjst_p Polter-Fool (pale blue-white, BLEND; on foot as in Xeen). The attack is a front kick (melee rows).\n')
(ROOT / 'integration').mkdir(exist_ok=True)
(ROOT / 'integration/actors.yml').write_text(hdr + yaml.dump({'actors': out}, sort_keys=False, width=120))
print('INTEGRATION', len(out), T['attack_impact_s'], WALK, RUN)
