#!/usr/bin/env python3
"""Stage 2 of the Pit Lord body: the PL_* clips from the humanoid set's 2Hand Axe clips through donor_attack.py
(world-rotation copy from the donor's T-pose `Rest` onto target_ref.glb's matching `Standing`, i.e. absolute poses),
chained into work/body/clips_raw.glb.  pl_clips.py [--only NAME ...]"""
import argparse
import json
import subprocess
import sys

from pl_common import REPO, WORK

FITTER = REPO / 'level_generation/creatures/audit_mm678_20261111/fixes/attack_tools/donor_attack.py'
CORE = ['B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head']
LIMBS = ['Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0']
MAP = {b: b for b in CORE + [f'B_{s}_{l}' for s in 'LR' for l in LIMBS]}

# name: donor clip, extra job keys
CLIPS = {
    'PL_Standing': ('2HandAxeIdle', {}),
    'PL_Walking': ('2HandAxeWalkSlow', {}),
    'PL_Running': ('2HandAxeRunForward', {}),
    'PL_Attack': ('2HandAxeAttack4', {}),
    'PL_Strike': ('2HandAxeAttack1', {}),
    'PL_Hit': ('2HandAxeGetHitF1', {}),
    'PL_Death': ('2HandAxeDeath1', {'gains': {'travel': 0.5}, 'trunk_yaw_max': None}),
    'PL_Fidget': ('2HandAxeIdleAlert1', {}),
    'PL_Roar': ('2HandAxeBoost1', {}),
}


def rel(p):
    return str(p.relative_to(REPO))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--set', default='{}', help='JSON merged into every job')
    args = ap.parse_args()
    sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
    import glb_pose
    donor = glb_pose.Model(glb_pose.Glb(WORK / 'donor_rest.glb'))
    target = WORK / 'target_ref.glb'
    for name, (dclip, extra) in CLIPS.items():
        times = donor.clip_times(dclip)
        L = round(times[-1] - times[0], 6)
        out = WORK / f'step_{name}.glb'
        job = {
            'target': rel(target), 'out': rel(out), 'donor': rel(WORK / 'donor_rest.glb'), 'donor_clip': dclip,
            'donor_ref': 'Rest', 'clip': name, 'fps': 30,
            'timing': {'length': L, 'impact': L / 2, 'donor_impact': times[0] + L / 2},
            'map': MAP, 'target_forward': [0, 0, 1], 'donor_forward': [0, 0, -1],
            'blend_in': 0, 'blend_out': 0, 'feet': 'ik', 'trunk_yaw_max': 45,
            'wrist_limit': {'knee': 40, 'max': 58, 'twist_max': 75}, 'floor': 'none',
        }
        job.update(extra)
        job.update(json.loads(args.set))
        path = WORK / f'job_{name}.json'
        path.write_text(json.dumps(job, indent=1))
        r = subprocess.run([sys.executable, str(FITTER), str(path)], cwd=REPO, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout[-2000:], r.stderr[-3000:])
            raise SystemExit(name)
        rep = json.loads(path.with_suffix('.report.json').read_text())
        print('CLIP', name, dclip, L, 'turn', rep['facing']['turn_deg'], 'scale', rep['travel_scale'],
              'ik_miss', rep.get('ik_miss_m'), 'floor_lift', rep.get('floor_lift_m'), 'foot_low', rep.get('foot_low_m'),
              'wrist', rep.get('wrist_limited_deg'), flush=True)
        target = out
    (WORK / 'clips_raw.glb').write_bytes(target.read_bytes())
    print('WROTE', WORK / 'clips_raw.glb')


if __name__ == '__main__':
    main()
