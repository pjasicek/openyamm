"""jaw_gate.py [clips]: least distance of the jaw and throat (the skin of the jaw that the new face moved, z 1.69 to 1.80, y < -.18) to the mantle in every frame, before (work/bak_ready_face1/frozen/rig.npz, or OLD=) and now (work/frozen/rig.npz), without and with the turn of the head at its limits. mm, and the edges of one that pass through the other."""
import sys, os
sys.path.insert(0, __import__('pathlib').Path(__file__).resolve().parent.as_posix())
from look_sweep import *
def load(p): z = np.load(p); pt = np.array([str(x) for x in z['parts']])[z['part']]; return z['v'].astype(float), z['f'].astype(int), z['w'].astype(float), np.array([x.split('.')[0] for x in pt])
A = {'before': load(P / os.environ.get('OLD', 'work/bak_ready_face1/frozen/rig.npz')), 'now': load(P / os.environ.get('NEW', 'work/frozen/rig.npz'))}; Z0, C0 = r.Bp, r.BR
def skin(V, W, R, p): M = R @ C0.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', M, Z0); return np.einsum('vj,vja->va', W, np.einsum('jab,vb->vja', M, V) + t)
def cross(X, fa, fb):
    e = np.unique(np.sort(np.concatenate([fa[:, [0, 1]], fa[:, [1, 2]], fa[:, [2, 0]]]), 1), axis=0); o = X[e[:, 0]]; v = X[e[:, 1]] - o; l = np.linalg.norm(v, axis=1); k = l > 1e-6; t = Tree(X, fb).ray(o[k], v[k] / l[k, None], 1.)[0]; return e[k][np.nan_to_num(t, nan=9) < l[k]]
def one(a):
    c, f = a; o = []
    for y, t in ((0, 0), (25, 0), (-25, 0), (25, 10), (-25, 10), (0, -4), (25, -4), (-25, -4)) if c != 'Death' and c != 'Dead' else ((0, 0),):
        R, p = look(d[c + '|R'][f], d[c + '|p'][f], y, t, 1)
        for k, (V, F_, W, B) in A.items():
            X = skin(V, W, R, p); fh = F_[np.isin(B[F_[:, 0]], ('Head',)) & (V[F_][:, :, 2].mean(1) < 1.80) & (V[F_][:, :, 2].mean(1) > 1.69) & (V[F_][:, :, 1].mean(1) < -.18)]; vh = np.unique(np.r_[fh.ravel()]); fm = F_[B[F_[:, 0]] == 'Mantle']; vm = np.unique(fm); T1, T2 = Tree(X, fm), Tree(X, fh); d1, i1, n1, _, nn1 = T1.near(X[vh], .3); d2, i2, n2, _, nn2 = T2.near(X[vm], .3); s2 = np.array([len(cross(X, fh, fm)) + len(cross(X, fm, fh))]); j = d1.argmin(); q = d2.argmin(); o.append((c, f, y, t, k, min(d1.min(), d2.min()) * 1e3, s2[0], vh[j], V[vh[j]].round(3).tolist(), d1.min() * 1e3, vm[q], V[vm[q]].round(3).tolist()))
    return o
if __name__ == '__main__':
    N = sys.argv[1:] or ['Attack', 'Hit', 'Death', 'Dead', 'Standing', 'Walk2', 'Jog', 'Sprint', 'Fidget']
    with mp.get_context('fork').Pool(6) as pool: res = [x for y in pool.map(one, [(c, f) for c in N for f in range(0, len(d[c + '|R']), 1 if c in ('Attack', 'Hit', 'Death') else 4)], 1) for x in y]
    for c in N:
        for turned_ in (False, True):
            for k in A:
                q = [x for x in res if x[0] == c and x[4] == k and ((x[2], x[3]) != (0, 0)) == turned_]
                if q: m = min(q, key=lambda x: x[5]); g = max(q, key=lambda x: x[6]); print(f'{c:9s} {"turned" if turned_ else "clip  "} {k:6s} least {m[5]:6.1f} mm frame {m[1]} yaw {m[2]} pitch {m[3]}; edges through at most {g[6]} (frame {g[1]}), frames with any {len({x[1] for x in q if x[6]})}; head point {m[7]} {m[8]} {m[9]:.1f}, mantle point {m[10]} {m[11]}')
