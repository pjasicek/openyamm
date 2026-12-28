"""The mouth is shut: whatever no direction from outside can see behind the lips is taken away and the slit is zipped with one row of triangles 1 to 2 mm deep. With the pocket behind it the reduction
turned the lower lip of the game mesh into a shelf."""
from geo import *
def shut(v, F, say=True):
    n = vnorm(v, tri(F)); T = Tree(v, F); box = (np.abs(v[:, 0]) < .045) & (v[:, 2] > 1.48) & (v[:, 2] < 1.565) & (v[:, 1] < -.085); j = np.flatnonzero(box); see = np.zeros(len(j)); o = v[j] + n[j] * 2e-4
    for a in np.radians(np.linspace(-70, 70, 11)):
        for e in np.radians(np.linspace(-60, 60, 9)): r = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); see += ~(T.ray(o, np.tile(r, (len(o), 1)))[0] < 1)
    F = np.asarray(F); fld = np.full(len(v), 20.); fld[j] = np.minimum(see, 20); ed = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0); ed = ed[box[ed].any(1)]; dg = np.bincount(ed.ravel(), minlength=len(v)) + 1e-9
    for _ in range(5): fld = np.where(box, .4 * fld + .6 * (np.bincount(ed[:, 0], fld[ed[:, 1]], len(v)) + np.bincount(ed[:, 1], fld[ed[:, 0]], len(v))) / dg, fld)      # smoothed, so the cut is one clean line
    bad = fld[F].mean(1) < 6.5
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    b = np.flatnonzero(bad); w = F[b]; e_ = np.vstack([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 3]], w[:, [3, 0]]]); _, lab = connected_components(coo_matrix((np.ones(len(e_)), e_.T), shape=(len(v),) * 2), directed=False); cnt = np.bincount(lab[w[:, 0]]); big = cnt.argmax(); kill = np.zeros(len(F), bool); kill[b[lab[w[:, 0]] == big]] = 1
    for _ in range(6):                                                                                      # single faces that stick out or in would pinch the rim
        k4 = np.zeros(len(v)); np.add.at(k4, F[kill].ravel(), 1); al = np.zeros(len(v)); np.add.at(al, F.ravel(), 1); inn = (k4 == al)[F]; ec = {}
        for i_ in np.flatnonzero((k4[F] > 0).any(1)):
            for a, c in zip(F[i_], np.roll(F[i_], -1)): ec.setdefault((min(a, c), max(a, c)), []).append(i_)
        nb = np.zeros(len(F)); [nb.__setitem__(p_, nb[p_] + kill[q_]) or nb.__setitem__(q_, nb[q_] + kill[p_]) for x_ in ec.values() if len(x_) == 2 for p_, q_ in [x_]]; new = (kill & (nb >= 2)) | (~kill & (nb >= 3))
        if (new == kill).all(): break
        kill = new
    F2 = F[~kill]; e_ = np.vstack([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 3]]]); _, lab = connected_components(coo_matrix((np.ones(len(e_)), e_.T), shape=(len(v),) * 2), directed=False); q_ = lab[F2[:, 0]]; me = q_[box[F2].all(1)]; c_ = np.bincount(q_); isl = np.isin(q_, [x for x in np.unique(me) if c_[x] < 3000]); F2 = F2[~isl]      # the bottom of the pocket hangs in the air now
    e = np.vstack([F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 3]], F2[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; have = {tuple(x) for x in e}; nx = {}
    for a, c in have:
        if (c, a) not in have and box[a] and box[c]: nx.setdefault(c, a)                                    # the hole seen from the side of the missing faces
    loops = []
    while nx:
        s = next(iter(nx)); L = [s]; c = nx.pop(s)
        while c != s and c in nx: L.append(c); c = nx.pop(c)
        loops.append(L)
    if say: print('mouth: faces behind the lips', int(kill.sum()), 'other hidden groups', sorted(cnt[cnt > 0])[:-1][-5:], 'loops', [len(l) for l in loops])
    add = []
    for L in loops:
        x = v[L, 0]; i0, i1 = int(np.argmin(x)), int(np.argmax(x)); m = len(L); up = [L[(i0 + k) % m] for k in range((i1 - i0) % m + 1)]; lo = [L[(i0 - k) % m] for k in range((i0 - i1) % m + 1)]; a = b_ = 0
        while a < len(up) - 1 or b_ < len(lo) - 1:
            if b_ == len(lo) - 1 or (a < len(up) - 1 and v[up[a + 1], 0] <= v[lo[b_ + 1], 0]): t_ = [up[a], up[a + 1], lo[b_]]; a += 1
            else: t_ = [up[a], lo[b_ + 1], lo[b_]]; b_ += 1
            if len(set(t_)) == 3: add.append(t_ + [t_[-1]])
    add = np.array(add); nn = np.cross(v[add[:, 1]] - v[add[:, 0]], v[add[:, 2]] - v[add[:, 0]]); se = {tuple(x) for x in e}; bad_ = sum((q[0], q[1]) in se for q in add); add = add if bad_ * 2 < len(add) else np.stack([add[:, 0], add[:, 2], add[:, 1], add[:, 1]], 1)
    if say: print('zipped with', len(add), 'edge clashes', sum((q[0], q[1]) in se for q in add), 'facing out', round(float((nn[:, 1] < 0).mean()), 2))
    return np.vstack([F2, add])
if __name__ == '__main__': d = np.load(P / 'work/claude/man.npz'); shut(d['v'].astype(float), d['f'])
