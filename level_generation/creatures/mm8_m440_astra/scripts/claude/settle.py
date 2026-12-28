"""settle.py [clips]: last step of the cloth, on the DRAWN mesh (work/c/M440.npz) and not on the ideal sheet. Moves the joints of skirt and loincloth in every frame so that
no drawn point of the cloth lies nearer than NEED to the drawn skin (the loincloth: nor to the skirt), the hem lies on the thigh, the back hangs without a hollow or a flared hem,
all smooth in time. A least-squares problem per clip, solved anew with fresh contacts. Reads work/c/cloth_fit.npz (cloth.py sim), writes work/c/cloth.npz."""
import sys, multiprocessing as mp
from geo import *
import cloth, fit
from posed import clip, REST; from geo import J as geo_J
from scipy.linalg import solveh_banded
from scipy.ndimage import gaussian_filter1d as gf
NEED = 7.5; LOOPS = ('Standing', 'Walking', 'Running', 'Jog', 'Sprint'); m = dict(np.load(P / 'work/c/M440.npz')); F = m['f']; pt = m['parts'].astype(str)[F[:, 0]]; WD = dense(m['j'], m['w']); PEL = REST[0]
BODY = ['Barrel', 'LegL', 'LegR', 'Shin pelt', 'Shin bone', 'Greave']
def samples(sel, h):
    fi, bc = [], []; v = m['vb']
    for i in np.nonzero(sel)[0]:
        a, b, c = v[F[i]]; n = max(1, int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / h))); q = [((x + 1 / 3) / n, (y + 1 / 3) / n) for x in range(n) for y in range(n - x)] + ([((x + 2 / 3) / n, (y + 2 / 3) / n) for x in range(n) for y in range(n - x - 1)]); fi += [i] * len(q); bc += [(1 - x - y, x, y) for x, y in q]
    return A(fi), A(bc)
def points(v, s): tri = v[F[s[0]]]; n = unit(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])); return (tri * s[1][..., None]).sum(1), n
low = m['vb'][F].mean(1)[:, 1]
_t = m['vb'][F]; _c = _t.mean(1); _n = np.cross(_t[:, 1] - _t[:, 0], _t[:, 2] - _t[:, 0]); _ax = np.where(_c[:, :1] > 0, B['B_L_Calf'][None], B['B_R_Calf'][None]); shell = np.isin(pt, ['Shin pelt', 'Shin bone', 'Greave']) & (((_c - _ax) * _n)[:, [0, 2]].sum(1) < 0)       # inner faces of what he wears are no obstacle
SB = samples(np.isin(pt, BODY) & ~shell & (low < 930) & (low > 200), 22.); CL = {}
for sh, part in (('B', 'Skirt'), ('F', 'Rag')):
    s = samples(pt == part, 34.); k = [i for i, n in enumerate(J) if n.startswith('Skirt_' + sh)]; W = np.einsum('ij,ijk->ik', s[1], WD[F[s[0]]]); vb = (m['vb'][F[s[0]]] * s[1][..., None]).sum(1); o_ = vb * [1, 0, 1]; CL[sh] = dict(s=s, k=k, W=W[:, k], W0=1 - W[:, k].sum(1), vb=vb, c=A([B[J[i]] for i in k]), dg=np.degrees(np.arccos(np.clip(unit(o_)[:, 2], -1, 1))), f=np.clip((cloth.TOP - vb[:, 1]) / 300, 0, 1), out=(points(m['vb'], s)[1] * o_).sum(1) > 0)
skirt = samples(pt == "Skirt", 26.)
def drawn(sh, q, T, s=None):
    """cloth samples of one clip, pelvis frame"""
    c = CL[sh]; return np.einsum('ij,nja->nia', c['W'], q) + np.einsum('ij,njab,ijb->nia', c['W'], T, c['vb'][:, None] - c['c'][None], optimize=True) + c['W0'][:, None] * c['vb']
