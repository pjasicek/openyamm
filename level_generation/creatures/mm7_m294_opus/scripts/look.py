"""look.py out.png views cz size mesh[,mesh...] [part-prefix,...] : clay picture of several work/*.npz together"""
import sys
from limb import *
from rast import *
o, vw, cz, sz = sys.argv[1], sys.argv[2].split(','), float(sys.argv[3]), float(sys.argv[4]); m = Mesh(); cx = 0.
for x in sys.argv[5].split(','): m.p |= {k: (v[0], tri(v[1]) if isinstance(v[1], np.ndarray) else tri(v[1]), v[2]) for k, v in Mesh.load(P / f'work/{x}.npz').p.items()}
if 'Skin' in m.p and 'suit' in sys.argv[5]: v, f, q = m.p['Skin']; m.p['Skin'] = (v, f[v[f].mean(1)[:, 2] > 1.44], q)
if len(sys.argv) > 6: pr = sys.argv[6].split(','); m.p = {k: q for k, q in m.p.items() if any(k.startswith(x) for x in pr)}
c = {'Boot': (.32, .31, .33), 'Leggings': (.26, .25, .27), 'Heel': (.25, .24, .26), 'Tunic.black': (.26, .25, .27), 'Cape': (.33, .32, .33), 'Capelet': (.37, .36, .37)}
for k in m.p: b = k if k in c else k.split('.')[0]; m.p[k] = (m.p[k][0], m.p[k][1], c.get(b, m.p[k][2]))
v, f, col = m.tris(); print({k: len(q[1]) for k, q in m.p.items()}); import os
sheet([view(v, f, col, *((w,) if w in VIEW else map(float, w.split(':'))), at=(float(os.environ.get('CX', 0)), float(os.environ.get('CY', 0)), cz), size=sz, res=1000, wh=float(os.environ.get('WH', .62))) for w in vw], len(vw), P / o)
