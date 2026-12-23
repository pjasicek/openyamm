"""The shared build_lods.py with this model's rules for LOD2 and LOD3. Called by repair_run.py with build_lods.py's arguments.
- small and important parts keep triangle budgets of their own (LOD2, LOD3); the plain collapse removes them. Bodice and apron weigh their curves, so the hem keeps its point.
- LOD3 gets 32 triangles on top for the apron's hem and the pocket, else the sleeves pay for them;
- skirt, apron, waistband, bodice and sleeves are reduced over the poses of all clips (posed.py, CLOTH), and the linings of skirt and apron are the reduced cloth turned round, without what no clip shows;
- hidden faces (linings lying on their cloth, the upper apron under the bodice) are left out before the collapse;
The last step for far cloth, moving lower layers inwards, is tuck_far.py."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np
from scipy.spatial import cKDTree
import build_lods as b
import transfer_far as far
X, T, base, ao, N, part = far.X, far.T, far.base, far.ao, far.N, far.g['part']; plain = b.collapse
KEEP = [(n, a, z, w, cKDTree(X[np.unique(T[np.isin(base, n)])])) for n, a, z, w in ((('Scissors',), 80, 44, 0), (('Frill',), 160, 120, 0), (('Cuff.L',), 40, 20, 0), (('Cuff.R',), 40, 20, 0), (('Ringlets',), 130, 60, 0), (('Hand.L',), 110, 48, 0), (('Hand.R',), 110, 48, 0), (('Pocket',), 20, 20, 0), (('Skin',), 480, 370, 3), (('Bun',), 56, 36, 0), (('Eyes',), 40, 24, 0), (('Pearls',), 24, 12, 0), (('Bow',), 72, 42, 0))]
MID = X[T].mean(1); DROP = (np.isin(base, ('Bodice', 'Apron', 'Band', 'Pocket', 'Frill')) & (ao < .12)) | ((base == 'Skin') & (ao < .25) & (((np.abs(MID[:, 0]) < .075) & (MID[:, 1] > 1.38) & (MID[:, 1] < 1.53) & (MID[:, 2] > .06)) | (MID[:, 1] < 1.10))); cen = cKDTree(X[T].mean(1))
CLOTH = {'Skirt': (284, 184, 8.), 'Apron': (96, 66, 8.), 'Band': (66, 46, 6.), 'Bodice': (200, 112, 4.), 'Sleeve.L': (102, 58, 2.), 'Sleeve.R': (102, 58, 2.)}; REST = (236, 136)      # LOD2, LOD3, weight of the open edges
def label(points, faces):
    t = points[faces]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; d, i = cen.query(t.mean(1), k=4); r = far.lab[i[np.arange(len(t)), (d + 1e-3 * ((far.FN[i] * n[:, None]).sum(2) < 0)).argmin(1)]].copy(); r[d[:, 0] > 2e-4] = 'Plug'; return r      # the plugs behind the armholes are not in rig.npz
def bones(points, faces, parts):
    """LOD0's joints and weights for the triangles, by place and part: the mesh for dash.seen and the poses."""
    import importlib; a = sys.argv; sys.argv = ['dash.py', a[1]]; D = importlib.import_module('dash'); sys.argv = a; V0, F0, J0, W0, _ = D.M0; l0 = label(V0.astype(float), F0); X_, JJ, WW = [], [], []; F = np.empty((len(faces), 3), np.int32); o = 0; back = []
    for n in np.unique(parts):
        u, w = np.unique(faces[parts == n], return_inverse=True); v = np.unique(F0[l0 == n]); dd, i = cKDTree(V0[v]).query(points[u]); assert np.median(dd) < 5e-5 and dd.max() < 1e-3, (n, dd.max())
        X_.append(V0[v[i]]); JJ.append(J0[v[i]]); WW.append(W0[v[i]] / W0[v[i]].sum(1, keepdims=True)); F[parts == n] = w.reshape(-1, 3) + o; o += len(u); back.append(u)
    return D, (np.concatenate(X_), F, np.concatenate(JJ), np.concatenate(WW), None), np.concatenate(back)
def moving(points, faces, target, border, name):
    """Collapse with the error summed over poses of all clips."""
    import posed; D, (V, F, J, W, _), back = bones(points, faces, np.full(len(faces), name)); P_ = [V.astype(float)]
    for c in D.An:
        e = D.times(D.An[c])
        for t in np.linspace(0, e, 6 if c == 'Death' else 3, endpoint=c == 'Death'): q = D.pose(D.An[c], t); P_.append(np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))]))
    return back[posed.collapse(np.array(P_), F, target, border)]