def hung(role, p, r):
    """the loincloth before contacts: it hangs from the belt, half with the pelvis, half with gravity; on the side of a raised thigh its lower part slides to the middle between the legs (wg0, wc0) instead of climbing over the belt"""
    sh = 'F'; g = cloth.net(sh); R0, C0 = g['R0'], g['C0']; x0 = g['x0'].reshape(R0, C0, 3); n = len(p); a = np.arctan2(x0[..., 0], x0[..., 2]); rad = np.hypot(x0[..., 0], x0[..., 2]); f = np.linspace(0, 1, R0)[:, None]; X = np.zeros((n,) + x0.shape)
    lift = {}
    for q, sd in ((1, 'L'), (-1, 'R')): h, c = (geo_J.index(f'B_{sd}_{k}') for k in ('Thigh', 'Calf')); d = np.einsum('ni,nij->nj', p[:, c] - p[:, h], r[:, 0]); lift[q] = np.degrees(np.arctan2(d[:, 2], -d[:, 1]))
    for i in range(n):
        k = np.where(x0[..., 0] > 0, .92 * smooth(30, 72, lift[1][i]), .92 * smooth(30, 72, lift[-1][i])) * (.55 + .45 * smooth(0, .6, f)); b = a * (1 - k); down = r[i, 0].T @ -Y; down = down if role != 'Death' else unit(down + 1.2 * unit(A([0, -1, .5]))); dn = unit(.45 * A([0, -1., 0]) + .55 * down * [.5, 1, 1]); dn = dn if dn[2] > -.25 else unit(A([dn[0], dn[1], -.25])); L = (x0[0, :, 1][None] - x0[..., 1])[..., None]; X[i] = np.stack([rad * np.sin(b), x0[..., 1] * 0 + x0[0, :, 1], rad * np.cos(b)], -1) + dn * L
    if role in LOOPS: X = np.concatenate([gf(np.concatenate([X[:-1]] * 3), 1.5, axis=0)[n - 1:2 * n - 2], X[:1]]); X[-1] = X[0]
    elif n > 5: X = gf(X, 1.5, axis=0, mode='nearest')
    T = np.stack([cloth.best_turn(X, x0, i, j) for i in g['ci'] for j in g['cj']], 1); return np.stack([X[:, i, j] for i in g['ci'] for j in g['cj']], 1), T
def laid(role, p, r, q0, T0, bod):
    """the skirt over a raised thigh: a rigid turn with the thigh would fold the front together (hem as near to the belt as the crease of the hip). Cloth keeps its length: each column slides along the thigh towards the knee until it is as far from the belt as in the cut."""
    if role not in ('Attack',): return q0, T0
    c = CL['B']['c']; R = [len(cloth.ROWS['B']) - 1, len(cloth.COLS['B'])]; top = cloth.rest('B', cloth.COLS['B'], 0 * cloth.COLS['B']); q = q0.copy(); T = T0.copy()
    for sd, sg in (('L', 1), ('R', -1)):
        h, k = geo_J.index(f'B_{sd}_Thigh'), geo_J.index(f'B_{sd}_Calf'); hip = B[f'B_{sd}_Thigh']
        for i in range(len(p)):
            Rt = r[i, 0].T @ r[i, h]; hp = (p[i, h] - p[i, 0]) @ r[i, 0] * 1000 + PEL; u = unit((p[i, k] - p[i, h]) @ r[i, 0]); lift = np.degrees(np.arctan2(u[2], -u[1])); a = smooth(35, 75, lift)
            if a <= 0: continue
            sk = bod[i][0] - hp; al = sk @ u; ra = sk - al[:, None] * u; rl = np.linalg.norm(ra, axis=1); near = (sk[:, 0] * sg > -110) & (al > 20)
            for n_ in range(len(c)):
                rr, cc = divmod(n_, R[1]); t = top[cc]
                if t[0] * sg <= 0: continue
                dg = np.degrees(np.arctan2(abs(t[0]), t[2])); w = a * (1 - smooth(60, 112, dg))
                if w <= 0: continue
                x = Rt @ (c[n_] - hip); s = np.linalg.norm(c[n_] - t); along = (t - hp) @ u + .97 * s; e = unit(x - u * (x @ u)); m_ = near & ((ra @ e) > .93 * rl) & (abs(al - along) < 30); R0_ = np.linalg.norm(x - u * (x @ u)); rad = min(R0_, np.percentile(rl[m_], 85) + 14) if m_.sum() > 3 else R0_; x = hp + e * rad + u * along; q[i, n_] = q[i, n_] * (1 - w) + x * w; U, _, Vt = np.linalg.svd(T[i, n_] * (1 - w) + Rt * w); T[i, n_] = U @ Vt
    return q, T
