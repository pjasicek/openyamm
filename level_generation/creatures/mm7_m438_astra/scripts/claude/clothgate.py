"""clothgate.py [glb] [npz] [--fast]: what lies in front of whole cloth. Every key of every clip (gaits have 120 per second; the others are read between their keys too, 120 per second), rays from outside from 26 directions, 5 mm apart.
A ray is a hit where the first surface it meets is a part that belongs UNDER the trousers (skin behind the tears, turned-in rims, bone, flesh, waist) and the outer side of whole cloth, turned to the viewer, lies behind it by 0.3 to 60 mm.
Seen through a tear there is no such cloth behind the skin: the trousers' far side shows its back. clear.py measured only the corner points of the skin patches, only against the nearest point, and its numbers are CENTIMETRES (its limit of
2.5 = 25 mm was always reached): so 13 mm went by unseen. The turned-in rims at hem, waist and tears are cloth themselves; a frayed point that leans out shows its rim from behind also at rest, so a rim counts when it
stands more than 3 mm further out than at rest, over cloth 8 mm and more inside its edge (one may look into an open hem). Skin behind a tear counts from 0.3 mm on, the rim of a tear from 1 mm on, 4 mm and more inside the cloth's edge. The body itself (feet, knee flesh, bones, trunk) counts from 1 mm on, where it lies inside a trouser leg at rest (cloth on all twelve sides). Each tear is closed with a lid along its cloth edge; what lies behind a lid is seen through the tear and is right. Prints hits and the deepest one per clip, exit code 1 if any."""
import os
for k_ in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k_] = '1'          # before numpy: 8 processes with one thread each, not 8 times 32
import sys; A_ = sys.argv[1:]; sys.argv = sys.argv[:1]
from strip import *
from scipy.spatial.transform import Rotation
from concurrent.futures import ProcessPoolExecutor
from tx import raster, F2, Tree
fast = '--fast' in A_; A_ = [a for a in A_ if a[:2] != '--']; GL_ = A_[0] if A_ else str(P / 'export/mm7_m438.glb'); Z = dict(np.load(A_[1] if len(A_) > 1 else W / 'body.npz')); V = Z['v'] * 1000; F = Z['f'].astype(int); pt = Z['part']; WD = np.zeros((len(V), len(NAMES))); [np.add.at(WD, (np.arange(len(V)), Z['j'][:, b].astype(int)), Z['w'][:, b]) for b in range(4)]
lin = Z['lin'] if 'lin' in Z else np.load(F2 / 'lining.npy'); LEG = np.isin(pt[F], ('Seat', 'L trouser', 'R trouser')).all(1); OUT = np.flatnonzero(LEG & ~lin); SKIN = np.isin(pt[F], ('L foot', 'L heel', 'L toes', 'R foot', 'R heel', 'Knee', 'Shreds', 'Ankle', 'Shins', 'Tendons', 'Torso', 'Splinters')).all(1); IN = np.flatnonzero((LEG & lin) | np.isin(pt[F], ('Wounds',)).all(1) | SKIN); JL = [NAMES.index(n) for n in ('Pelvis', 'L_Thigh', 'R_Thigh', 'L_Calf', 'R_Calf')]
DIR = [(a, e) for e in (-35, 0, 30) for a in range(0, 360, 45)] + [(0, -75), (0, 80)]; VW = [Rotation.from_euler('ZX', d, degrees=True).as_matrix()[:, [0, 2, 1]] for d in DIR]; N_ = 240; PX = 5.
FN = lambda v, t: unit(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]))
T0, E0, TE, LI, UN = [], [], [], [], []; LOG = None
def tears():
    """Per triangle: turned-in rim of a tear (a loose piece of lining that carries a skin patch and is no hem)."""
    if TE: return TE[0]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    q = np.unique(np.round(V, 2), axis=0, return_inverse=True)[1].ravel(); L_ = np.flatnonzero(LEG & lin); t = q[F[L_]]; n = q.max() + 1; lab = connected_components(coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)), False)[1]; r = np.zeros(len(F), bool); w = np.unique(q[F[(pt[F] == 'Wounds').all(1)]])
    for c in np.unique(lab[t[:, 0]]):
        k = L_[lab[t[:, 0]] == c]; x = V[F[k]].reshape(-1, 3)
        if np.isin(q[F[k]], w).any() and not (np.ptp(x[:, 0]) > 75 and np.ptp(x[:, 1]) > 75): r[k] = True
    TE.append(r); return r
