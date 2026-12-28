"""openings.py <out.png>: looks into every opening (skirt, vest, arm and shin wraps, helmet, rag) in the clips that open them. The inner side of a surface is magenta: in the game it is culled, so whatever is magenta here is
a hole there. Prints the magenta share of the figure per picture."""
import sys
from posed import *
from tint import colours
d = dict(np.load(P / 'work/c/M440.npz')); f = d['f']; pk = np.vstack([colours(d['mat'], .45), np.tile([.5, .46, .42], (0, 1))]); W = 520; ims = []
VIEWS = [('Skirt from below', 'Attack', 'B_Pelvis', 900, [(30, 0, -55), (30, 180, -55), (57, 40, -45), (57, -140, -45), (75, 90, -50)]), ('Skirt in the run', 'Running', 'B_Pelvis', 900, [(8, 60, -50), (20, -60, -50), (30, 150, -45), (38, 0, -60)]), ('Skirt in the fall', 'Death', 'B_Pelvis', 1000, [(40, 0, -40), (60, 180, 10), (87, 90, 60), (87, 0, 20)]),
 ('Vest from above', 'Standing', 'B_Spine2', 800, [(0, 0, 60), (0, 180, 60), (0, 90, 45), (0, -90, 45)]), ('Vest in the blow', 'Attack', 'B_Spine2', 800, [(28, 60, 45), (28, -60, -45), (57, 0, 60), (57, 180, -30), (64, 90, -40)]), ('Vest from below', 'Fidget', 'B_Spine1', 700, [(60, 0, -60), (60, 90, -50), (60, 180, -60)]),
 ('Left forearm wrap', 'Attack', 'B_L_Forearm', 420, [(28, 0, 50), (28, 90, -50), (57, 180, 50), (57, -90, -50)]), ('Right forearm wrap', 'Attack', 'B_R_Forearm', 420, [(28, 0, 50), (28, 90, -50), (57, 180, 50), (57, -90, -50)]), ('Left biceps wrap', 'Attack', 'B_L_UpperArm', 420, [(28, 0, 50), (28, 90, -50), (57, 180, -50)]), ('Right biceps wrap', 'Attack', 'B_R_UpperArm', 420, [(28, 0, 50), (28, 90, -50), (57, 180, -50)]),
 ('Shin wraps', 'Running', 'B_L_Calf', 600, [(8, 0, 60), (8, 90, 50), (26, 180, -45), (26, 0, -45)]), ('Shin wraps right', 'Running', 'B_R_Calf', 600, [(8, 0, 60), (8, 90, 50), (26, 180, -45), (26, 0, -45)]), ('Helmet from below', 'Standing', 'B_Head', 520, [(0, 0, -50), (0, 90, -40), (0, 180, -30), (0, -90, -40), (0, 0, 40)]), ('Helmet in the blow', 'Attack', 'B_Head', 520, [(57, 180, 30), (57, 90, -45), (30, 0, -50), (30, 180, 0)])]
for name, role, bone, width, L in VIEWS:
    for i, az, el in L:
        p, r = clip(role); i = min(i, len(p) - 1); v = pose(d, role, i); a, e = np.radians([az, el]); D = A([-np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); g = v[f]; away = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]) @ D < 0; c = p[i][J.index(bone)] * 1000; raw = np.where(away[:, None], [9., 0, 9.], [0., 0, 0]); on = np.where(away[:, None], [9., 0, 9.], [9., 9, 9])
        q = np.asarray(draw(v, f, az, c, width, (W, W), elev=el, cull=False, frgb=on, ss=1).convert('RGB')).astype(int); mg = (q[..., 1] < 60) & (q[..., 0] > 160); share = mg.mean() * 100; im = draw(v, f, az, c, width, (W, W), elev=el, cull=False, frgb=np.where(away[:, None], [3., 0, 3.], pk)); ImageDraw.Draw(im).text((6, 4), f'{name} {role}:{i} {az}/{el}  magenta {share:.2f} %', fill=(255, 240, 160)); ims.append(im)
        if share > .03: print(f'{name:22s} {role}:{i} az {az} el {el}: {share:.2f} %')
n = 8; s = Image.new('RGB', (W * n, W * ((len(ims) + n - 1) // n)))
for k, im in enumerate(ims): s.paste(im, (W * (k % n), W * (k // n)))
s.save(sys.argv[1]); print(len(ims), 'views')
