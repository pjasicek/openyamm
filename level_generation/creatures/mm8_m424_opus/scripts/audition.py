"""Stick-figure film strips of donor clips (front above, his left side below; grey: path of a dagger tip held along the hand's own y axis):
audition.py <out.png> <frames> <rig/clip> ..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; d = np.load(P / 'work/donor.npz'); N = [str(x) for x in d['names']]; ix = lambda n: N.index('Bip01 ' + n); out, nf, clips = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
B = [('Spine', 'Spine2', 'black'), ('Spine2', 'Head', 'black')] + [(f'{s} {a}', f'{s} {b}', c) for s, c in (('L', 'blue'), ('R', 'red')) for a, b in (('Clavicle', 'UpperArm'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf'), ('Calf', 'Foot'), ('Foot', 'Toe0'))]
S = 190; im = Image.new('RGB', (S * nf, 2 * S * len(clips)), 'white'); dr = ImageDraw.Draw(im)
for i, c in enumerate(clips):
    p, R, t = d[c + '|p'], d[c + '|R'], d[c + '|t']; z0 = p[0, :, 2].min(); k = 1.60 / (p[0, ix('Head'), 2] - z0); p = (p - p[0, 0] * [1, 1, 0] - [0, 0, z0]) * k; h = p[:, ix('R Hand')]; H = R[:, ix('R Hand')]; tip = h + H[:, :, 1] * .36 - H[:, :, 0] * .07; v = np.r_[0, np.linalg.norm(np.diff(tip, axis=0), axis=1)] * 30
    print(c, len(t), 'frames; fastest tip', round(t[v.argmax()], 2), 's', round(v.max(), 1), 'm/s at', tip[v.argmax()].round(2))
    for j, f in enumerate(np.linspace(0, len(t) - 1, nf).round().astype(int)):
        for r, (a, sg) in enumerate(((0, 1), (1, 1))):
            q = lambda x: (S * j + S / 2 + sg * x[a] * S / 2.3, (2 * i + r + 1) * S - 8 - x[2] * S / 2.3); dr.line([q(x) for x in tip], fill=(170, 170, 170)); X = p[f]
            for u, w, col in B: dr.line([q(X[ix(u)]), q(X[ix(w)])], fill=col, width=3)
            dr.line([q(h[f]), q(tip[f])], fill='green', width=4); e = q(X[ix('Head')] + [0, 0, .08]); dr.ellipse([e[0] - 9, e[1] - 11, e[0] + 9, e[1] + 11], fill='black')
        dr.text((S * j + 4, 2 * i * S + 3), (c.split('/', 1)[1] + ' ' if j == 0 else '') + f'{t[f]:.2f}', fill='black')
    dr.line([(0, 2 * (i + 1) * S), (S * nf, 2 * (i + 1) * S)], fill=(200, 200, 200))
im.save(out)
