"""sword_far.py: the shapes of the sword's far levels (work/reduce/ssword<1|2|3>.npz) with qem3.py: outline and tip first. Its charts and textures come from uv.py and bake.py like the body's; sword_assemble.py puts them into one GLB."""
import sys, json, re, collections; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H)); import qem3
D = json.loads((H / 'levels.json').read_text()); q = np.load(P / 'work/frozen/geo_Sword.npz'); V = q['v'].astype(float); F = q['f'].astype(int); LB = q['part'].astype(str); un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
def normals(x, t, lab, ang):
    fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); u = un(fn); key = np.unique(np.c_[np.unique(x[t.ravel()].round(6), axis=0, return_inverse=True)[1].ravel(), np.unique(lab, return_inverse=True)[1].repeat(3)], axis=0, return_inverse=True)[1].reshape(-1, 3); n = np.zeros((len(t), 3, 3))
    for i in range(len(t)):
        for j in range(3): k = (key == key[i, j]).any(1); k &= u @ u[i] >= np.cos(np.radians(ang.get(lab[i], 50))); n[i, j] = un(fn[k].sum(0))
    return n
for l in '123':
    c = D['sword' + l]; names = sorted(set(LB)); lab = np.array([names.index(x) for x in LB]); _, first, inv = np.unique(np.c_[lab.repeat(3), (V[F.ravel()] * 2e5).round().astype(int)], axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3); vi = F.ravel()[first]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); SK = np.tile(np.eye(4)[:3][None, None], (3, 1, 1, 1))
    M = qem3.Mesh(V[vi], f[ok], lab[ok], np.ones((len(vi), 1)), SK, np.array([c['weight'].get(n, 1.) for n in names]) ** 2, np.array([c['least'].get(n, 4) for n in names])); n0 = M.n; M.run(c['target']); x, t, lb, w = M.result(); lb = np.array(names)[lb].astype('U20'); n = normals(x, t, lb, c.get('angle', {})); np.savez(P / f'work/reduce/ssword{l}.npz', v=x, f=t, lab=lb, w=w, n=n, twin=np.zeros(len(t), bool)); print('sword', l, n0, '->', len(t), dict(collections.Counter(lb.tolist())), 'length kept mm', (np.ptp(x, 0) * 1e3).round(1), 'of', (np.ptp(V, 0) * 1e3).round(1))
