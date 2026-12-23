"""Stick figures of donor clips: donor_sheet.py out.png RIG:clip[:n] ...  Rows per clip: front, from her right, from above. Red = blade (hand y), blue = knuckle side (-hand x), thick right arm."""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; out = sys.argv[1]; specs = [s.split(':') for s in sys.argv[2:]]; N = 12
SC = 95; W, RH = 2400, 250; im = Image.new('RGB', (W, 3 * RH * len(specs)), 'white'); D = ImageDraw.Draw(im)
B = [('Pelvis', 'Spine1'), ('Spine1', 'Neck'), ('Neck', 'Head')] + [(f'{s} {a}', f'{s} {b}') for s in 'LR' for a, b in (('Clavicle', 'UpperArm'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf'), ('Calf', 'Foot'), ('Foot', 'Toe0'))]
for k, s in enumerate(specs):
    d = np.load(P / f'work/donor_{s[0]}.npz'); nm = [str(x) for x in d['names']]; R, p = d[s[1] + '|R'], d[s[1] + '|p']; n = int(s[2]) if len(s) > 2 else N; F = np.unique(np.linspace(0, len(R) - 1, n).round().astype(int)); H = p[0][nm.index('Bip01 Head')][2] * 1.2; j = lambda x: nm.index('Bip01 ' + x); h = j('R Hand'); tip = p[:, h] + R[:, h][:, :, 1] * .35
    v = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30
    sc = SC * 1.75 / H * 1.25
    for r, pr in enumerate((lambda q: (q[..., 0], q[..., 2]), lambda q: (-q[..., 1], q[..., 2]), lambda q: (q[..., 0], q[..., 1] + .8))):
        y0 = (3 * k + r) * RH + RH - 22; st = W / (len(F) + 1.6)
        def seg(q, o, c, w): X, Y = pr(np.asarray(q)); D.line([(st * (o + .6) + a * sc, y0 - b * sc) for a, b in zip(X, Y)], fill=c, width=w)
        for i, f in enumerate(F):
            for x, y in B: seg([p[f, j(x)], p[f, j(y)]], i, 'green' if x[0] == 'R' else 'gray' if x[0] == 'L' else 'black', 4 if x[0] == 'R' else 2)
            seg([p[f, h], p[f, h] + R[f, h][:, 1] * .35], i, 'red', 3); seg([p[f, h], p[f, h] - R[f, h][:, 0] * .15], i, 'blue', 3)
            if r == 0: D.text((st * (i + .3), y0 + 6), f'{f}  {v[min(f, len(v) - 1)]:.1f} m/s', fill='black')
        o = len(F) + .2; seg(tip, o, 'red', 1); X, Y = pr(tip)
        for m_, (a, c) in enumerate(zip(X, Y)): x_, y_ = st * (o + .6) + a * sc, y0 - c * sc; q = 6 if m_ == v.argmax() else 2; D.ellipse((x_ - q, y_ - q, x_ + q, y_ + q), fill='black' if q == 6 else 'red')
        if r == 0: D.text((4, y0 - RH + 26), f'{s[0]} {s[1]}  {(len(R) - 1) / 30:.2f} s, fastest frame {v.argmax()}', fill='black')
im.save(out)
