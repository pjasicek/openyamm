"""Assembles work/rider_rig_v1.json from the stage outputs: joints (rider_joints_v1.json), rig and graft
(rider_rig_stage1.json), scimitar and pose (rider_pose_v1.json, rider_solve_v1.json), gates (rider_gates_v1.json),
plus the skeleton and the prop transform read back from the exported GLBs. Usage: python3 rider_report.py"""
import json
import sys
from pathlib import Path

import numpy as np

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

W = N / 'work'


def load(name):
    p = W / name
    return json.loads(p.read_text()) if p.exists() else None


J, R1, P1, SO, GA = (load(x) for x in ('rider_joints_v1.json', 'rider_rig_stage1.json', 'rider_pose_v1.json',
                                       'rider_solve_v1.json', 'rider_gates_v1.json'))
g = Glb(str(N / 'export' / 'check' / 'rider_v1_check.glb'))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
joint_names = [names[j] for j in m.joints]
rider = [n for n in joint_names if n.startswith('B_') or n == 'Sword']
parent = {names[i]: (names[m.parent[i]] if m.parent[i] >= 0 else None) for i in range(len(names))}
sock = names.index('Sword')
W0 = m.world({})
pg = Glb(str(N / 'export' / 'check' / 'rider_v1_scimitar.glb'))
pv = Model(pg).primitives[0]['positions']
out = {
    'skeleton': {'armature': 'MM9_Rig', 'joints_total': len(joint_names), 'rider_bones': len(rider),
                 'rider_bone_names': rider, 'B_Rider_parent': parent.get('B_Rider'),
                 'B_Pelvis_parent': parent.get('B_Pelvis'), 'Sword_parent': parent.get('Sword'),
                 'twist_bones': [n for n in rider if 'Twist' in n]},
    'joints': {'positions_blender': J['joints'], 'estimate_gap': J['estimate_gap'],
               'inside_winding': J['inside_winding'], 'lengths': J['lengths'], 'notes': J['notes']},
    'units': {'model_height': 3.76, 'meshy_fit_scale': 3.6404, 'scimitar_scale_from_meshy': R1['sword_socket']['sword_len']},
    'graft': {k: R1[k] for k in ('cut', 'hand_len_target', 'rest_wrist_bend_deg', 'hand_swing_vs_forearm_deg',
                                 'rider_tris_before', 'rider_tris_after', 'body_tris_after', 'heat', 'frame_error_deg')
              if k in R1},
    'weights': R1.get('garments'),
    'scimitar': P1.get('scimitar') if P1 else None,
    'prop': {'glb': 'export/check/rider_v1_scimitar.glb', 'node': 'Sword', 'joint_space': True,
             'sword_rest_world_gltf': np.round(W0[sock], 6).tolist(),
             'socket_blender': R1['sword_socket'],
             'extent_joint_space': [np.round(pv.min(0), 4).tolist(), np.round(pv.max(0), 4).tolist()]},
    'pose': SO['report'] if SO else None,
    'apply_check': P1.get('apply_check') if P1 else None,
    'gates': GA,
}
(W / 'rider_rig_v1.json').write_text(json.dumps(out, indent=1, default=float))
print('REPORT', W / 'rider_rig_v1.json', '| rider bones', len(rider), '| B_Rider parent', parent.get('B_Rider'))
