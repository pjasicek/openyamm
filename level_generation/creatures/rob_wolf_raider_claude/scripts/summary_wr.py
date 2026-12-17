#!/usr/bin/env python3
"""Wolf rig v1 summary (system python): merges the stage reports into work/wolf_fit_v1.json.
Reads work/groups_v1.json, interior_v1.json, fit_v1.json, rig_v1.json, clips_v1.json and gait_v1.txt (gait_measure.py
on the check GLB). Usage: summary_wr.py"""
import json
from pathlib import Path

N = Path(__file__).resolve().parents[1]
w = N / 'work'
groups = json.load(open(w / 'groups_v1.json'))
interior = json.load(open(w / 'interior_v1.json'))
fit = json.load(open(w / 'fit_v1.json'))
rig = json.load(open(w / 'rig_v1.json'))
clips = json.load(open(w / 'clips_v1.json'))
gait_txt = (w / 'gait_v1.txt').read_text().strip().splitlines() if (w / 'gait_v1.txt').exists() else []
lo, hi = fit['bbox_all']
wlo, whi = fit['bbox_wolf']
by_group = {}
for d in groups['pieces']:
    g = by_group.setdefault(d['group'], {'pieces': 0, 'verts': 0, 'members': []})
    g['pieces'] += 1
    g['verts'] += d['n']
    g['members'].append(f"{d['piece']}: {d['kind']}")
out = {
    'stage': 'wolf rig v1 (lane L3): Meshy wolf on the MM9 WOLF skeleton, MM9 clips, rider rigid on the saddle bone',
    'global_transform': {'matrix_4x4': fit['global_matrix_4x4'], 'scale': fit['global_scale'],
                         'rotation_deg': fit['global_rot_deg'], 'translate': fit['global_translate'],
                         'applies_to': 'every piece (wolf, tack, rider); X_fit = M @ X (clean_v0 coordinates)'},
    'bbox_model_units': {'all': fit['bbox_all'], 'wolf': fit['bbox_wolf'], 'mm9_wolf': fit['bbox_mm9_wolf'],
                         'dims_all_xyz': [round(h - l, 3) for l, h in zip(lo, hi)],
                         'dims_wolf_xyz': [round(h - l, 3) for l, h in zip(wlo, whi)]},
    'piece_groups': by_group,
    'cleanup': {'body_audit_before': groups['body_audit'], 'interior_regions': interior['regions'][:12],
                'interior_faces_deleted': interior['interior_faces']},
    'fit': {k: fit[k] for k in ('head_icp_t', 'body_under_rider', 'fit_disp_by_group', 'wolf_dist_to_mm9_mean',
                                'wolf_dist_to_mm9_p90', 'verts', 'tris')},
    'fit_chains': {n: {k: c[k] for k in ('meshy_len', 'mm9_len', 'segment_stretch', 'seg_rot_deg')}
                   for n, c in fit['chains'].items()},
    'weights': {k: rig[k] for k in ('rig_diffuse', 'rig_hinge', 'tack', 'rider', 'teeth', 'small_pieces',
                                    'max_influences', 'unweighted', 'mouth_plane_accuracy')},
    'joint_heads_rest': clips['joint_heads_rest'],
    'clips': clips['clips'],
    'bite_seconds': clips['bite_seconds'],
    'floor': clips['floor'],
    'per_clip_numbers': clips['per_clip'],
    'contact_bind': clips['contact_bind'],
    'strides_blender': clips['gait'],
    'gait_measure_glb': gait_txt,
    'skin_check_max_diff': clips['skin_check_max_diff'],
    'spine_local_rotation_max_deg': clips['spine_local_rotation_max_deg'],
    'pose_extents_glb': (w / 'pose_dims_v1.txt').read_text().strip().splitlines()
    if (w / 'pose_dims_v1.txt').exists() else [],
}
json.dump(out, open(w / 'wolf_fit_v1.json', 'w'), indent=1)
print('SUMMARY', w / 'wolf_fit_v1.json')
