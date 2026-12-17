#!/usr/bin/env python3
"""Lane L6: the shared-gates config (claude_shared/gates/run_gates.py) of a wave-1 R family on a B_* rig, written to
<project>/gates.json: the canonical bones map to themselves, the hands' fingers are B_<side>_Finger0..4, clips are
grouped from the base's clip names, no props (an R keeps the base's props; geometry and clips are the base's, so the
rows compare against the base run). Usage: l6_gates_json.py <family>"""
import json
import sys
from pathlib import Path

CREATURES = Path(__file__).resolve().parents[2]
family = sys.argv[1]
HERE = CREATURES / f'rob_{family}_claude'
sys.path.insert(0, str(HERE / 'scripts'))
import tp  # noqa: E402

g = tp.Glb(HERE / 'base' / f'{tp.CFG["targets"][0][1]}.glb')
names = [n.get('name', '') for n in g.doc['nodes']]
joints = {names[j] for j in g.doc['skins'][0]['joints']}
canon = ['B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head']
for s in 'LR':
    canon += [f'B_{s}_{b}' for b in ('Clavicle', 'UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand',
                                     'Thigh', 'Calf', 'Foot', 'Toe0')]
bones = {b: b for b in canon if b in joints}
clips = [a['name'] for a in g.doc.get('animations', [])]
groups = {'rest': ['Standing', 'Fidget'], 'walk': ['Walking', 'Walk2'], 'run': ['Running', 'Jog', 'Run2', 'Sprint'],
          'attack': ['Attack', 'Attack2', 'Cast']}
cfg = {
    'version': 1,
    'bones': bones,
    'hands': {s: {'elbow_hinge_axis': [0, 1, 0], 'fingers': [f'B_{s}_Finger{i}' for i in range(5)]} for s in 'LR'},
    'props': [],
    'cloth': [],
    'clips': {k: [c for c in v if c in clips] for k, v in groups.items() if any(c in clips for c in v)},
    'posture': {
        '*': {'pelvis_min_m': 0.55, 'pelvis_max_m': 1.1, 'trunk_lean_deg': 45},
        'Death': {'pelvis_min_m': 0.0, 'pelvis_max_m': 1.1, 'trunk_lean_deg': 180},
        'Dead': {'pelvis_min_m': 0.0, 'pelvis_max_m': 0.4, 'trunk_lean_deg': 180},
    },
}
(HERE / 'gates.json').write_text(json.dumps(cfg, indent=1) + '\n')
print('WROTE', HERE / 'gates.json', len(bones), 'bones', cfg['clips'])
