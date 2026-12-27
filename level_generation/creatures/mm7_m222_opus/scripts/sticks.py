"""Donor clips as stick figures, one row a clip: 8 moments, seen three-quarter and from his left. Blue: left arm (left leg pale blue), red: right arm (right leg pale
red). Args: key substrings. Venv python -> work/clay/sticks.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from mh import P
d = np.load(P / 'work/donor.npz'); nm = [n.replace('Bip01 ', '') for n in d['names']]; ix = {n: i for i, n in enumerate(nm)}; keys = [k[:-2] for k in d.files if k.endswith('|t') and any(a in k for a in sys.argv[1:] or [''])]
BO = [('Pelvis', 'Spine2', (220, 220, 220)), ('Spine2', 'Head', (220, 220, 220))] + [x for s, c, e in (('L', (70, 140, 255), (150, 190, 255)), ('R', (255, 80, 70), (255, 170, 160))) for x in ((f'{s} UpperArm', f'{s} Forearm', c), (f'{s} Forearm', f'{s} Hand', c), ('Spine2', f'{s} UpperArm', c), ('Pelvis', f'{s} Thigh', e), (f'{s} Thigh', f'{s} Calf', e), (f'{s} Calf', f'{s} Foot', e), (f'{s} Foot', f'{s} Toe0', e))]
W, H, n = 150, 200, 8; im = Image.new('RGB', (W * n * 2, H * len(keys)), (30, 33, 40)); g = ImageDraw.Draw(im)
for r, k in enumerate(keys):
    p = d[k + '|p']; h = d[k.split('/')[0] + '/' + k.split('/')[1] + '|bind_p']; s = 150 / np.ptp(h[:, 2]) / 1.05; lo = p[0][:, 2].min(); o = p[0][ix['Pelvis']]
    for j in range(n):
        f = round(j * (len(p) - 1) / (n - 1))
        for v, az in enumerate((35, 90)):
            a = np.radians(az); q = np.c_[(p[f] - o) @ [np.cos(a), np.sin(a), 0], p[f][:, 2] - lo] * s; X = (j + v * n) * W + W / 2; Y = r * H + H - 14
            for x, y, c in BO: g.line([X + q[ix[x]][0], Y - q[ix[x]][1], X + q[ix[y]][0], Y - q[ix[y]][1]], fill=c, width=3)
    g.text((4, r * H + 3), f"{k}  {d[k + '|t'][-1]:.2f} s", fill=(255, 255, 160))
im.save(P / 'work/clay/sticks.png'); print('PICTURE', P / 'work/clay/sticks.png', im.size)
