"""Quick posed close pictures of the game mesh from export/, back faces left out as in the game. pv.py out.png <clip>:<frame>:<part or joint>:<dx,dy,dz>:<width mm> ... [cols=4] [h=560] [state=old glb folder unused]
direction = towards the camera in world axes; 'chest' prefix on the direction takes the axes of the chest."""
import os, sys; os.environ['CULL'] = '1'; A_ = sys.argv[1:]; sys.argv = ['x']
from play import *
import shot
from parts import cl, name as jn, lab
import parts as pp
kv = dict(a.split('=') for a in A_ if '=' in a); jobs = [a for a in A_[1:] if '=' not in a]; shot.COL.update({k: tuple(np.array(list(bytes.fromhex(c))) / 255 ** 1 * 0 + (np.array(list(bytes.fromhex(c))) / 255) ** 2.2) for k, c in pp.colors.items()}); mats = np.r_[cl, pp.bc]; cache, out = {}, []
for j in jobs:
    c, f, at, d, w = j.split(':'); M = cache.setdefault(c, matrices(c)); m = M[int(f)]; p = scene(m) / 1000; chest = d.startswith('chest'); d = np.array(eval('(' + d.replace('chest', '') + ')'), float); d = m[ids.index(jn('Spine2')), :3, :3] @ d if chest else d
    ce = m[ids.index(jn(at)), :3, 3] / 1000 if jn(at) in ids else np.array(eval('(' + at + ')'), float); up = (0, 0, 1) if abs(d[2]) / np.linalg.norm(d) < .95 else (0, 1, 0)
    a = shot.small(shot.view([(p, allfaces, mats)], d, up=up, center=ce, wide=float(w) / 1000, h=2 * int(kv.get('h', 560)), ao=8)); out.append(a)
n = int(kv.get('cols', 4)); shot.save(shot.vcat([shot.hcat(out[i:i + n]) for i in range(0, len(out), n)]), A_[0])
