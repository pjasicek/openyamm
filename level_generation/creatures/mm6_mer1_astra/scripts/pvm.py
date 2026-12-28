"""Like pv.py, for a matrix file that is not exported yet: pvm.py <M.npy> out.png <frame>:<joint>:<dir>:<width> ..."""
import sys, os; os.environ['CULL'] = '1'; A_ = sys.argv[1:]; sys.argv = ['x']
from play import *; import shot; from parts import cl, name as jn, names, pos, skin; import parts as pp
shot.COL.update({k: tuple((np.array(list(bytes.fromhex(c))) / 255) ** 2.2) for k, c in pp.colors.items()}); mats = np.r_[cl, pp.bc]; MM_ = np.load(A_[0]); BP = np.array(list(pos.values())); out = []; kv = dict(a.split('=') for a in A_ if '=' in a)
for j in [a for a in A_[2:] if '=' not in a]:
    f, at, d, w = j.split(':'); m = MM_[int(f)]; h = m.copy(); h[:, :3, 3] -= np.einsum('iab,ib->ia', h[:, :3, :3], BP); c = m[names.index('Club')]; p = np.r_[skin(h), pp.B @ c[:3, :3].T + c[:3, 3]] / 1000; d = np.array(eval('(' + d + ')'), float); ce = m[names.index(at), :3, 3] / 1000 if at in names else np.array(eval('(' + at + ')'), float)
    out.append(shot.small(shot.view([(p, allfaces, mats)], d, up=(0, 0, 1) if abs(d[2]) / np.linalg.norm(d) < .95 else (0, 1, 0), center=ce, wide=float(w) / 1000, h=2 * int(kv.get('h', 420)), ao=5)))
n = int(kv.get('cols', 6)); shot.save(shot.vcat([shot.hcat(out[i:i + n]) for i in range(0, len(out), n)]), A_[1])
