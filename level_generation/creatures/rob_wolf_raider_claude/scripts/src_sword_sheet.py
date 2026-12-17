"""Stick-figure sheet of the source sword attacks (work/src_sword.npz) seen from the front and from the right, with our
scimitar on the right hand (its direction in our hand frame applied to the source hand's world rotation: the world
rotation copy of the retarget). One row per clip, 7 frames. Also prints per clip: highest blade tip over the head,
the fastest tip frame (the blow), and where the tip ends.
Usage: python3 src_sword_sheet.py -> review/rider_v2/src_sword_sheet.png"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

N = Path(__file__).resolve().parent.parent
S = np.load(N / 'work' / 'src_sword.npz')
D = np.load(N / 'work' / 'rig_dump_v4.npz')
names = list(S['names'])
dn = list(D['names'])
rest = D['rest']
# blade direction in our hand bone's frame (carry basis of the Sword socket included)
Rh = rest[dn.index('B_R_Hand')][:3, :3]
Rs = rest[dn.index('Sword')][:3, :3] @ D['carry'][dn.index('Sword')][:3, :3]
blade_h = Rh.T @ Rs @ np.array([0, 1.0, 0])
LINKS = [('B_Pelvis', 'B_Spine'), ('B_Spine', 'B_Spine1'), ('B_Spine1', 'B_Spine2'), ('B_Spine2', 'B_Neck'),
         ('B_Neck', 'B_Head')] + [(f'B_{s}_{a}', f'B_{s}_{b}') for s in 'LR' for a, b in
                                  (('Clavicle', 'UpperArm'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'),
                                   ('Hand', 'Finger2'), ('Thigh', 'Calf'), ('Calf', 'Foot'))] + \
    [('B_Spine2', 'B_L_Clavicle'), ('B_Spine2', 'B_R_Clavicle'), ('B_Pelvis', 'B_L_Thigh'), ('B_Pelvis', 'B_R_Thigh')]
clips = sorted(k[2:] for k in S.files if k.startswith('R_'))
out = N / 'review' / 'rider_v2'
out.mkdir(parents=True, exist_ok=True)
SC = 60.0
TW, TH = 7 * 1.6 * SC + 40, 3.2 * SC
img = Image.new('RGB', (int(2 * TW), int(TH * len(clips))), (30, 30, 30))
dr = ImageDraw.Draw(img)
L = 0.9
for r, c in enumerate(clips):
    R, H = S['R_' + c], S['H_' + c]
    nf = len(R)
    ih, ihd = names.index('B_R_Hand'), names.index('B_Head')
    tips = np.array([H[f, ih] + R[f, ih] @ blade_h * L for f in range(nf)])
    sp = np.linalg.norm(np.diff(tips, axis=0), axis=1)
    blow = int(sp.argmax())
    print(c, 'tip over head max', round(float((tips[:, 2] - H[:, ihd, 2]).max()), 2), 'blow frame', blow,
          f'({blow / 30:.2f} s)', 'tip end', np.round(tips[-1] - H[-1, names.index('B_Pelvis')], 2).tolist(),
          'tip at blow', np.round(tips[blow] - H[blow, names.index('B_Pelvis')], 2).tolist())
    for k, (i0, i1) in enumerate(((0, 2), (1, 2))):
        ox, oy = k * TW + 30, r * TH + TH * 0.75
        frames = np.linspace(0, nf - 1, 7).astype(int)
        pt = lambda p, off: (ox + (p[i0] + off) * SC, oy - p[i1] * SC)  # noqa: E731
        for j, f in enumerate(frames):
            off = j * 1.6
            col = (int(80 + 25 * j), int(200 - 15 * j), 255)
            for a_, b_ in LINKS:
                if a_ in names and b_ in names:
                    dr.line([pt(H[f, names.index(a_)], off), pt(H[f, names.index(b_)], off)], fill=col, width=2)
            dr.line([pt(H[f, ih], off), pt(tips[f], off)], fill=(255, 60, 60), width=3)
            dr.text(pt(np.array([0, 0, -0.15]) if True else 0, off), f'f{f}', fill=(255, 255, 0))
        dr.text((ox, r * TH + 4), f'{c} {"front" if k == 0 else "right side"} blow f{blow}', fill=(255, 255, 0))
img.save(out / 'src_sword_sheet.png')
print(out / 'src_sword_sheet.png')
