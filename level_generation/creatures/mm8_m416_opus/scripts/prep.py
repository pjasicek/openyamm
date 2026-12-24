"""Step 3d: work/final.npz from rig.npz, bake_in.npz and the frozen layouts: vertices, faces, parts, weights, shading normals; the quiver's bolts get their places in the quiver's atlas (all feathers share one tile, all shafts another)."""
from geo import *
g = np.load(P / 'work/rig.npz'); b = np.load(P / 'work/bake_in.npz'); PN = [str(x) for x in g['parts']]; v, f, pt, B = g['v'], g['f'], g['part'], int(g['body']); assert np.abs(b['v'] - v[:B]).max() < 1e-6, 'rig and bake input differ'
from hollow import hollow; v = hollow(v)                      # the palm under the handle of the closed fist
nrm = np.zeros_like(v); nrm[:B] = b['n']; fp = pt[f[:, 0]]
for i, n in enumerate(PN):
    k = fp == i
    if n.startswith(('Quiver', 'X.')): m = np.unique(f[k]); q = np.full(len(v), -1); q[m] = np.arange(len(m)); nrm[m] = vnorm(v[m], q[f[k]])
z = P / 'work/geo_Quiver.npz'
if z.exists():
    q = dict(np.load(z)); assert np.isin([n for n in {PN[i] for i in q['part']}], [n for n in PN if n.startswith('Quiver')]).all()
    if not (np.char.startswith(np.array(PN)[q['part']].astype('U20'), 'Quiver.Vane')).any():
        uv = q['uv'] * [.86, 1]; F, U, Q = [q['f']], [uv], [q['part']]
        for i, n in enumerate(PN):
            if not n.startswith(('Quiver.Vane', 'Quiver.Shaft')): continue
            t = f[fp == i]; m = np.unique(t); p = v[m]; k = n.startswith('Quiver.Vane')
            if k: o = np.array([[.02, .02], [.98, .10], [.98, .98], [.02, .98]] * 2); u = o * [.105, .46] + [.878, .52]                # stem edge, outer edge
            else: h = (p[:, 2] - p[:, 2].min()) / np.ptp(p[:, 2]); a = (np.arange(len(m)) % 3) / 2; u = np.c_[.885 + .09 * a, .03 + .43 * h]
            j = np.searchsorted(m, t); F.append(t); U.append(u[j]); Q.append(np.full(len(t), i))
        np.savez(z, f=np.vstack(F), uv=np.vstack(U), part=np.concatenate(Q)); print('quiver bolts placed')
np.savez(P / 'work/final.npz', v=v, f=f, part=pt, parts=np.array(PN), w=g['w'], names=g['names'], parent=g['parent'], pos=g['pos'], R=g['R'], nrm=nrm, body=B); print('FINAL', B, 'body vertices', 'normals missing', int((np.linalg.norm(nrm, axis=1) < .5).sum()))
