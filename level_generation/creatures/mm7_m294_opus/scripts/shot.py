"""big pictures of a clip frame: shot.py out.png clip frame size z view[,view] [parts,parts]   back faces magenta"""
import sys
from PIL import Image
from geo import *
import rt
o, c, f, S, z, vs = sys.argv[1:7]; r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); f = int(f); R, p = (d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1]) if c != 'rest' else (None, None); X = r.V if c == 'rest' else r.skin(R, p)[0]
pn = np.array([str(x).split('.')[0] for x in r.g['parts']])[r.g['part']][r.g['f'][:, 0]]; sel = np.ones(len(pn), bool) if len(sys.argv) < 8 else np.isin(pn, sys.argv[7].split(',')); at = [0, 0, float(z)] if c == 'rest' else [p[0, 0, 0], p[0, 0, 1], float(z)]
C = {'Tunic': (.42, .15, .42), 'Capelet': (.55, .56, .60), 'Cape': (.38, .42, .46), 'Hair': (.85, .85, .88), 'Locks': (.95, .8, .6), 'Leggings': (.25, .25, .28), 'Boot': (.34, .30, .30)}; col = np.array([C.get(q, (.75, .66, .6)) for q in pn])
Image.fromarray((np.clip(np.concatenate([view(X, r.g['f'][sel], col[sel], *(map(float, v.split(':'))), at, float(S), 1000, cull=True) for v in vs.split(',')], 1), 0, 1) * 255).astype('u1')).save(o)
