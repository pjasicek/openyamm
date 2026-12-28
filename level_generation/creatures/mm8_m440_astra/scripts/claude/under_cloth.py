"""under_cloth.py [clips]: does the body come through what it wears? Every frame of every clip, near mesh, by rays. A body sample is a fault when, going straight INTO the body from it, the OUTER face of a cover is met within 45 mm (the cover lies
under the skin there) and nothing covers the sample from outside within 60 mm. Prints per cover: frames, deepest place, area in cm2 of the worst frame."""
import sys, multiprocessing as mp
from posed import *
m = dict(np.load(P / 'work/c/M440.npz')); f = m['f']
def names():
    """names of the paint sets when they belong to this mesh, else the same names read off the pieces (a mesh that is still grey)"""
    t = P / 'work/t/mesh.npz'
    if t.exists():
        q = np.load(t); g_ = q['part'].astype(str)
        if len(g_) >= len(f) and 'v' in q and len(q['v']) >= len(m['vb']) and np.allclose(q['v'][:len(m['vb'])], m['vb'], atol=.01): return g_[:len(f)]
    g_ = m['parts'].astype(str)[f[:, 0]].astype('U24'); v = m['vb']; c = v[f].mean(1); a, b, d_ = v[f].transpose(1, 0, 2); n = np.cross(b - a, d_ - a); side = np.where(c[:, 0] > 0, '.L', '.R'); inner = np.einsum('ij,ij->i', n * [1, 0, 1], c * [1, 0, 1]) < 0
    for k, to in (('Leg', 'Leg'), ('Arm', 'Arm')):
        w = np.isin(g_, [k + 'L', k + 'R']); g_[w] = np.char.add(to, side[w])
    g_[np.isin(g_, ['Barrel', 'Nape'])] = 'Torso'
    for k in ('Shin pelt', 'Bicep pelt', 'Wrap', 'Cuff', 'Greave'): w = g_ == k; g_[w] = np.char.add(k, side[w])
    for k in ('Skirt', 'Skirt front', 'Rag'): g_[(g_ == k) & inner] = k + ' in'
    return g_
gp = names()          # names of the paint sets: there the linings ('... in') are parts of their own
OUTER = ['Skirt', 'Skirt front', 'Rag', 'Vest', 'Belt', 'Shin pelt.L', 'Shin pelt.R', 'Bicep pelt.L', 'Bicep pelt.R', 'Wrap.L', 'Wrap.R']; OVER = np.isin(gp, OUTER + ['Buckle', 'Pad', 'Cuff.L', 'Cuff.R', 'Greave.L', 'Greave.R', 'Skirt in', 'Rag in', 'Skirt front in']); COV = np.isin(gp, OUTER); BODY = np.isin(gp, ['Leg.L', 'Leg.R', 'Torso', 'Arm.L', 'Arm.R'])
def samples(sel, h):
    F, Bc, Ar = [], [], []; v = m['vb']
    for i in np.nonzero(sel)[0]:
        a, b, c = v[f[i]]; n = max(1, int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / h))); ar = np.linalg.norm(np.cross(b - a, c - a)) / 2; q = [((x + 1 / 3) / n, (y + 1 / 3) / n) for x in range(n) for y in range(n - x)]; F += [i] * len(q); Bc += [(1 - x - y, x, y) for x, y in q]; Ar += [ar / len(q)] * len(q)
    return A(F), A(Bc, 'f4'), A(Ar)
S_ = samples(BODY, 24.)
def cast(o, d, tri):
    """signed distance along the line o + t d to every triangle: smallest t > .5 and the triangle; (none: inf)"""
    a = tri[:, 0]; e1, e2 = tri[:, 1] - a, tri[:, 2] - a; bt = np.full(len(o), np.inf); bi = np.full(len(o), -1)
    for s in range(0, len(o), 1500):
        O, D = o[s:s + 1500, None], d[s:s + 1500, None]; h = np.cross(D, e2[None]); det = (h * e1).sum(-1); det = np.where(np.abs(det) < 1e-6, np.nan, det); q = O - a; u = (q * h).sum(-1) / det; g = np.cross(q, e1[None]); w = (D * g).sum(-1) / det; t = (g * e2).sum(-1) / det
        with np.errstate(invalid='ignore'): t = np.where((u >= 0) & (w >= 0) & (u + w <= 1) & (t > .5), t, np.inf)
        k = t.argmin(1); bt[s:s + 1500] = t[np.arange(len(k)), k]; bi[s:s + 1500] = k
    return bt, bi
def frame(a):
    role, i = a; v = pose(m, role, i).astype('f4'); tri = v[f]; b = (tri[S_[0]] * S_[1][..., None]).sum(1); n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); d = n[S_[0]]; ci = np.nonzero(COV)[0]; ti, k = cast(b, -d, tri[ci]); hit = (ti < 45) & ((n[ci[k]] * d).sum(1) > .3); out = {}
    if hit.any():
        q = np.nonzero(hit)[0]; to, _ = cast(b[q], d[q], tri[OVER]); q = q[to > 60]; c = gp[ci[k[q]]]
        for p in np.unique(c): z = q[c == p]; out[p] = (float(ti[z].max()), float(S_[2][z].sum() / 100), b[z[ti[z].argmax()]].round().tolist())
    return role, i, out
if __name__ == '__main__':
    roles = sys.argv[1:] or ['Standing', 'Walking', 'Running', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead']; jobs = [(r, i) for r in roles for i in range(0, len(clip(r)[0]), 1 if r in ('Attack', 'Hit') else 2)]; R = {r: {} for r in roles}
    with mp.Pool(16) as pool:
        for r, i, o in pool.imap(frame, jobs, 4):
            for p, x in o.items(): R[r].setdefault(p, []).append((i, *x))
    for r in roles:
        t = [f'{p}: {len(L)} frames, {max(L, key=lambda x: x[1])[1]:.0f} mm at {max(L, key=lambda x: x[1])[0]}, {max(L, key=lambda x: x[2])[2]:.0f} cm2 at {max(L, key=lambda x: x[2])[0]}' for p, L in sorted(R[r].items()) if max(x[2] for x in L) >= 1]; print(f'{r:9s}| ' + ('; '.join(t) or 'clear'), flush=True)
