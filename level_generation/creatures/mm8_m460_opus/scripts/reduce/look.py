"""look.py <out.png> <clip:frame:az:el[:zoom:x,y,z]> ... -- <level:glb> ...: a row per moment, a column per model, coloured by part, front faces only, for finding faults quickly"""
import sys; i = sys.argv.index('--'); A = sys.argv[2:i]; L = [q.split(':', 1) for q in sys.argv[i + 1:]]; OUT = sys.argv[1]; rows = []
import importlib, numpy as np; from PIL import Image; cache = {}
for l, p in L: sys.argv = ['x', p, 'levels=1' if l == '0' else f'levels={l}']; sys.modules.pop('specks', None); import specks as K; cache[l, p] = (K, K.M[int(l)], {c: K.frames(c) for c in {a.split(':')[0] for a in A}})
import fast; COL = {'Skin': (.85, .6, .45), 'Foot': (.95, .75, .3), 'Hand': (.8, .55, .4), 'Eye': (1, 1, 1), 'Hair': (.15, .15, .2), 'Skirt': (.6, .12, .1), 'SkirtIn': (.2, .3, .7), 'Top': (.5, .1, .25), 'TopIn': (.2, .5, .6), 'Collar': (.7, .2, .1), 'CollarRim': (.9, .8, .4), 'Cuff': (.9, .8, .3), 'Belt': (.5, .4, .1)}
for a in A:
    q = a.split(':'); r = []
    for l, p in L:
        K, m, fr = cache[l, p]; S = fr[q[0]][int(q[1])][1]; Y = K.skin(m, S) @ K.CV; at = np.array([float(x) for x in q[5].split(',')]) if len(q) > 5 else (Y.min(0) + Y.max(0)) / 2; r.append((np.asarray(fast.draw(Y, m[3][:, [0, 1, 2]], np.array([COL.get(k, (.9, .85, .7)) for k in m[4]]), float(q[2]), float(q[3]), at, float(q[4]) if len(q) > 4 else 2.0, 560)) * 255).astype('u1'))
    rows.append(np.concatenate(r, 1))
Image.fromarray(np.concatenate(rows, 0)).save(OUT)