def ear(P2):
    """Triangles of a simple polygon in the plane."""
    ix = list(range(len(P2))); out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); s = np.sign(sum(P2[i][0] * P2[(i + 1) % len(P2)][1] - P2[(i + 1) % len(P2)][0] * P2[i][1] for i in range(len(P2))))
    while len(ix) > 3:
        best = None
        for k in range(len(ix)):
            a, b, c = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; A, B, C_ = P2[a], P2[b], P2[c]; q = s * cr(A, B, C_)
            if q <= 1e-9 or any(s * cr(A, B, P2[o]) >= 0 and s * cr(B, C_, P2[o]) >= 0 and s * cr(C_, A, P2[o]) >= 0 for o in ix if o not in (a, b, c)): continue
            e = np.linalg.norm(P2[a] - P2[c]); best = min(best or (1e9, 0), (e, k))
        k = best[1] if best else 0; out.append((ix[k - 1], ix[k], ix[(k + 1) % len(ix)])); ix.pop(k)
    return out + [tuple(ix)]
def lids():
    """Triangles that close every tear along its outer edge (points of the mesh, so they move with the cloth): what is seen through a lid is seen through the tear."""
    if LI: return LI[0]
    q = np.unique(np.round(V, 2), axis=0, return_inverse=True)[1].ravel(); first = np.zeros(q.max() + 1, int); first[q[::-1]] = np.arange(len(q))[::-1]; on = np.isin(np.arange(q.max() + 1), q[F[OUT]]); t = q[F[tears()]]; e = np.sort(np.vstack([t[:, a] for a in ([0, 1], [1, 2], [2, 0])]), 1); u, c = np.unique(e, axis=0, return_counts=True); u = u[(c == 1) & on[u].all(1)]; nx = {}; out = []
    t = q[F[LEG]]; e = np.sort(np.vstack([t[:, a] for a in ([0, 1], [1, 2], [2, 0])]), 1); b_, c = np.unique(e, axis=0, return_counts=True); from scipy.spatial import cKDTree; dw = cKDTree(V[pt == 'Wounds']).query(V[first])[0]; wq = np.flatnonzero(dw < 4.6); b_ = b_[(c == 1) & on[b_].all(1) & np.isin(b_, wq).all(1)]; u = np.unique(np.vstack([u, b_]), axis=0)          # where the cloth has no turned-in rim its bare edge is the edge of the tear
    for a, b in u.tolist(): nx.setdefault(a, []).append(b); nx.setdefault(b, []).append(a)
    left = set(nx)
    while left:
        a = min(left, key=lambda x: len(nx[x])); lp = [a]; left.discard(a)          # a piece of edge that does not close is closed by the straight line between its ends
        while True:
            n = [b for b in nx[lp[-1]] if b in left]
            if not n: break
            lp.append(n[0]); left.discard(n[0])
        if len(lp) < 3: continue
        X = V[first[lp]]; pl = np.linalg.svd(X - X.mean(0))[2][:2]; out += [[first[lp[a]] for a in tr] for tr in ear((X - X.mean(0)) @ pl.T)]
    LI.append(np.array(out, 'i4')); return LI[0]
def under():
    """Per triangle: at rest inside the trouser leg (cloth on all twelve sides), so it must never be seen outside."""
    if UN: return UN[0]
    vi = np.unique(F[SKIN]); O_ = V[vi]; A_, B_, C_ = (V[F[OUT]][:, a] for a in range(3)); n = np.zeros(len(vi), int)
    for th in np.radians(np.arange(0, 360, 30) + 7):
        d = np.array([np.cos(th), np.sin(th), 0]); h = np.cross(d, C_ - A_); a = ((B_ - A_) * h).sum(1); a = np.where(np.abs(a) < 1e-9, 1e-9, a); s_ = O_[:, None] - A_; u = (s_ * h).sum(2) / a; q = np.cross(s_, B_ - A_); w = (q @ d) / a; t = (q * (C_ - A_)).sum(2) / a; n += ((u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0) & (t < 160)).any(1)
    ok = np.zeros(len(V), bool); ok[vi[n == 12]] = True; UN.append(SKIN & ok[F].all(1)); return UN[0]
def edge():
    if not E0:
        from scipy.spatial import cKDTree
        q = np.unique(np.round(V, 2), axis=0, return_inverse=True)[1].ravel(); e = np.sort(np.vstack([q[F[OUT]][:, a] for a in ([0, 1], [1, 2], [2, 0])]), 1); u, c = np.unique(e, axis=0, return_counts=True); u = u[c == 1]; pos = np.zeros((q.max() + 1, 3)); pos[q] = V; E0.append(cKDTree(np.vstack([pos[u[:, 0]] + (pos[u[:, 1]] - pos[u[:, 0]]) * t for t in np.linspace(0, 1, 9)])))
    return E0[0]
def rest():
    if not T0: T0.append(Tree(V, F[OUT]))
    return T0[0]
