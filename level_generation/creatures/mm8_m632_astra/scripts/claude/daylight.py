"""Can one look through him? With back faces culled as in the game, from all around: (a) gap = background inside the outline that touches shoulder pieces, (b) back = pixels where only the back of a shoulder or cuff piece stands before the background.
daylight.py shoulder|cuff|boot|nose <out.png|-> [--stop_b2] [clip:t,...]     mm2, worst of 34 directions per frame and side; pictures of everything over 150 mm2"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import numpy as np
old = '--stop_b2' in sys.argv; sys.argv = [q for q in sys.argv if q != '--stop_b2']
import pose as P_
from pose import *
from rast import view
from scipy import ndimage
from PIL import Image
if old: P_.PL = (48., 52.); F = F[N[F[:, 0]] != 'Cap']      # as it was at STOP B2: no cap, plate higher
what, out = sys.argv[1:3]; nm = N[F[:, 0]]; SET = lambda S: ('Bark', 'Sleeve', 'Yoke', 'Lining' + S, 'Cap') if what == 'shoulder' else ('Bracer' + S, 'Rim' + S) if what == 'cuff' else ('MailCuff', 'Boot' + S) if what == 'boot' else ('Skin', 'Nostril')
fr = [('Standing', 0), ('Walking', .2), ('Walk2', .4), ('Running', .1), ('Running', .45), ('Sprint', .1), ('Sprint', .35), ('Attack', .3), ('Attack', .5), ('Attack', .75), ('Attack', 1.05), ('Attack', 1.067), ('Attack', 1.15), ('Attack', 1.33), ('Hit', .1), ('Hit', .2), ('Hit', .35), ('Fidget', .8), ('Fidget', 1.68), ('Death', .3), ('Death', .5), ('Death', .8), ('Death', 1.25), ('Dead', 0)]
if len(sys.argv) > 3: fr = [(q.split(':')[0], float(q.split(':')[1])) for q in sys.argv[3].split(',')]
DIRS = [(az, 0) for az in range(0, 360, 30)] + [(az, el) for el in (-35, 35) for az in range(0, 360, 45)] + [(az, el) for el in (-65, 65) for az in (0, 90, 180)]; code = {k: i for i, k in enumerate(sorted(set(N)))}; pc = a([code[k] for k in nm]); tiles = []; top = {}
W_, Z_ = (640, 320) if what == 'shoulder' else (420, 280) if what == 'boot' else (300, 240); px = (W_ / Z_) ** 2
for clip, t in fr:
    m = pose(clip, t); v = skin_pose(m); x = np.c_[v[:, 0], -v[:, 1], v[:, 2]]; f = F[:, ::-1]; n = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); row = f'{clip:8s}{t:6.3f}'
    for S in 'LR':
        o = m[f'B_{S}_UpperArm'][:3, 3] if what == 'shoulder' else m[f'B_{S}_Wrist'][:3, 3] if what == 'cuff' else m[f'B_{S}_Calf'][:3, 3] * .4 + m[f'B_{S}_Foot'][:3, 3] * .6 if what == 'boot' else skin_pose(m)[N == 'Nostril'].mean(0) if 'Nostril' in N else m[H][:3, 3]; ids = [code[k] for k in SET(S) if k in code]; best = {'gap': (0, None), 'back': (0, None)}
        for az, el in DIRS:
            e_, z_ = np.radians(el), np.radians(az); d = a([sin(z_) * cos(e_), -cos(z_) * cos(e_), sin(e_)]); kw = dict(az=az, el=el, at=(o[0], -o[1], o[2]), size=W_, res=Z_, ss=1, buffers=True); see = n @ d > 0
            im, tr = view(x, f[see], **kw)[:2]; both = view(x, f, **kw)[1]; back = (tr < 0) & (both >= 0) & np.isin(np.where(both >= 0, pc[np.maximum(both, 0)], -1), ids); back = ndimage.binary_opening(back).sum() * px
            p = np.where(tr >= 0, pc[see][np.maximum(tr, 0)], -1); lab, _ = ndimage.label(tr < 0); gap = 0
            for i, sl in enumerate(ndimage.find_objects(lab), 1):
                if sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == Z_ or sl[1].stop == Z_: continue
                g = lab == i; e = ndimage.binary_dilation(g, iterations=2) & ~g
                if np.isin(p[e], ids).mean() > .4: gap += g.sum() * px
            for k, q in (('gap', gap), ('back', back)):
                if q > best[k][0]: best[k] = (q, (az, el), im)
        for k in best:
            q = best[k]; row += f' | {S} {k} {q[0]:5.0f} {str(q[1]):>11s}'; top[S + ' ' + k] = max(top.get(S + ' ' + k, 0), round(float(q[0])))
            if q[0] > 150: tiles.append((q[0], q[2]))
    print(row, flush=True)
print('largest mm2', top)
if tiles and out != '-':
    tiles = [q for _, q in sorted(tiles, key=lambda q: -q[0])][:18]; tiles += [np.ones_like(tiles[0])] * (-len(tiles) % 6); Image.fromarray((np.clip(np.vstack([np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]), 0, 1) * 255).astype('u1')).save(out)
