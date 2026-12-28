"""After panel 3: last step of the shape (after panel2_shape.py, panel2_weights.py). R1: the joints of the head cloth hang from the upper spine and not from the head: the clips stay as they are (they hold world poses), but the look turns only what the head itself holds; the lowest rows stay with the collar.
Reads and writes work/rig.npz and work/frozen/."""
import os, sys
from motion import *
F_ = P / 'work/frozen'; r = dict(np.load(P / 'work/rig.npz')); nm = [str(x) for x in r['names']]
for b in 'BLR': r['parent'][nm.index(f'B_Cloth_{b}')] = nm.index('B_Spine2')
q = np.flatnonzero(isp('HeadCloth')); w = r['w']; h = nm.index('B_Head'); js = [nm.index(f'B_Cloth_{b}') for b in 'BLR']; z = V[q, 2]; top, low = (float(x) for x in os.environ.get('FADE', '1.590,1.400').split(',')); d0 = 1 - w[q, h]; d = ss(top, low, z)
from scipy.spatial import cKDTree; ok = q[d0 > .25]; k = cKDTree(V[ok]).query(V[q], k=4)[1]; share = w[ok][k][:, :, js].mean(1); share /= share.sum(1)[:, None]; own = w[q][:, js]; own = own / np.maximum(own.sum(1), 1e-9)[:, None]; m = ss(.05, .25, d0)[:, None]; share = share * (1 - m) + own * m
w[q] = 0; w[q, h] = 1 - d
for i, j in enumerate(js): w[q, j] = d * share[:, i]
# what lies under a flap goes with it like glued on (as in panel2_weights.py)
from nb import Tree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
key = np.unique(np.round(V * 2e4).astype(int), axis=0, return_inverse=True)[1].reshape(-1); ff = FC[isp('HeadCloth')[FC].all(1)]; T = key[ff]; lab = connected_components(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (key.max() + 1,) * 2))[1][key]
back = lab[q[np.argmax(V[q, 1])]]; ff = ff[lab[ff[:, 0]] != back]; un = q[lab[q] == back]; c, i, d_ = Tree(V, ff).near(V[un], 1.); bc = np.array([np.clip(np.linalg.lstsq(np.vstack([x.T, np.ones(3)]), np.r_[p_, 1], rcond=None)[0], 0, 1) for x, p_ in zip(V[ff[i]], c)]); bc /= bc.sum(1)[:, None]; k = ss(.034, .016, d_)[:, None]; w[un] = k * np.einsum('nk,nkj->nj', bc, w[ff[i]]) + (1 - k) * w[un]
w[w < .004] = 0; w /= w.sum(1)[:, None]; r['w'] = w; print('head share by height', {round(a, 2): round(float((1 - d)[np.abs(z - a) < .012].mean()), 2) for a in np.arange(1.38, 1.62, .04) if (np.abs(z - a) < .012).any()}, 'influences', int((w[q] > 0).sum(1).max()))
def CAPNORMALS(depth=.045, sig=.013):
    """R2: where the shoulder cap dives into the arm both take their normals from one field: the smoothed faces of what is seen of the two (the cap above the arm, the arm beside the cap); the cap's hidden rim had normals curled inwards, which reached the visible band. Full at the cut, gone at depth."""
    from scipy.spatial import cKDTree
    N = r['n'].copy(); rep = {}; BB = np.array([[a, b, 24 - a - b] for a in range(25) for b in range(25 - a)]) / 24
    for s in 'LR':
        cap, arm = isp('ShoulderCap.' + s), isp('Arm.' + s, 'UpperArm.' + s); X, G, A, H = [], [], [], []; tr = {k: Tree(V, FC[m[FC].all(1)]) for k, m in (('cap', cap), ('arm', arm))}
        for m, o in ((cap, 'arm'), (arm, 'cap')):
            f = FC[m[FC].all(1)]; f = f[np.linalg.norm(V[f].mean(1) - V[cap].mean(0), axis=1) < .22]; x = np.einsum('kc,fcd->fkd', BB, V[f]); nf = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); a = np.linalg.norm(nf, axis=1); nf /= a[:, None]; x_ = x.reshape(-1, 3); c, i, d = tr[o].near(x_, 1.); h = ((x_ - c) * tr[o].N[i]).sum(1); h = np.where((d < .03) & (np.abs(h) > .5 * d), h, .05); X.append(x_); G.append(np.repeat(nf, len(BB), 0)); A.append(np.repeat(a, len(BB))); H.append(h)
        X, G, A, H = np.vstack(X), np.vstack(G), np.concatenate(A), np.concatenate(H); lin_ = X[(np.abs(H) < .0008)]; lb = connected_components(coo_matrix((lambda e: (np.ones(len(e)), (e[:, 0], e[:, 1])))(cKDTree(lin_).query_pairs(.007, output_type='ndarray')), (len(lin_),) * 2))[1]; big = np.bincount(lb).argmax(); CUTP = lin_[lb == big]; see = H > -.0005; T_ = cKDTree(X[see]); Gs, As = G[see], A[see]
        for m in (cap, arm):
            v = np.flatnonzero(m); d = cKDTree(CUTP).query(V[v])[0]; k = ss(depth, .022, d); v, k = v[k > 0], k[k > 0]
            for a, b in zip(v, k):
                j = np.array(T_.query_ball_point(V[a], 3 * sig) or [T_.query(V[a])[1]]); g_ = np.exp(-((X[see][j] - V[a]) ** 2).sum(1) / (2 * sig * sig)) * As[j]; n_ = unit((g_[:, None] * Gs[j]).sum(0)); N[a] = unit(N[a] * (1 - b) + n_ * b)
        # check: normals of both surfaces along the cut
        o = []
        for k_ in ('cap', 'arm'): c, i, d = tr[k_].near(CUTP, 1.); f = FC[(cap if k_ == 'cap' else arm)[FC].all(1)][i]; bc = np.array([np.linalg.lstsq(np.vstack([x.T, np.ones(3)]), np.r_[p_, 1], rcond=None)[0] for x, p_ in zip(V[f][::7], c[::7])]); o.append([unit(np.einsum('nk,nkc->nc', bc, M[f[::7]])) for M in (r['n'], N)])
        rep[s] = [np.percentile(np.degrees(np.arccos(np.clip((o[0][k] * o[1][k]).sum(1), -1, 1))), [50, 95]).round(1).tolist() for k in (0, 1)]
    print('cap against arm along the cut, degrees (median, 95 %): before, now', rep); return N
