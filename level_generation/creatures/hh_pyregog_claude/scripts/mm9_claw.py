"""Fit the Pyre's left-hand strike from the MM9 Ghoul, using the target's own standing guard and orb hand."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[2]
WORK = PROJECT / 'work/mm9_motion'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, default=PROJECT / 'work/pre_mm9_motion/hh_pyregog.glb')
    parser.add_argument('--out', type=Path, default=WORK / 'hh_pyregog.glb')
    parser.add_argument('--report', type=Path, default=WORK / 'fit.json')
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    job = {
        'target': str(args.target.resolve()), 'out': str(args.out.resolve()), 'clip': 'Attack', 'replace': True,
        'donor': 'assets_source/worlds/mm9/models/mm9_ghoul.glb', 'donor_clip': 'AttackMelee',
        'mirror': True, 'donor_ref': 'clip0', 'feet': 'planted', 'floor': 'lift',
        'timing': {'length': .9, 'impact': .46666667, 'donor_impact': .43333333, 'donor_end': .54},
        'gains': {'pelvis': .3, 'spine': .65, 'neck': .35, 'head': .3, 'arms': 1, 'legs': 0,
                  'travel': .15, 'lift': 0},
        'gain_bone': {'B_R_Clavicle': .3, 'B_R_UpperArm': .25, 'B_R_Forearm': .25, 'B_R_Hand': .22},
        'blend_in': .08, 'blend_out': .395, 'trunk_yaw_max': 35, 'spine_spread': True,
        'wrist_limit': {'knee': 38, 'max': 57, 'twist_max': 70},
        'arm_direction': {'ramp': [.04, .28, .55, .82], 'weight': .85, 'bones': ['B_L_UpperArm', 'B_L_Forearm']},
        # Open the leading hand around the planted left knee. The opposite shoulder keeps the orb clear of the thigh.
        'extra': {'pre': [['B_L_UpperArm', [-18, 0, 10], 0, .033, .055, .145, 'chain'],
                          ['B_R_UpperArm', [-8, 0, -24], 0, .08, .817, .9, 'chain']]},
    }
    job_path = args.report.resolve().with_suffix('.job.json')
    job_path.write_text(json.dumps(job, indent=2))
    donor = PROJECT.parent / 'audit_mm678_20261111/fixes/attack_tools/donor_attack.py'
    subprocess.run([sys.executable, str(donor), str(job_path), '--report', str(args.report.resolve())],
                   cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
