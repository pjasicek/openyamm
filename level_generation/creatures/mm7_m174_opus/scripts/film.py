"""Film strips without Blender. film.py <out.png> "clip:view[@part]:count|f1,f2,..[:size[:look]]" ... ; view: front, tq, left (his left side), right, back, btq, top or az/el; @L / @R follows that hand, @H the head, @B the body.
One row per argument. Options res=240 cols=.. gain=1.6 (brighter than the true colours, black cloth shows its folds)."""
import sys; import numpy as np; import fast; from pose import Fig; from PIL import Image, ImageDraw
import os; G = Fig(os.environ.get('RIG', 'rig'), os.environ.get('CLIPS', 'clips')); A = {'front': (0, 0), 'tq': (-40, 0), 'tqr': (40, 0), 'left': (90, 0), 'right': (-90, 0), 'back': (180, 0), 'btq': (140, 0), 'btr': (-140, 0), 'top': (0, 80), 'low': (0, -25), 'high': (30, 40)}
opt = dict(a.split('=') for a in sys.argv[2:] if '=' in a); rows = []; R = int(opt.get('res', 240)); gain = float(opt.get('gain', 2.2))
for a in [x for x in sys.argv[2:] if '=' not in x]:
    q = a.split(':'); c = q[0]; v, _, fo = q[1].partition('@'); az, el = A[v] if v in A else map(float, v.split('/')); n = G.n(c); k = q[2] if len(q) > 2 else '8'
    fr = [int(x) for x in k.split(',')] if ',' in k or k.startswith('f') and not k[1:].isdigit() else ([int(k[1:])] if k.startswith('f') else list(np.unique(np.linspace(0, n - 1, int(k)).round().astype(int)))); size = float(q[3]) if len(q) > 3 and q[3] else {'': 2.1, 'L': .34, 'R': .34, 'H': .42, 'B': 1.1, 'F': .75, 'S': 1.5}[fo]; look = float(q[4]) if len(q) > 4 else None; row = []
    for f in fr:
        X, F, col, _ = G.at(c, f, look); p = G.turned(c, f, look)[1]; at = {'': [0, -.05, .92], 'L': p[G.ix['B_L_Hand']] * .3 + p[G.ix['B_L_Finger31']] * .7, 'R': p[G.ix['B_R_Hand']] * .3 + p[G.ix['B_R_Finger31']] * .7, 'H': p[G.ix['B_Head']] + [0, -.02, .06], 'B': p[G.ix['B_Chest']] + [0, 0, .15], 'F': [0, 0, .25], 'FL': (p[G.ix['B_L_Foot']] + p[G.ix['B_R_Foot']]) / 2, 'E': p[G.ix['B_L_Forearm']], 'S': p[G.ix['B_Spine']]}[fo]; at = np.array(at, float)
        im = Image.fromarray((fast.draw(X, F, 1 - (1 - col) ** gain if gain != 1 else col, az, el, at, size, R) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'{c} {v}{"@" + fo if fo else ""} f{f} {f / 30:.2f}s', fill=(255, 255, 255)); row.append(np.asarray(im) / 255)
    rows.append(row)
fast.save(rows, sys.argv[1])
