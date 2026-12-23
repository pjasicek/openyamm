"""back.py in.npz out.png az/el/x/y/z/size ... : back faces in red, as the game would leave them out"""
from geo import *
import sys
M = Mesh.load(P / f'work/{sys.argv[1]}.npz'); v, f, c = M.tris(); n = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); o = []
for a in sys.argv[3:]:
    az, el, x, y, z, s = map(float, a.split('/')); q, e = math.radians(az), math.radians(el); D_ = np.array([-math.sin(q) * math.cos(e), math.cos(q) * math.cos(e), -math.sin(e)]); k = c.copy(); k[n @ D_ > 0] = (1, 0, 0); o.append(view(v, f, k, az, el, (x, y, z), s, 620))
sheet(o, min(4, len(o)), sys.argv[2])
