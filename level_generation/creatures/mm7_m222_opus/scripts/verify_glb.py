"""verify_glb.py <glb>: skins every level of the exported file as the engine does and compares it with work/frozen (vertices by place and weights; the scimitar's joint against film.sword_frame); clip seconds, numbers, weights, triangles."""
import sys
from skin import *
from export import NAME, P, C, spear_frame
import numpy as np
from scipy.spatial import cKDTree
d, B = load(sys.argv[1]); g = np.load(P / 'work/frozen/rig.npz'); c = dict(np.load(P / 'work/frozen/clips.npz')); H = g['head']; V, W = g['V'], g['W']; bad = 0; A = lambda i: acc(d, B, i)
for i, a in enumerate(d['accessors']): assert a['componentType'] != 5126 or np.isfinite(A(i)).all(), i
for m in d['meshes']:
    n = 0
    for p in m['primitives']:
        a = p['attributes']; w = A(a['WEIGHTS_0']); assert abs(w.sum(1) - 1).max() < 1e-4 and w.min() >= 0; n += d['accessors'][p['indices']]['count'] // 3; assert 'NORMAL' not in a or abs(np.linalg.norm(A(a['NORMAL']), axis=1) - 1).max() < 1e-3
    print(f"{m['name']:18s} {n:6d} triangles {len(m['primitives'])} primitives")
m0 = d['meshes'][0]; tree = cKDTree(V); per = []
for p in m0['primitives']:
    v = A(p['attributes']['POSITION']).astype(float) @ C; J = A(p['attributes']['JOINTS_0']).astype(int); w = A(p['attributes']['WEIGHTS_0']); full = np.zeros((len(v), W.shape[1] + 1)); np.add.at(full, (np.arange(len(v))[:, None], J), w); dd, nn = tree.query(v, k=6); per.append(nn[np.arange(len(v)), (np.abs(W[nn] - full[:, None, :-1]).sum(2) + 1e4 * dd).argmin(1)])
names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
for k, nm in NAME.items():
    an = next(a for a in d['animations'] if a['name'] == nm); t = c[k + '|t']; e = s_ = 0
    for f in np.unique(np.r_[np.arange(0, len(t), 5), len(t) - 1]):
        Q = pose(d, B, nm, t[f]); R, X = c[k + '|R'][f], c[k + '|p'][f]; T = X - np.einsum('jab,jb->ja', R, H)
        for (x, *_), ix in zip(posed(d, B, m0, Q), per): y = np.einsum('vj,vja->va', W[ix], np.einsum('jab,vb->vja', R, V[ix]) + T); e = max(e, np.abs(x @ C - y).max())
        o, M = spear_frame(c, k, f); q = Q[names.index('Sword')]; hd = H[names.index('B_R_Hand')]; s_ = max(s_, np.abs(((q[:3, :3] @ (hd @ C.T)) + q[:3, 3]) @ C - o).max(), np.abs(C.T @ q[:3, :3] @ C - M).max() * .9)
    sec = max(float(A(s['input'])[-1, 0]) for s in an['samplers']); ok = e < .002 and s_ < .002 and abs(sec - t[-1]) < 1e-3; bad += not ok; print(f'{nm:9s} {len(t)} frames, {sec:.3f} s of {t[-1]:.3f}, worst vertex {e * 1000:.3f} mm, sword {s_ * 1000:.3f} mm', 'ok' if ok else 'FAIL')
print('VERIFY', 'FAIL' if bad else 'ok'); sys.exit(bad > 0)
