"""How far hand and forearm stand behind the inner side of the buckler, in all clips: along its axis, so that a hand that is right through the 12 mm shell shows its true depth. hand_shield.py: the state as it is, then the depth for a shield moved dy up the arm and dz off it."""
from anim import *
from geo import Mesh, tri
B = Mesh.load(P / 'work/buckler.npz').p; V, F_ = [], []; o = 0
for k in B:
    if not k.startswith('Strap'): V.append(B[k][0]); F_.append(tri(B[k][1]) + o); o += len(B[k][0])
T = Tree(np.vstack(V), np.vstack(F_)); d = np.load(P / 'work/clips.npz'); j = ix['Buckler']; vi = np.nonzero(r.W[:, [i for i, n in enumerate(NM) if n.startswith(('B_L_Hand', 'B_L_Finger', 'B_L_Fore'))]].sum(1) > .6)[0]; Y = {}
for c in ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death'): R, p = d[c + '|R'], d[c + '|p']; Y[c] = np.einsum('nva,nab->nvb', r.skin(R, p)[:, vi] - p[:, j][:, None], R[:, j])[::1 if len(R) < 50 else 5]
def depth(q, dy=0., dz=0.):
    q = q.reshape(-1, 3) - [0, dy, dz]; t, _, _ = T.ray(q * [1, 1, 0] - [0, 0, .5], (0, 0, 1.), 1.); return np.where(np.isfinite(t), q[:, 2] - (np.nan_to_num(t) - .5), -9)      # + : beyond the inner side
if __name__ == '__main__':
    for c, q in Y.items(): a = depth(q); i = a.argmax(); print(f'{c:9s} beyond the inner side by at most {1e3 * a[i]:6.1f} mm, frame {i // len(vi)}, {NM[r.W[vi[i % len(vi)]].argmax()]}, at {q.reshape(-1, 3)[i].round(3).tolist()}')
    for dy in (0, .015, .03, .045, .06): print('up the arm', dy, {c: round(1e3 * float(depth(q, dy).max()), 1) for c, q in Y.items()})
