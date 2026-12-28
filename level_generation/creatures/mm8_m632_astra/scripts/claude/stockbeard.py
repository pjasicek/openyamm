"""How far the wood of the crossbow stands in the beard, the face or the braids: deepest beard point inside the stock (mm, + = inside) and the gap from the stock's middle line, key by key. stockbeard.py [clip] [from] [to]"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
def gap(clip, t, parts=('Beard', 'Lock', 'Strand', 'Whisker', 'Moustache')):
    m = pose(clip, t); v = skin_pose(m); k = np.array([any(n.startswith(q) for q in parts) for n in N]); g = np.linalg.inv(m['Crossbow']); tri = F[k[F].all(1)]; T_ = v[tri]
    b = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6; q = np.einsum('bk,fkc->fbc', b, T_).reshape(-1, 3); q = (np.c_[q, np.ones(len(q))] @ g.T)[:, :3]
    s = bow[np.isin(bn, ['Stock', 'Butt'])]; in_ = (q[:, 1] > s[:, 1].min()) & (q[:, 1] < s[:, 1].max()); q = q[in_]; 
    if not len(q): return -999, None
    d = np.maximum(abs(q[:, 0]) - 20, np.maximum(q[:, 2] - 20, np.interp(q[:, 1], [-213, -150, -60, 62, 411], [-40, -40, -33, -30, -20]) - q[:, 2])); i = d.argmin(); return -d[i], q[i]
if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'Attack'; lo, hi = (float(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, lengths[c]); print(sorted(set(N)) if '-n' in sys.argv else '', end='')
    for t in np.arange(np.ceil(lo * 60) / 60, hi + 1e-6, 1 / 60):
        d, q = gap(c, t)
        if d > -12: print(c, round(t, 3), 'inside %.1f mm' % d, 'at', q.round())
