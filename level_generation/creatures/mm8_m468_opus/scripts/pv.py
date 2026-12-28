"""The game mesh posed, any parts, any views: pv.py out.png clip frame az:el[,az:el] cx cy cz size [parts prefixes | -skip prefixes]"""
import sys, os
import rt
from rt import *
from geo import *
o, clip, fr, vw = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4].split(','); cx, cy, cz, sz = map(float, sys.argv[5:9]); sel = sys.argv[9] if len(sys.argv) > 9 else ''
r = rt.Rig('work/rig.npz'); C = np.load(P / (os.environ.get('CLIPS') or 'work/clips.npz')); R, p = C[clip + '|R'][fr:fr + 1], C[clip + '|p'][fr:fr + 1]; X = r.skin(R, p)[0]
PN = np.array([str(x) for x in r.g['parts']]); part = r.g['part'][r.g['f'][:, 0]]; nm = PN[part]; on = np.ones(len(nm), bool)
if sel: q = np.array([any(n.startswith(x) for x in sel.lstrip('-').split(',')) for n in nm]); on = ~q if sel[0] == '-' else q
f = r.g['f'][on]; col = r.g['col'][part[on]]
if os.environ.get('CLAY'): col = np.full_like(col, .6)
sheet([view(X, f, col, *map(float, w.split(':')), at=(cx, cy, cz), size=sz, res=int(os.environ.get('RES', 900)), wh=float(os.environ.get('WH', 1)), cull=bool(os.environ.get('CULL')), persp=float(os.environ.get('PERSP', 0))) for w in vw], int(os.environ.get('COLS', len(vw))), P / o)