def tubes(points, faces, rings, sides):                    # a spiral curl as a straight tapered tube: at each height the vertices farthest out in <sides> directions
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, lab = connected_components(coo_matrix((np.ones(faces.size), (faces.ravel(), np.roll(faces, 1, axis=1).ravel())), shape=(len(points),) * 2), directed=False); out = []; order = lab[faces[:, 0]]
    for c in np.unique(order):
        i = np.unique(faces[order == c]); x = points[i]; y = x[:, 1]; lo, hi = y.min(), y.max(); an = np.arange(sides) * 2 * np.pi / sides; ring = []
        for h in np.linspace(hi, lo, rings):
            k = np.flatnonzero(np.abs(y - h) <= (hi - lo) / (rings - 1) * .5); m = x[k].mean(0); r = [k[np.argmax((x[k] - m)[:, 0] * np.cos(a) + (x[k] - m)[:, 2] * np.sin(a) - .25 * np.abs(x[k, 1] - h))] for a in an]; ring.append(i[r])
        for a, b_ in zip(ring[:-1], ring[1:]):
            for s in range(sides): t = (s + 1) % sides; out += [(a[s], a[t], b_[s]), (a[t], b_[t], b_[s])]
        out += [(ring[0][0], ring[0][s + 1], ring[0][s]) for s in range(1, sides - 1)] + [(ring[-1][0], ring[-1][s], ring[-1][s + 1]) for s in range(1, sides - 1)]
    q = np.array(out); q = q[(q[:, 0] != q[:, 1]) & (q[:, 1] != q[:, 2]) & (q[:, 0] != q[:, 2])]; print('TUBES', len(np.unique(order)), 'curls ->', len(q)); return q
def collapse(points, faces, target, weight=0.0):
    level2 = target / len(faces) > .1; lb = label(points, faces); hidden = DROP[cen.query(points[faces].mean(1))[1]]; print('LEFT OUT', int(hidden.sum()), 'hidden faces'); hidden &= lb != 'Band'; hidden |= np.isin(lb, ('SkirtIn', 'ApronIn')); faces = faces[~hidden]; lb = lb[~hidden]; out = []; left = np.ones(len(faces), bool)
    cloth, who = [], []
    for n, (a, z, e) in CLOTH.items():
        k = lb == n
        if not k.any(): continue
        left &= ~k; q = faces[k]; c = a if level2 else z; q = moving(points, q, c, e, n) if len(q) > c else q; cloth.append(q); who += [n] * len(q); print('CLOTH', n, int(k.sum()), '->', len(q))
    for n, a, z, w, t in KEEP:
        k = (t.query(points)[0] < 5e-5)[faces].all(1) & left
        if k.sum() < 12: continue
        left &= ~k; q = tubes(points, faces[k], 5 if level2 else 4, 4 if level2 else 3) if n[0] == 'Ringlets' else plain(points, faces[k], a if level2 else z, float(w)); out.append(q); print('KEEP', n[0], int(k.sum()), '->', len(q))
        if not cloth and n[0] in ('Skin', 'Eyes', 'Bun'): target -= a if level2 else z
    rest = plain(points, faces[left], REST[0 if level2 else 1] if cloth else max(target, 90), weight); print('REST', int(left.sum()), '->', len(rest), dict(zip(*np.unique(lb[left], return_counts=True))))
    if cloth:                                              # the linings: the outer cloth's own triangles turned round, those a clip shows
        w = np.array(who); q = np.vstack(cloth); m = np.isin(w, list(far.TWIN)); tw = q[m][:, ::-1]; D, M, _ = bones(points, np.vstack([q, tw]), np.r_[w, w[m]]); n = D.seen(M)[len(q):]; out += [q]
        for c in far.TWIN: i = np.flatnonzero(w[m] == c); z = np.sort(n[i]); i = i[n[i] > z[min(np.searchsorted(np.cumsum(z), (.006 if level2 else .02) * z.sum()), len(z) - 1)]]; out.append(tw[i]); print('TURNED', far.TWIN[c], len(i), 'of', int((w == c).sum()))
    return np.vstack([rest] + out)
b.collapse = collapse
if __name__ == '__main__': b.main()