def TUCK(deep=.0025):
    """Arm under the cap: where the hidden arm comes through the cap away from the cut (scratches), its points go down until it lies this deep; where the cap's skirt lies outside the arm nothing moves."""
    from scipy.spatial import cKDTree
    BB = np.array([[a, b, 12 - a - b] for a in range(13) for b in range(13 - a)]) / 12; V1 = V.copy(); key_ = np.unique(np.round(V * 2e4).astype(int), axis=0, return_inverse=True)[1].reshape(-1)
    for s in 'LR':
        cap, arm = isp('ShoulderCap.' + s), isp('Arm.' + s, 'UpperArm.' + s); cf = FC[cap[FC].all(1)]; af = FC[arm[FC].all(1)]; e = np.sort(key_[np.vstack([cf[:, :2], cf[:, 1:], cf[:, [2, 0]]])], 1); u, c = np.unique(e, axis=0, return_counts=True); rim = cKDTree(V[np.isin(key_, u[c == 1]) & cap]); tc = Tree(V, cf); first = None
        for it in range(40):
            x = np.einsum('kc,fcd->fkd', BB, V1[af]).reshape(-1, 3); c, i, d = tc.near(x, 1.); h = ((x - c) * tc.N[i]).sum(1); ok = (d < .012) & (np.abs(h) > .8 * d) & (rim.query(c)[0] > .026) & (h > -deep); first = int(((h > 0) & ok).sum()) if first is None else first
            if not ok.any(): break
            fi = np.flatnonzero(ok); mv = np.zeros((len(V), 3)); w_ = np.zeros(len(V)); n_ = tc.N[i[fi]]; amt = (h[fi] + deep) + 2e-4
            for k in range(3): v_ = af[fi // len(BB), k]; b = BB[fi % len(BB), k]; np.add.at(mv, v_, -n_ * (amt * b)[:, None]); np.add.at(w_, v_, b)
            mv /= np.maximum(w_, 1e-6)[:, None]; mk = np.zeros((key_.max() + 1, 3)); ck = np.zeros(key_.max() + 1); g_ = w_ > 0; np.add.at(mk, key_[g_], mv[g_]); np.add.at(ck, key_[g_], 1); mk /= np.maximum(ck, 1)[:, None]; V1[arm] += mk[key_[arm]]
        m = np.linalg.norm(V1 - V, axis=1)[arm]; print('arm under the cap', s, 'places through before', first, 'left', int(((h > 0) & ok).sum()), 'rounds', it, 'points moved', int((m > 1e-5).sum()), 'most mm', (m.max() * 1000).round(1))
    return V1
V1 = TUCK(); V_old = V.copy(); V[:] = V1; r['v'] = V1
N1 = CAPNORMALS(); ch = np.abs(N1 - r['n']).max(1) > 1e-6; GEO = dict(np.load(F_ / 'geo_Body.npz')); ri = GEO['ri'].reshape(-1); gn = GEO['n'].reshape(-1, 3).copy(); gn[ch[ri]] = N1[ri][ch[ri]]; GEO['n'] = gn.reshape(GEO['n'].shape); mvd = np.abs(V1 - V_old).max(1) > 1e-7; gv = GEO['v'].copy(); fi_ = GEO['f'].reshape(-1); gv[fi_[mvd[ri]]] = V1[ri][mvd[ri]]; GEO['v'] = gv; r['n'] = N1; print('normals changed', int(ch.sum()))
def save(to_, **k): t = Path(str(to_) + '.new.npz'); np.savez(t, **k); os.replace(t, to_)
for d in (P / 'work', F_): save(d / 'rig.npz', **r); save(d / 'geo_Body.npz', **GEO)
print('head cloth hangs from', [nm[r['parent'][nm.index(f'B_Cloth_{b}')]] for b in 'BLR'])
