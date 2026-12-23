"""Clay pictures of a work/*.npz mesh: shot.py mesh out view[,view..] [at=x,y,z] [size=1.8] [res=900] [persp=0] [names=A,B] [sub=n] [cull=1]
view: front|left|right|back|tq|tql|btq or az:el"""
import sys
from geo import *
V = dict(front=(0, 0), left=(90, 0), right=(-90, 0), back=(180, 0), tq=(-35, 5), tql=(35, 5), btq=(145, 8), btql=(-145, 8), up=(0, 35), low=(0, -30))
a = sys.argv; o = dict(x.split('=', 1) for x in a[4:]); m = Mesh()
for x in a[1].split(','): m.p |= Mesh.load(P / 'work' / (x + '.npz')).p
nm = [n for n in m.p if any(n == k or (k.endswith('*') and n.startswith(k[:-1])) for k in o['names'].split(','))] if 'names' in o else list(m.p)
if 'sub' in o:
    for n in nm: v, f, c = m.p[n]; m.p[n] = (*cc(v, f, int(o['sub'])), c)
at = [float(x) for x in o.get('at', '0,0,.83').split(',')]; cells = []
for x in a[3].split(','): az, el = V[x] if x in V else map(float, x.split(':')); cells.append(m.view(az, el, at, float(o.get('size', 1.75)), int(o.get('res', 900)), names=nm, persp=float(o.get('persp', 0)), cull='cull' in o, wh=float(o.get('wh', .62))))
sheet(cells, int(o.get('cols', len(cells))), P / a[2]); print(P / a[2])
