"""Stick sheet of source clips retargeted onto the rider (attack_lib.Src, carry trunk, AttackMelee wolf poses, source
time scaled onto the clip): per clip two rows (front, right side) in the rider frame: trunk, head, both arms, the
blade (red), the tip's path so far (orange). Usage: python3 attack_lib_sheet.py <src npz> <out png> [clip ...]
Env STEP (frame step, default 2)."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402
import attack_lib as A  # noqa: E402

R = F.Rig()
I = R.i
npz, out = sys.argv[1], sys.argv[2]
clips = sys.argv[3:] or [k[2:] for k in np.load(npz).files if k.startswith('R_')]
nf = R.nframes('AttackMelee')
LINKS = [('B_Pelvis', 'B_Spine1'), ('B_Spine1', 'B_Spine2'), ('B_Spine2', 'B_Neck'), ('B_Neck', 'B_Head'),
         ('B_Spine2', 'B_L_UpperArm'), ('B_Spine2', 'B_R_UpperArm'), ('B_L_UpperArm', 'B_L_Forearm'),
         ('B_L_Forearm', 'B_L_Hand'), ('B_R_UpperArm', 'B_R_Forearm'), ('B_R_Forearm', 'B_R_Hand')]
FR = list(range(0, nf, int(os.environ.get('STEP', '2'))))
T = 170
SC = 34.0
img = Image.new('RGB', (T * len(FR), 2 * T * len(clips)), (28, 28, 28))
dr = ImageDraw.Draw(img)


def pose_track(c):
    src = A.Src(npz, c, R)
    poses = []
    for f in range(nf):
        s = f / (nf - 1) * src.dur
        wolf = R.wolf_pose('AttackMelee', f)
        basis = R.carry.copy()
        P = R.fk(wolf, basis)
        Rf = P[I('B_Rider')][:3, :3] @ R.rest[I('B_Rider')][:3, :3].T
        P = A.apply_arm(R, wolf, P, basis, {b: src.rel(s, b) for b in A.ARM})
        o = P[I('B_Spine2')][:3, 3]
        loc = {n: Rf.T @ (P[I(n)][:3, 3] - o) for n in {x for l in LINKS for x in l}}
        M = P[I('Sword')]
        loc['tip'] = Rf.T @ (M[:3, :3] @ [0, 2.4, 0] + M[:3, 3] - o)
        loc['grip'] = Rf.T @ (M[:3, 3] - o)
        poses.append(loc)
    return poses


for r, c in enumerate(clips):
    poses = pose_track(c)
    for v in range(2):
        oy = (2 * r + v) * T + 105
        for k, f in enumerate(FR):
            ox = k * T + T // 2

            def pt(p):
                x = -p[0] if v == 0 else -p[1]       # front: the rider's right on the viewer's left; side: forward right
                return (ox + x * SC, oy - p[2] * SC)
            for a, b in LINKS:
                dr.line([pt(poses[f][a]), pt(poses[f][b])], fill=(120, 170, 255), width=2)
            for g in range(1, f + 1):
                dr.line([pt(poses[g - 1]['tip']), pt(poses[g]['tip'])], fill=(255, 150, 40), width=1)
            dr.line([pt(poses[f]['grip']), pt(poses[f]['tip'])], fill=(255, 50, 50), width=3)
            dr.text((k * T + 3, (2 * r + v) * T + 3), f'{c[-8:]} f{f} {f / R.fps:.2f}s {"front" if v == 0 else "right"}',
                    fill=(255, 255, 0))
img.save(out)
print(out)
