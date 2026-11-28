#!/usr/bin/env python3
"""Build the selected ground castes from their pre-review exports and the approved MM9 claw."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

PROJECT = Path(__file__).resolve().parents[1]
CREATURES = PROJECT.parent
REPO = CREATURES.parents[1]
WORK = PROJECT / 'work/mm9_motion'
FITTER = CREATURES / 'audit_mm678_20261111/fixes/attack_tools/donor_attack.py'
sys.path.insert(0, str(CREATURES / 'claude_shared/floor'))
from glb_pose import Glb


def build_claw():
    source = Glb(PROJECT / 'work/pre_mm9_motion/hh_drudge.glb')
    # The shared fitter uses the target's standing clip to blend the attack at both ends.
    next(clip for clip in source.json['animations'] if clip['name'] == 'Demon_Standing')['name'] = 'Standing'
    standing = WORK / 'hh_drudge-standing.glb'
    source.write(standing)
    fitted = WORK / 'hh_drudge-claw.glb'
    job = {
        'target': str(standing.relative_to(REPO)),
        'out': str(fitted.relative_to(REPO)),
        'donor': 'assets_source/worlds/mm9/models/mm9_lesserdemon.glb',
        'donor_clip': 'AttackMelee',
        'clip': 'Drudge_MM9_Claw',
        'fps': 48,
        'timing': {'length': 0.70, 'impact': 0.341, 'donor_impact': 0.341},
        'map': {'B_Head': 'Xhead', 'B_L_Toe0': 'Bip01 L Toe21', 'B_R_Toe0': 'Bip01 R Toe21'},
        'spine_spread': True,
        'blend_in': 0.07,
        'blend_out': 0.12,
        'wrist_limit': {'knee': 40, 'max': 58, 'twist_max': 75},
    }
    settings = WORK / 'hh_drudge-claw.json'
    settings.write_text(json.dumps(job, indent=2))
    subprocess.run([sys.executable, FITTER, settings], cwd=REPO, check=True)
    result = Glb(fitted)
    next(clip for clip in result.json['animations'] if clip['name'] == 'Standing')['name'] = 'Demon_Standing'
    result.write(WORK / 'hh_drudge.glb')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('body', choices=['hh_drudge', 'hh_kreegan_trooper'])
    body = parser.parse_args().body
    WORK.mkdir(parents=True, exist_ok=True)
    if body == 'hh_drudge':
        build_claw()
    else:
        shutil.copyfile(PROJECT / 'work/pre_mm9_motion/hh_kreegan_trooper.glb', WORK / 'hh_kreegan_trooper.glb')
