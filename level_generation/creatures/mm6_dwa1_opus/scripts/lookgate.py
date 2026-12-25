"""Head turned as the engine does it (half on the neck, half on the head) in Standing, walk, attack and fidget: beard, tail and helmet against tunic, collar, arms and axe, for a grid of yaw and pitch.
blender -b -P lookgate.py. Contacts already there without a turn are listed first."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; s = (P / 'scripts/gate.py').read_text(); sys.argv = sys.argv[:sys.argv.index('--') + 1] if '--' in sys.argv else sys.argv + ['--']; exec(s[:s.index("for k in a or sorted")])
from mathutils import Quaternion
par = g['parent'].astype(int)
def under(j, i):
    while j >= 0:
        if j == i: return True
        j = par[j]
    return False
R0, p0 = c['Standing|R'][0], c['Standing|p'][0]
for clip, f_ in (('Standing', 0), ('Walk2', 5), ('Walk2', 17), ('Attack', 12), ('Attack', 20), ('Fidget', 42)):
  R0, p0 = c[clip + '|R'][f_], c[clip + '|p'][f_]
  for yaw in (0, 12, 25, -12, -25):
    for pit in (-12, -6, 0, 2, 6, 12):      # + is down; proposed limits -6 and +2
        if abs(yaw) == 12 and clip != 'Standing': continue
        R, p = R0.copy(), p0.copy(); q = Quaternion((0, 0, 1), math.radians(yaw)) @ Quaternion((1, 0, 0), math.radians(pit)); ax, an = q.to_axis_angle(); H = np.array(Quaternion(ax, an / 2).to_matrix())
        for b_ in ('B_Neck', 'B_Head'):
            i = ix[b_]; k = [j for j in range(len(N)) if under(j, i)]; o = p[i].copy(); p[k] = (p[k] - o) @ H.T + o; R[k] = H @ R[k]
        A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; C = cv @ R[sw].T + p[sw]; r = test(X, C); print(f'LOOK {clip} {f_} yaw {yaw:4d} pitch {pit:4d}', {n: (round(float(v[1])), v[2]) for n, v in r.items() if n in ('beard', 'tail', 'nape', 'helmet', 'axe', 'collar', 'hand R', 'hand L') and v[1] > 1})
