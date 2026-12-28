"""Stick figures of the donor clips from the side and the front, 12 moments each: sticks.py <out.png> <npz stems...>"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]
RPG = dict(hip='B_Pelvis', chest='B_Spine2', neck='B_Neck', head='B_Head', LA='B_L_UpperArm', LE='B_L_Forearm', LW='B_L_Hand', RA='B_R_UpperArm', RE='B_R_Forearm', RW='B_R_Hand', LT='B_L_Thigh', LK='B_L_Calf', LF='B_L_Foot', LO='B_L_Toe0', RT='B_R_Thigh', RK='B_R_Calf', RF='B_R_Foot', RO='B_R_Toe0')
MX = dict(hip='Hips', chest='Spine2', neck='Neck', head='Head', LA='LeftArm', LE='LeftForeArm', LW='LeftHand', RA='RightArm', RE='RightForeArm', RW='RightHand', LT='LeftUpLeg', LK='LeftLeg', LF='LeftFoot', LO='LeftToeBase', RT='RightUpLeg', RK='RightLeg', RF='RightFoot', RO='RightToeBase')
SEG = [('hip', 'chest'), ('chest', 'neck'), ('neck', 'head'), ('LA', 'LE'), ('LE', 'LW'), ('RA', 'RE'), ('RE', 'RW'), ('LA', 'RA'), ('LT', 'LK'), ('LK', 'LF'), ('LF', 'LO'), ('RT', 'RK'), ('RK', 'RF'), ('RF', 'RO'), ('LT', 'RT'), ('LW', 'RW')]
def load(stem):
    d = np.load(P / f'work/donors/{stem}.npz'); n = [str(x) for x in d['names']]; M = RPG if 'B_Pelvis' in n else MX; p = {k: d['pos'][:, n.index(v)] for k, v in M.items()}
    front = np.cross(p['LT'][0] - p['RT'][0], [0, 0, 1]); toe = (p['LO'] - p['LF'] + p['RO'] - p['RF']).mean(0); s = 1 / (p['hip'][0, 2] - min(p['LF'][:, 2].min(), p['RF'][:, 2].min()))
    a = np.arctan2(toe[0], toe[1]) if M is None else 0
    if toe[1] < 0: p = {k: v * [-1, -1, 1] for k, v in p.items()}          # all face +y, his left is -x (right-handed)
    o = p['hip'][0] * [1, 1, 0]; return {k: (v - o) * s for k, v in p.items()}, float(d['dur'])
if __name__ == '__main__':
    N = 12; W = 150; H = 190; rows = []
    for stem in sys.argv[2:]:
        p, dur = load(stem); n = len(p['hip'])
        for view in (0, 1):
            im = Image.new('RGB', (W * N, H), (40, 42, 46)); d = ImageDraw.Draw(im)
            for i, f in enumerate(np.linspace(0, n - 1, N).round().astype(int)):
                for a, b in SEG:
                    q = [((v[1] if view == 0 else v[0]) * 78 + W * i + W / 2, H - 12 - v[2] * 78) for v in (p[a][f], p[b][f])]
                    d.line((*q[0], *q[1]), fill=(255, 220, 90) if (a, b) == ('LW', 'RW') else (120, 200, 255) if a[0] == 'L' and a != 'LA' or (a, b) == ('LA', 'LE') else (255, 140, 120) if a[0] == 'R' else (230, 230, 230), width=2 if (a, b) == ('LW', 'RW') else 3)
                d.text((W * i + 4, 2), f'{dur * f / (n - 1):.2f}', fill=(255, 255, 255))
            if view == 0: d.text((40, 2), stem, fill=(255, 255, 0))
            rows.append(im)
    o = Image.new('RGB', (W * N, H * len(rows)));
    for i, r in enumerate(rows): o.paste(r, (0, i * H))
    o.save(sys.argv[1])
