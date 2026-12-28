"""Step 3: one welded fine skin: the cage subdivided twice, both feet (foot.py) cut in at the shin. work/skin0.npz: v, f (triangles), W (MakeHuman weights), ts (metres along the tail, -1 elsewhere), part (0 body, 1 left foot, 2 right foot)"""
from foot import *
from limb import clip, border
def zip_loops(v, a, b):
    """triangles between two closed loops that run the same way round"""
    a, b = np.asarray(a), np.asarray(b); k = np.linalg.norm(v[b] - v[a[0]], axis=1).argmin(); b = np.r_[b[k:], b[:k]]; i = j = 0; o = []; na, nb = len(a), len(b)
    while i < na or j < nb:
        p, q = a[i % na], b[j % nb]; p2, q2 = a[(i + 1) % na], b[(j + 1) % nb]
        if j >= nb or (i < na and np.linalg.norm(v[p2] - v[q]) <= np.linalg.norm(v[q2] - v[p])): o.append((p, p2, q)); i += 1
        else: o.append((p, q2, q)); j += 1
    return np.array(o, 'i4')
if __name__ == '__main__':
    m = Mesh.load(P / 'work/cage.npz'); c, f, col = m.p['Body']; r = np.load(P / 'work/cage_w.npz'); bn = [str(x) for x in r['bn']]; J = dict(zip(bn, r['J'])); at = np.c_[r['W'], r['ts']]; v, f, at = cc(c, f, 2, at); t = tri(np.asarray(f)); cut = FT['cut']; print('subdivided', len(v), len(t))
    fv, ff = build(Tree(v, t), J); ff = tri(ff); fv = smooth(fv, edges(ff), 6, .5); legs = np.abs(v[:, 0]) > .04; d = np.where((v[:, 2] < .4) & (at[:, -1] < 0), v[:, 2] - cut, 1.); v, t, at = clip(v, t, d, at); fv, ff = clip(fv, ff, cut - fv[:, 2])
    V, F, A, part = [v], [t], [at], [np.zeros(len(v))]; o = len(v); bl = [np.array(l) for l in border(t) if len(l) > 20 and abs(v[l][:, 2] - cut).max() < .002]
    for sx, tag in ((1, 1), (-1, 2)):
        w = fv * [sx, 1, 1]; g = ff if sx > 0 else ff[:, ::-1]; l = max(border(g), key=len); assert abs(w[l][:, 2] - cut).max() < .002; V.append(w); F.append(g + o); A.append(np.zeros((len(w), at.shape[1]))); part.append(np.full(len(w), tag)); vv = np.vstack(V); a = next(q for q in bl if np.sign(v[q][:, 0].mean()) == sx); b = np.array(l)[::-1] + o; z = zip_loops(vv, a, b); de = {(int(q[i]), int(q[(i + 1) % 3])) for q in z for i in range(3)}; F.append(z[:, ::-1] if (int(a[0]), int(a[1])) in de else z); o += len(w)
    V, F, A, part = np.vstack(V), np.vstack(F), np.vstack(A), np.concatenate(part); A[part > 0, -1] = -1; E = edges(F); mk = np.exp(-((V[:, 2] - cut) / .022) ** 2) * (A[:, -1] < 0); V = smooth(V, E, 40, .5, mk); be = border(F); print('skin', len(V), len(F), 'open borders', [(len(l), V[l].mean(0).round(3).tolist()) for l in be][:6])
    np.savez(P / 'work/skin0.npz', v=V, f=F, W=A[:, :-1].astype('f4'), ts=A[:, -1], part=part, bn=r['bn'], J=r['J'], JT=r['JT'])