def frame(M):
    A = np.einsum('ij,jkl->ikl', WD, M); v = np.einsum('ikl,il->ik', A[:, :3, :3], V) + A[:, :3, 3]; u = np.unique(F[LEG]); c = (v[u].max(0) + v[u].min(0)) / 2; n = 0; T = None; best = (0., None, 0)
    for d, R in zip(DIR, VW):
        q = (v - c) @ R; p = np.c_[q[:, 0] / PX + N_ / 2, -q[:, 1] / PX + N_ / 2, q[:, 2] + 4000]; i0, b0, z0 = raster(p, F[IN], N_, False); i1, b1, z1 = raster(p, F[OUT], N_, False)          # one-sided: faces turned to the viewer
        _, _, z2 = raster(p, F, N_, True); both = (z0 >= z2 * .999999) & (z0 > 0) & (z1 > 0); dz = np.where(both, 1 / np.maximum(z1, 1e-9) - 1 / np.maximum(z0, 1e-9), 0); h = (dz > .3) & (dz < 60); _, _, zl = raster(p, lids(), N_, True); h &= ~(zl >= z0)          # a lid in front of it: seen through the tear
        if h.any(): y, x = np.nonzero(h); X0 = np.einsum('ij,ijk->ik', b0[y, x], V[F[IN[i0[y, x]]]]); X1 = np.einsum('ij,ijk->ik', b1[y, x], V[F[OUT[i1[y, x]]]]); far = np.linalg.norm(X0 - X1, axis=1) > np.where(SKIN[IN[i0[y, x]]], 100, 45); h[y[far], x[far]] = False          # the same place of the trousers, not the other leg or the far wall seen through hem or tear
        if h.any():          # seen through tear, hem or waist the skin lies on the inner side of the nearest cloth; broken through, on its outer side
            y, x = np.nonzero(h); t = F[IN[i0[y, x]]]; X = np.einsum('ij,ijk->ik', b0[y, x].astype(float), v[t]); T = T or Tree(v, F[OUT]); e, fi, cp, bw, _ = T.near(X, 60.); fi = np.clip(fi, 0, len(OUT) - 1); fn = FN(v, F[OUT[fi]]); o = ((X - cp) * fn).sum(1); fi0, bw0 = fi, bw; ok = (o > .3) & (o > .5 * e); X = np.einsum('ij,ijk->ik', b0[y, x].astype(float), V[t]); e, fi, cp, _, _ = rest().near(X, 60.); o0 = ((X - cp) * FN(V, F[OUT[np.clip(fi, 0, len(OUT) - 1)]])).sum(1); rp = np.einsum('ij,ijk->ik', bw0, V[F[OUT[fi0]]]); sk = SKIN[IN[i0[y, x]]]; ok &= (~lin[IN[i0[y, x]]] & ~sk) | (sk & (o > 1) & under()[IN[i0[y, x]]] & (edge().query(rp)[0] > 8)) | (lin[IN[i0[y, x]]] & (o - np.maximum(o0, 0) > 3) & (edge().query(rp)[0] > 8)) | (tears()[IN[i0[y, x]]] & (o > 1) & (edge().query(rp)[0] > 4)); h[y[~ok], x[~ok]] = False; dz[y, x] = np.where(ok, o, 0)
        if h.any() and LOG is not None: y, x = np.nonzero(h); LOG.extend(zip(IN[i0[y, x]].tolist(), b0[y, x].tolist(), [(-R[:, 2]).tolist()] * len(y), dz[y, x].tolist()))          # for patchfix.py: triangle, place in it, direction away from the viewer, depth
        if h.any(): n += int(h.sum()); y, x = np.unravel_index(np.argmax(np.where(h, dz, 0)), h.shape); best = max(best, (float(dz[y, x]), d, int(IN[i0[y, x]])), key=lambda b: b[0])
    return n, best
def run(c):
    g = G('', GL_); t, M, _ = mats(g, c); step = 1 / 120 if not fast else 1 / 30; q = np.arange(0, t[-1] + 1e-6, step); k = np.clip(np.searchsorted(t, q, 'right') - 1, 0, len(t) - 2); a = ((q - t[k]) / (t[k + 1] - t[k])).clip(0, 1)[:, None, None, None]; MM = M[k] * (1 - a) + M[k + 1] * a
    if c == 'Dead': MM = MM[:1]
    r = [frame(m) for m in MM]; return c, q[:len(r)], r
if __name__ == '__main__':
    g = G('', GL_); cl = [a['name'] for a in g.j['animations'] if a['name'] not in ('Walking', 'Running')]; tot = 0
    with ProcessPoolExecutor(8) as ex:
        for c, q, r in ex.map(run, cl):
            n = sum(x[0] for x in r); tot += n; b = max((x[1] + (float(q[i]),) for i, x in enumerate(r)), key=lambda x: x[0]); print(f'{c:9s} poses {len(r):4d}  hits {n:6d}  poses with hits {sum(x[0] > 0 for x in r):4d}' + (f'  deepest {b[0]:.1f} mm at {b[3]:.3f} s, view {b[1]}, triangle {b[2]} {pt[F[b[2], 0]]}, rest place {V[F[b[2]]].mean(0).round().astype(int).tolist()}' if n else ''), flush=True)
    print('cloth gate:', 'PASSED, 0 hits' if not tot else f'FAILED, {tot} hits'); sys.exit(1 if tot else 0)