def topelvis(v, p, r): return (v - p[0] * 1000) @ r[0] + PEL
def solve(role, sh, q0, T, obst, ends=None, floor=None, rounds=46):
    """q0 (n, joints, 3) start, T turns, obst(i) -> points, normals"""
    c = CL[sh]; loop = role in LOOPS; n = len(q0); nj = len(c['k']); q = q0.copy(); T0 = T.copy(); g = cloth.net(sh); R = [len(cloth.ROWS[sh]) - 1, len(cloth.COLS[sh])]; id_ = np.arange(nj).reshape(R); trees = [obst(i) for i in range(n)]; trees = [(cKDTree(a), a, b) for a, b in trees]; PAD = 14 if loop else 0
    top = cloth.rest(sh, cloth.COLS[sh], 0 * cloth.COLS[sh]); cj = c['c'].reshape(*R, 3); full = np.concatenate([top[None], cj]); hor = unit(cj[0] * [1, 0, 1]); dgj = np.degrees(np.arccos(np.clip(hor[:, 2], -1, 1))); free = np.minimum(1, (1 - c['W0']) / .3) * ((c['vb'][:, 1] < 885) if sh == 'B' else (c['vb'][:, 1] < 912) & ~((c['vb'][:, 1] > 826) & (abs(c['vb'][:, 0]) < 98)))          # the row tucked behind the buckle lies under the belt by design
    links = [(a, b, np.linalg.norm(c['c'][a] - c['c'][b])) for a, b in list(zip(id_[:-1].ravel(), id_[1:].ravel())) + list(zip(id_[:, :-1].ravel(), id_[:, 1:].ravel()))]
    calm = 1. if role != 'Death' else .2; kt = {'B': 40. if loop else 16., 'F': 24.}[sh]; log = []
    for it in range(rounds):
        if 2 <= it < rounds - 8 and it % 2 == 0:                                        # the turns follow the places
            D = np.einsum('ij,nja->nia', g['W'], q) + np.einsum('ij,njab,ijb->nia', g['W'], T, g['x0'].reshape(-1, 1, 3) - g['c'][None], optimize=True) + g['W0'][:, None] * g['x0'].reshape(-1, 3); D = D.reshape(n, g['R0'], g['C0'], 3)
            Tn = np.stack([cloth.best_turn(D, g['x0'].reshape(g['R0'], g['C0'], 3), i, j) for i in g['ci'] for j in g['cj']], 1); M = .5 * T + .5 * Tn if sh == 'B' else .45 * T + .3 * Tn + .25 * T0; U, _, Vt = np.linalg.svd(M); T = U @ Vt
        D = drawn(sh, q, T); nd = 3 * nj; H = np.zeros((n, nd, nd)); b = np.zeros((n, nd)); worst = np.full(n, 99.); gap = np.zeros(n); where = np.zeros(n, int)
        for i in range(n):
            t, v, nn = trees[i]; d, k = t.query(D[i], 4); w = 1 / np.maximum(d, 2) ** 2; w /= w.sum(1, keepdims=True); mm = unit(np.einsum('ij,ijk->ik', w, nn[k])); h = ((D[i] - np.einsum('ij,ijk->ik', w, v[k])) * mm).sum(1); near = d[:, 0] < 60; pen = near & (h < NEED + 1.5) & (free > 0) & (h > -80)
            hh = np.where(near & (c['vb'][:, 1] < 866), h, 99); kw = hh.argmin(); worst[i] = hh[kw]; where[i] = kw
            a = (c['W'][pen][:, :, None] * mm[pen][:, None]).reshape(-1, nd); y = NEED + 1.5 - h[pen]; wt = free[pen] * (2. if it <= rounds // 2 else 10. if it < rounds - 16 else 40.); H[i] += (a * wt[:, None]).T @ a; b[i] += a.T @ (wt * np.clip(y, 0, 22))
            if sh == 'B': pull = (~c['out']) & (c['dg'] < 105) & (c['f'] > np.where(c['dg'] < 70, .2, .55)) & (h > 9) & (d[:, 0] < 90); wp = np.where(c['dg'] < 62, .5, .15)[pull][:, None]          # the front corner lies down on the raised thigh
            else: pull = (~c['out']) & (c['f'] > .3) & (h > 10) & (d[:, 0] < (160 if role == 'Death' else 90)); wp = .05 if role != 'Death' else .06
            if pull.any():
                nrm = unit(D[i][pull] - v[k[pull, 0]]) if role == 'Death' and sh == 'F' else mm[pull]; a = (c['W'][pull][:, :, None] * nrm[:, None]).reshape(-1, nd); y = np.minimum((d[pull, 0] if role == 'Death' and sh == 'F' else h[pull]) - 9, 25); H[i] += (a * wp).T @ a; b[i] -= (a * wp).T @ y; gap[i] = y.max()
            cap = 1e9 if sh == 'B' else 896.; hi = (D[i][:, 1] > cap) & (c['vb'][:, 1] < 852) & (c['dg'] < 80) & ((h > NEED + 4) | (d[:, 0] > 60) & (sh == 'F'))          # nothing climbs over the lower edge of the belt
            if hi.any(): a = (c['W'][hi][:, :, None] * Y[None, None]).reshape(-1, nd); kc = .5 if sh == 'F' else .25; H[i] += kc * a.T @ a; b[i] += kc * a.T @ np.maximum(cap - 1 - D[i][hi][:, 1], -20)
            if floor is not None:
                fy = floor[i][0]; yy = D[i] @ fy + floor[i][1]; z = yy < 5
                if z.any(): a = (c['W'][z][:, :, None] * fy[None, None]).reshape(-1, nd); H[i] += 8 * a.T @ a; b[i] += 8 * a.T @ (6 - yy[z])
            X_ = np.concatenate([top[None], q[i].reshape(*R, 3)])
            def term(idx, coef, dirn, y, w):                                            # one row: sum coef_j dirn . x_j shall change by y
                a = np.zeros(nd)
                for jj, cc in zip(idx, coef): a[3 * jj:3 * jj + 3] += cc * dirn
                H[i] += w * np.outer(a, a); b[i] += w * y * a
            if sh == 'B':
                for j in range(R[1]):
                    if dgj[j] < 48: continue
                    o = hor[j]; x = X_[:, j] @ o
                    for rr in range(1, R[0]):                                           # no hollow between belt and hem
                        fr = (cloth.ROWS[sh][rr] - cloth.ROWS[sh][rr - 1]) / (cloth.ROWS[sh][rr + 1] - cloth.ROWS[sh][rr - 1]); kink = x[rr - 1] * (1 - fr) + x[rr + 1] * fr - x[rr]
                        if kink > 0: ids = [(id_[rr - 1, j], 1.), (id_[rr, j], -(1 - fr) * 0), (id_[rr - 2, j], -(1 - fr))] if rr > 1 else [(id_[0, j], 1.)]; term([e[0] for e in ids], [e[1] for e in ids], o, kink, 3.); term([id_[rr, j]], [1.], o, -kink * .5, 1.)
                    if dgj[j] > 105:                                                    # the hem hangs, it does not flare
                        fl = x[-1] - x[-2] + 6
                        if fl > 0: term([id_[-1, j], id_[-2, j]], [1., -1.], o, -fl, 3.)
            for a_, b_, L in links:
                e = q[i, b_] - q[i, a_]; l = np.linalg.norm(e); lim = np.clip(l, .93 * L, 1.07 * L)
                if lim != l: u = e / max(l, 1e-6); term([b_, a_], [1., -1.], u, lim - l, 2.)
            off = q[i] - q0[i]; ka = np.full(nd, .06 * calm) if sh == 'B' else np.where(np.arange(nd) < 3 * R[1], 3., .3); H[i][np.diag_indices(nd)] += ka; b[i] -= ka * off.ravel()
            for a_, b_, L in links:                                                     # neighbours move together
                for ax in range(3): ia, ib = 3 * a_ + ax, 3 * b_ + ax; df = off[b_, ax] - off[a_, ax]; H[i][ia, ia] += .35 * calm; H[i][ib, ib] += .35 * calm; H[i][ia, ib] -= .35 * calm; H[i][ib, ia] -= .35 * calm; b[i][ib] -= .35 * calm * df; b[i][ia] += .35 * calm * df
            if ends is not None and i in (0, n - 1) and not (role == 'Death' and i): H[i][np.diag_indices(nd)] += 500; b[i] += 500 * (ends - q[i]).ravel()
        # time: second differences of the joint places stay small
        if loop: s_ = np.r_[np.arange(n - 1 - PAD, n - 1), np.arange(n - 1), np.arange(0, PAD)]
        else: s_ = np.arange(n)
        N = len(s_); bw = 3 * nd - 1; Ab = np.zeros((bw + 1, N * nd)); rhs = b[s_].ravel().copy(); ql = q[s_].reshape(N, nd)
        for a in range(nd):
            for e in range(a, nd): Ab[bw - (e - a), np.arange(N) * nd + e] += H[s_, a, e]
        if N > 2:
            for i in range(1, N - 1):
                dd = ql[i - 1] - 2 * ql[i] + ql[i + 1]
                for a, ca in ((i - 1, 1.), (i, -2.), (i + 1, 1.)):
                    rhs[a * nd:(a + 1) * nd] -= kt * ca * dd
                    for e, ce in ((i - 1, 1.), (i, -2.), (i + 1, 1.)):
                        if e >= a: Ab[bw - (e - a) * nd, np.arange(nd) + e * nd] += kt * ca * ce
        dx = solveh_banded(Ab, rhs, check_finite=False).reshape(N, nj, 3)
        if loop: dx = dx[PAD:PAD + n - 1]; dx = np.concatenate([dx, dx[:1]])
        if it == rounds - 1: kw = where[worst.argmin()]; log = [worst.min(), f'{worst.argmin()}, angle {np.sign(c["vb"][kw, 0]) * c["dg"][kw]:.0f} height {c["vb"][kw, 1]:.0f}, frames under 4: {(worst < 4).sum()}', gap.max(), np.linalg.norm(q - q0, axis=2).max()]; break
        if it == 0: first = worst.min()
        q = q + np.clip(dx, -30, 30) * (.9 if it < rounds - 6 else .7)
    return q, T, first, log
def job(a):
    role, src, stand = a; p, r = clip(role, False); n = len(p); out = {}; bod = []
    for i in range(n): v, nn = points(fit.skinned(m['vb'] / 1000, m['j'], m['w'], p[i], r[i]) * 1000, SB); bod.append((topelvis(v, p[i], r[i]), nn @ r[i, 0]))
    floor = [(r[i, 0].T @ Y, p[i, 0, 1] * 1000 - PEL @ (r[i, 0].T @ Y)) for i in range(n)] if role == 'Death' else None
    if floor: pass
    for sh in 'BF':
        q0, T0 = src[sh] if sh == 'B' else hung(role, p, r)
        if sh == 'B': q0, T0 = laid(role, p, r, q0, T0, bod); ob = lambda i: bod[i]
        else:
            qb, Tb = out['B'][:2]; c = CL['B']; Wk = np.einsum('ij,ijk->ik', skirt[1], WD[F[skirt[0]]])[:, c['k']]; vb = (m['vb'][F[skirt[0]]] * skirt[1][..., None]).sum(1); X = np.einsum('ij,nja->nia', Wk, qb) + np.einsum('ij,njab,ijb->nia', Wk, Tb, vb[:, None] - c['c'][None], optimize=True) + (1 - Wk.sum(1))[:, None] * vb
            n0 = points(m['vb'], skirt)[1]; Nn = unit(np.einsum('ij,njab,ib->nia', Wk, Tb, n0, optimize=True) + (1 - Wk.sum(1))[:, None] * n0); keep = (n0 * vb * [1, 0, 1]).sum(1) > 0; slid = np.zeros((n, len(vb)), bool)
            if role == 'Attack':          # where the skirt slides along the raised thigh the loincloth hangs between the legs and not over it
                for sd, sg in (('L', 1), ('R', -1)): d_ = np.einsum('ni,nij->nj', p[:, geo_J.index(f'B_{sd}_Calf')] - p[:, geo_J.index(f'B_{sd}_Thigh')], r[:, 0]); slid |= (np.degrees(np.arctan2(d_[:, 2], -d_[:, 1])) > 50)[:, None] & (vb[:, 0] * sg > 0) & (vb[:, 1] < 885)
            ob = lambda i: (np.vstack([bod[i][0], X[i][keep & ~slid[i]]]), np.vstack([bod[i][1], Nn[i][keep & ~slid[i]]]))
        e = None if stand is None or role in LOOPS else stand[sh][0][0]
        if e is not None: k = min(8, n - 1); wa = 1 - smooth(0, k, np.arange(n)); wb = smooth(n - 1 - k, n - 1, np.arange(n)) * (role != 'Death'); w = np.maximum(wa, wb)[:, None, None, None]; U, _, Vt = np.linalg.svd(T0 * (1 - w) + stand[sh][1][0] * w); T0 = U @ Vt; q0 = q0 * (1 - w[..., 0]) + e * w[..., 0]
        q, T, first, lg = solve(role, sh, q0, T0, ob, e, floor)
        if e is not None: U, _, Vt = np.linalg.svd(T * (1 - w) + stand[sh][1][0] * w); T = U @ Vt
        D = drawn(sh, q, T); out[sh] = (q, T); print(f'{role:9s} {sh} frames {n:3d}  drawn cloth to skin {first:6.1f} -> {lg[0]:5.1f} mm (f{lg[1]})  largest gap {lg[2] + 9:4.0f}  moved at most {lg[3]:4.0f}  trembling {np.linalg.norm(np.diff(D, 3, axis=0), axis=2).max() if n > 3 else 0:4.1f}', flush=True)
    return role, out
if __name__ == '__main__':
    f = np.load(P / 'work/c/cloth_fit.npz'); z = {k: f[k] for k in f}; roles = sorted({k.split('|')[0] for k in z}); src = {r_: {sh: (z[f'{r_}|{sh}|p'], z[f'{r_}|{sh}|r']) for sh in 'BF'} for r_ in roles}; want = sys.argv[1:] or [r_ for r_ in roles if r_ != 'Standing']
    if len(sys.argv) > 1 and (P / 'work/c/cloth.npz').exists(): o = np.load(P / 'work/c/cloth.npz'); z.update({k: o[k] for k in o if k in z and o[k].shape == z[k].shape})
    st = job(('Standing', src['Standing'], None))[1]; res = {'Standing': st}
    with mp.Pool(8) as pool:
        for role, o in pool.imap_unordered(job, [(k, src[k], st) for k in want if k != 'Standing']): res[role] = o
    for role, o in res.items():
        for sh in 'BF':
            q, T = o[sh]; z[f'{role}|{sh}|p'], z[f'{role}|{sh}|r'] = q, T; N = cloth.net(sh); z[f'{role}|{sh}|x'] = np.einsum('ij,nja->nia', N['W'], q) + np.einsum('ij,njab,ijb->nia', N['W'], T, N['x0'].reshape(-1, 1, 3) - N['c'][None], optimize=True) + N['W0'][:, None] * N['x0'].reshape(-1, 3)
    np.savez(P / 'work/c/cloth.npz', **z)
