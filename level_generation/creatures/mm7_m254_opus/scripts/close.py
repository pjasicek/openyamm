"""Close pictures of joints or gear in the clips: close.py out.png [h=520] [per=5] clip:frame:view:joint:wide[:dz] ..."""
import sys
from boards import *
kv = dict(a.split('=') for a in sys.argv[2:] if '=' in a); H = int(kv.get('h', 520)); per = int(kv.get('per', 5)); nm = [str(x) for x in g['names']]
def one(a):
    n, f, d, j, w, *z = a.split(':'); f = int(f); v = at(n, f); q = c[n + '|p'][f][nm.index('B_' + j)] + [0, 0, float(z[0]) if z else 0]; return label(draw_(v, d, H, center=q, wide=float(w), ao=6), a)
with ThreadPoolExecutor(4) as ex: im = list(ex.map(one, [a for a in sys.argv[2:] if '=' not in a]))
table([im[i:i + per] for i in range(0, len(im), per)], '../../' + str(Path(sys.argv[1]).resolve().relative_to(P)))
