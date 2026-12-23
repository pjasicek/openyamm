"""Motion helpers: rig, forward kinematics, skinning, donor retarget, hands, skirt simulation. All in numpy, world matrices, 30 fps."""
from geo import *
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf
g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par, Bp, BR, BE = g['parent'], g['pos'], g['R'], g['end']; DJ = [str(x) for x in g['donor']]; V, F_, W, part, PARTS = g['v'], g['f'], g['w'], g['part'], [str(x) for x in g['parts']]; NJ = len(NM)
FP = part[F_[:, 0]]; W4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, W4, 1); loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)]); T_ = lambda m: np.swapaxes(m, -1, -2)
def rv(a): return Ro.from_rotvec(np.asarray(a, float)).as_matrix()
def fk(R, root, off=None):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    if off: p[:, ix['Scissors']] = off['Scissors']
    return p
def skin(R, p, sel=None):
    sel = np.arange(len(V)) if sel is None else sel; A = R @ T_(BR)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); j, w = W4[sel], w4[sel]; out = np.zeros((len(R), len(sel), 3))
    for k in range(4): out += w[:, k][None, :, None] * (np.einsum('nvab,vb->nva', A[:, j[:, k]], V[sel]) + t[:, j[:, k]])
    return out
def skinn(R, sel=None):
    """the model's own vertex normals in the pose"""
    sel = np.arange(len(V)) if sel is None else sel; A = R @ T_(BR)[None]; n = np.zeros((len(R), len(sel), 3))
    for k in range(4): n += w4[sel][:, k][None, :, None] * np.einsum('nvab,vb->nva', A[:, W4[sel][:, k]], g['n'][sel])
    return n / np.linalg.norm(n, axis=2, keepdims=True)
def sel(*names): return np.where(np.isin(part, [i for i, n in enumerate(PARTS) if n in names or n.split('.')[0] in names]))[0]
def slerp(A, B, w):
    a, b = Ro.from_matrix(A), Ro.from_matrix(B); return (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * np.asarray(w)[..., None])).as_matrix()
def swing_twist(q):
    """q = swing @ twist about x"""
    r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); a = 2 * np.arctan2(r[..., 0], r[..., 3]); tw = rv(np.stack([a, 0 * a, 0 * a], -1)); return q @ T_(tw), a
def soft(a, m): return m * np.tanh(a / m)
class Donor:
    def __init__(s, file, tag, names):
        d = np.load(P / f'work/donor/{file}.npz'); s.n = [str(x) for x in d[tag + '|names']]; s.M = d[tag + '|M']; s.b = d[tag + '|rest']; s.i = {x: k for k, x in enumerate(s.n)}
    def R(s, n): m = s.M[:, s.i[n], :3, :3]; return m / np.linalg.norm(m, axis=1, keepdims=True)
    def p(s, n): return s.M[:, s.i[n], :3, 3]
    def B(s, n): m = s.b[s.i[n]][:3, :3]; return m / np.linalg.norm(m, axis=0)
SRC = json.load(open(P / 'work/sources.json'))                # her clip -> source clip; the names stay out of git
def mm9(name): return Donor('mm9', SRC[name], None)
def resample(M, n, close=False):
    """a world-matrix clip (f,J,4,4) at n frames; close: its last frame leads back to the first"""
    if close: M = np.concatenate([M, M[:1]])
    f = len(M); t = np.linspace(0, f - 1, n); o = np.zeros((n, *M.shape[1:])); o[..., 3, 3] = 1
    for j in range(M.shape[1]): m = M[:, j, :3, :3]; m = m / np.linalg.norm(m, axis=1, keepdims=True); o[:, j, :3, :3] = Slerp(np.arange(f), Ro.from_matrix(m))(t).as_matrix(); o[:, j, :3, 3] = np.c_[[np.interp(t, np.arange(f), M[:, j, c, 3]) for c in range(3)]].T
    return o
HIPK = (Bp[ix['B_L_Thigh'], 2]) / .396
def handframe(d, S_):
    """donor hand axes (along the knuckles, thumb side, across) in its own joint space"""
    h, f1, f0 = (d.b[d.i[f'Bip01 {S_} {x}']][:3, 3] for x in ('Hand', 'Finger1', 'Finger0')); a = un(f1 - h); b = f0 - h; b = un(b - a * (a @ b)); return d.B(f'Bip01 {S_} Hand').T @ np.c_[a, b, np.cross(a, b)]
def retarget(d, wrist=24., spread=0., head=0., pelvis=.5):
    n = len(d.M); R = np.zeros((n, NJ, 3, 3)); up = 0
    for i, x in enumerate(DJ):
        if x: R[:, i] = d.R(x)
    for i, x in enumerate(DJ):
        if not x: R[:, i] = R[:, par[i]] @ (BR[par[i]].T @ BR[i])
    if spread:                                             # arms away from the wide skirt, legs a little apart
        for s, S_ in ((1, 'L'), (-1, 'R')):
            q = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T @ np.array([0, 1., 0]); m = rv(-q * math.radians(spread) * s)
            for k in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand'): R[:, ix[f'B_{S_}_{k}']] = m @ R[:, ix[f'B_{S_}_{k}']]
    hands(R, d, wrist); 
    for k, a in (('B_Neck', .4), ('B_Head', 1.)): R[:, ix[k]] = rv(np.outer(np.radians(head) * a * np.ones(n), un(np.array([-1., 0, 0])))) @ R[:, ix[k]]
    follow(R); root = d.p('Scene Root'); root = (root - [0, 0, .396]) * HIPK + Bp[0]; D0 = R[:, 0] @ BR[0].T; Ds = R[:, ix['B_Spine']] @ BR[ix['B_Spine']].T; k = np.broadcast_to(pelvis, n); D1 = slerp(D0, Ds, k); c = np.array([0, -.012, .64]) - Bp[0]; R[:, 0] = D1 @ BR[0]; root = root + np.einsum('nab,b->na', D0 - D1, c); return R, root
def hands(R, d=None, wrist=24., want=None):
    """hand from the donor's hand in our own axes; the wrist bends sideways at most `wrist` degrees, the roll goes to the twist joint"""
    for S_ in 'LR':
        f, t, h = (ix[f'B_{S_}_{k}'] for k in ('Forearm', 'ForearmTwist', 'Hand')); H = want[S_] if want and S_ in want else (d.R(f'Bip01 {S_} Hand') @ handframe(d, S_) if d else R[:, h].copy()); set_hand(R, S_, H, wrist)
def set_hand(R, S_, H, wrist=24.):
    f, t, h = (ix[f'B_{S_}_{k}'] for k in ('Forearm', 'ForearmTwist', 'Hand')); N_ = BR[f].T @ BR[h]; dev = T_(R[:, f]) @ H @ N_.T; sw, a = swing_twist(dev); a = np.unwrap(a); a -= 2 * math.pi * round(float(np.median(a)) / 2 / math.pi); a = soft(a, math.radians(95)); v = Ro.from_matrix(sw).as_rotvec(); m = np.linalg.norm(v, axis=1); v = v * (soft(m, math.radians(wrist)) / np.maximum(m, 1e-6))[:, None]; x = np.c_[a, 0 * a, 0 * a]; R[:, h] = R[:, f] @ rv(v) @ rv(x) @ N_; R[:, t] = R[:, f] @ rv(x * .75)
    u = ix[f'B_{S_}_UpperArm']; R[:, ix[f'B_{S_}_UpperArmTwist']] = R[:, u] @ rv(np.c_[-.5 * uptwist(R, S_), 0 * a, 0 * a])
def uptwist(R, S_):
    u, c = ix[f'B_{S_}_UpperArm'], par[ix[f'B_{S_}_UpperArm']]; _, a = swing_twist(T_(R[:, u]) @ T_(R[:, c] @ T_(BR[c]) @ BR[u])); a = np.unwrap(-a); return a - 2 * math.pi * round(float(a[0]) / 2 / math.pi)
FN = ('Thumb', 'Index', 'Middle', 'Ring', 'Little')
def fingers(R, S_, curl, thumb=None):
    """curl (n or scalar, per finger: [thumb1, thumb2, base, tip]) in degrees towards the palm, from the rest shape"""
    s = 1 if S_ == 'L' else -1; h = ix[f'B_{S_}_Hand']; Hr = BR[h]; d, a = Hr[:, 0], Hr[:, 1]; palm = s * np.cross(d, a)
    for k, fn in enumerate(FN):
        i, j = ix[f'B_{S_}_{fn}1'], ix[f'B_{S_}_{fn}2']; v = un(Bp[j] - Bp[i])
        if fn == 'Thumb': ax = un(np.cross(v, un(palm * .8 - a * .6))); c1, c2 = curl[0], curl[1]
        else: ax = un(np.cross(v, palm)); c1, c2 = curl[2], curl[3]
        n = len(R); a2 = ax; e2 = ax
        if fn == 'Thumb' and thumb: ax = un(np.cross(v, un(d * .50 + palm * .42 - a * .75))); v2 = rv(ax * math.radians(thumb[0])) @ v; a2 = un(np.cross(v2, un(d * .15 - palm * .10 - a * .95)))
        q1 = rv(np.outer(np.broadcast_to(np.radians(c1), n), ax)); q2 = rv(np.outer(np.broadcast_to(np.radians(c2), n), a2))
        if fn == 'Thumb' and thumb: e1 = un(np.cross(v, un(palm * .8 - a * .6))); q1 = rv(np.outer(thumb[2] * math.radians(thumb[0]), ax)) @ rv(np.outer(np.broadcast_to(np.radians(c1), n), e1)); q2 = rv(np.outer(thumb[2] * math.radians(thumb[1]), a2)); e2 = None; q2 = q2 @ q1 @ rv(np.outer(np.broadcast_to(np.radians(c2), n), e1)) @ T_(q1)
        D_ = R[:, h] @ T_(Hr); R[:, i] = D_ @ q1 @ BR[i]; R[:, j] = D_ @ (q1 @ q2 if a2 is e2 else q2 @ q1) @ BR[j]
RELAX = (6, 10, 10, 16)
def follow(R):
    for S_ in 'LR': fingers(R, S_, RELAX)
CAP = [('Thigh', 'Calf', .092, .080), ('Calf', 'Foot', .078, .062), ('Foot', 'Toe0', .060, .060)]
SK = np.array([[ix[f'Skirt{c:02d}_{k}'] for k in range(4)] for c in range(12)]); SN = np.concatenate([Bp[SK], BE[SK[:, 3]][:, None]], 1)          # nodes at rest (12,5,3)
def samples():
    o = []
    for c in range(12):
        for u in (0, .25, .5, .75):
            for v in np.arange(2.0, 16.01) / 4: k = min(int(v), 3); f = v - k; w = np.zeros((12, 5)); w[c, k] += (1 - u) * (1 - f); w[c, k + 1] += (1 - u) * f; w[(c + 1) % 12, k] += u * (1 - f); w[(c + 1) % 12, k + 1] += u * f; o.append(w)
    return np.array(o)
SM = samples().reshape(-1, 60)
def skirt(R, root, loop=False, drop=None, S=5, fl=.016, ft=0.):
    """Verlet nodes for the 12 chains: gravity, drag, a weak memory of the cut, neighbours keep their distance, legs push along the chain's own outward direction, floor."""
    n = len(R); p = fk(R, root); D_ = R[:, 0] @ BR[0].T; rest = SN; tgt = np.einsum('nab,ckb->ncka', D_, rest - Bp[0]) + p[:, 0][:, None, None]; out = rest[:, :, :].copy(); ce = rest.copy(); ce[..., 0] = 0; ce[..., 1] = -.03; out = un(rest - ce); O_ = np.einsum('nab,ckb->ncka', D_, out); L = np.linalg.norm(np.diff(rest, axis=1), axis=2); Lr = np.linalg.norm(np.roll(rest, -1, 0) - rest, axis=2); order = list(range(n - 1)) * 3 + [n - 1] if loop else [0] * 20 + list(range(n)); dt = 1 / 30 / S; x = tgt[order[0]].copy(); xo = x.copy(); res = np.zeros((n, 12, 5, 3)); mem = np.array([1, .10, .055, .035, .030]); up = D_[:, :, 2]
    caps = []
    for S_ in 'LR':
        for a, b, r0, r1 in CAP:
            A = p[:, ix[f'B_{S_}_{a}']]; B = p[:, ix[f'B_{S_}_{b}']]
            if b == 'Toe0': q_ = un(B - A); A, B = A - q_ * .02, A + (B - A) + np.einsum('nab,b->na', R[:, ix[f'B_{S_}_Toe0']] @ BR[ix[f'B_{S_}_Toe0']].T, np.array([0, -.085, .02]))
            caps.append((A, B, r0 + .028, r1 + .028))
        k = ix[f'B_{S_}_Foot']; E = R[:, k] @ BR[k].T; hl = p[:, k] + np.einsum('nab,b->na', E, np.array([0, .022, -.048])); tp = p[:, k] + np.einsum('nab,b->na', E, np.array([.02 * (1 if S_ == 'L' else -1), -.12, -.055])); caps.append((hl, tp, .090 + ft, .082 + ft))
    def solve(x, f0, f1, u):
        T = tgt[f0] * (1 - u) + tgt[f1] * u; od = un(SM @ O_[f1].reshape(60, 3))
        for it in range(8):
            x[:, 0] = T[:, 0]
            for k in range(4):
                e = x[:, k + 1] - x[:, k]; l = np.linalg.norm(e, axis=1); c = (e * ((l - L[:, k]) / np.maximum(l, 1e-6))[:, None]); w = 1. if k == 0 else .5; x[:, k + 1] -= c * w; x[:, k] += c * (1 - w)
            for k in range(1, 5):
                e = np.roll(x[:, k], -1, 0) - x[:, k]; l = np.linalg.norm(e, axis=1); q = np.clip(l, Lr[:, k] * .72, Lr[:, k] * 1.06); c = e * ((l - q) / np.maximum(l, 1e-6) * .5)[:, None]; x[:, k] += c; x[:, k] -= np.roll(c, 1, 0)
            for A, B, r0, r1 in caps:
                a = A[f0] * (1 - u) + A[f1] * u; b = B[f0] * (1 - u) + B[f1] * u; ab = b - a
                X = SM @ x.reshape(60, 3); q = np.clip(((X - a) @ ab) / (ab @ ab), 0, 1); e = X - a - ab * q[:, None]; r = r0 + (r1 - r0) * q; dn = (e * od).sum(1); la = np.linalg.norm(e - od * dn[:, None], axis=1); need = np.where(la < r, np.sqrt(np.maximum(r * r - la * la, 0)) - dn, 0); need = np.where((need > 0) & (need < .5), need, 0)
                if need.any(): num = (SM.T @ (od * need[:, None])).reshape(12, 5, 3); den = (SM.T @ (need > 0)).reshape(12, 5); x += (num / np.maximum(den, .30)[..., None] * 1.15) * (np.arange(5) > 0)[None, :, None]
            x[:, 1:, 2] = np.maximum(x[:, 1:, 2], fl)
        return x
    pr = order[0]
    for c, f in enumerate(order):
        for s in range(S):
            u = (s + 1) / S; T = tgt[pr] * (1 - u) + tgt[f] * u; v = (x - xo) * .90; xn = x + v + np.array([0, 0, -9.8]) * dt * dt; xn += (T - xn) * np.minimum(mem * (1 if drop is None else drop[f]), 1)[None, :, None]; xo = x.copy(); x = solve(xn, pr, f, u); xo += (x - xn) * .35
        res[f] = x; pr = f if not (loop and f == n - 1) else 0
    res = gf(res[:-1], 1.2, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(res, 1.0, axis=0, mode='nearest')
    for f in range(n): res[f] = solve(res[f].copy(), f, f, 1.)
    if loop: res[-1] = res[0]
    for c in range(12):
        prv = D_
        for k in range(4):
            i = SK[c, k]; b = prv @ BR[i]; d = un(res[:, c, k + 1] - res[:, c, k]); v = np.cross(b[:, :, 0], d); cs = (b[:, :, 0] * d).sum(1); ang = np.arctan2(np.linalg.norm(v, axis=1), cs); q = rv(un(v) * ang[:, None]); R[:, i] = q @ b; prv = q @ prv
    for S_ in 'LR':
        for k in (0, 1): i = ix[f'BowTail{S_}_{k}']; R[:, i] = R[:, SK[6, k + (k > 0)]] @ BR[SK[6, k + (k > 0)]].T @ BR[i]
    return R, res
def loc_pts(i): return np.array([[x, 0, 0] for x in np.linspace(.12, 1, 7) * np.linalg.norm(BE[i] - Bp[i])])
def pocketed(R, p):
    """scissors as the pocket carries them"""
    k = sel('Pocket'); w = W[k].mean(0); A = np.einsum('j,njab->nab', w, R @ T_(BR)[None]); t = np.einsum('j,nja->na', w, p - np.einsum('njab,jb->nja', R @ T_(BR)[None], Bp)); u, _, vt = np.linalg.svd(A); q = u @ vt; c = V[k].mean(0); s = ix['Scissors']; return q @ BR[s], np.einsum('nab,b->na', A, c) + t + np.einsum('nab,b->na', q, Bp[s] - c)
_b = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith('Sleeve')]) & (np.linalg.norm(V - np.array([.190, -.020, 1.258]) * np.c_[np.sign(V[:, 0]), np.ones((len(V), 2))], axis=1) < .093)
CH = F_[np.isin(FP, [i for i, n in enumerate(PARTS) if n in ('Bodice', 'Frill') or n.startswith('Sleeve')]) & ~_b[F_].any(1)]; CS = F_[FP == PARTS.index('Skin')]
def ringlets(R, loop, share=.65, lim=24, root=None, name=''):
    h = R[:, ix['B_Head']] @ BR[ix['B_Head']].T
    for a in 'FB':
        for S_ in 'LR':
            i = ix[f'Ringlet{a}{S_}']; b = h @ BR[i]; d = b[:, :, 0]; g_ = un(d * (1 - share) + np.array([0, 0, -1.]) * share); g_ = gf(g_, 2.2, axis=0, mode='wrap' if loop else 'nearest'); g_ = un(g_); v = np.cross(d, g_); an = np.arcsin(np.clip(np.linalg.norm(v, axis=1), 0, 1)); R[:, i] = rv(un(v) * soft(an, math.radians(lim))[:, None]) @ b
    if root is None: return
    us = np.unique(CH); m_ = np.full(len(V), -1); m_[us] = np.arange(len(us)); p = fk(R, root); X = skin(R, p, us); TT = [Tree(x, m_[CH]) for x in X]; uk = np.unique(CS); mk = np.full(len(V), -1); mk[uk] = np.arange(len(uk)); TK = [Tree(x, mk[CS]) for x in skin(R, p, uk)]; T0 = Tree(V[uk], mk[CS])
    def signed(T, Y, far=.12): d, k, q, _, _ = T.near(Y, far); ok = d < far * .95; return np.where(ok, np.sign(((Y - q) * T.fn[k]).sum(1)) * np.minimum(d, far), far)
    for a in 'FB':
        for s, S_ in ((1, 'L'), (-1, 'R')):
            i = ix[f'Ringlet{a}{S_}']; c = loc_pts(i); n = len(R); got = np.zeros((n, 3)); prv = np.zeros(3); ring = np.linspace(0, 2 * math.pi, 14, endpoint=False); cand = np.vstack([np.zeros((1, 3))] + [np.c_[np.cos(ring), np.sin(ring), 0 * ring] * math.radians(g_) for g_ in range(6, 121, 6)]); CLR = .019; ck = np.minimum(signed(T0, Bp[i] + (BR[i] @ c[1:].T).T) - .002, .017)
            passes = [(f, None) for f in [*range(n)] * (2 if loop else 1)] + [(f, 1) for f in range(n)] + [(f, 2) for f in range(n)]; ref = got
            for f, ps in passes:                                     # turn vectors across the curl's own axis, in the head's frame
                if ps and f == 0: ref = gf(got, 1.2, axis=0, mode='wrap' if loop else 'nearest')
                if ps: prv = ref[f]
                bx = R[f, i] @ np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); vec = cand @ bx.T; vec = np.vstack([vec, h[f] @ prv]); Y = p[f, i] + np.einsum('kab,mb->kma', rv(vec) @ R[f, i], c[1:]); Y = Y.reshape(-1, 3); sd = np.minimum(signed(TT[f], Y).reshape(len(vec), -1), signed(TK[f], Y).reshape(len(vec), -1) + CLR - ck).min(1); cost = np.linalg.norm(vec, axis=1) + 1.1 * np.linalg.norm(vec @ h[f] - prv, axis=1) + 220 * np.maximum(CLR - sd, 0); m = cost.argmin(); prv = h[f].T @ vec[m]; got[f] = prv
            got = gf(got, .7, axis=0, mode='wrap' if loop else 'nearest'); R[:, i] = rv(np.einsum('nab,nb->na', h, got)) @ R[:, i]; ends(R, i, name)
def ends(R, i, name):
    # a ringlet starts and ends every non-looping clip as the standing pose has it, against the head
    if name in ('Standing', 'Walking', 'Running'): return
    S = np.load(P / 'work/c_Standing.npz')['R'][0]; h = ix['B_Head']; n = len(R); u = np.arange(n); w = 1 - ss(0, 4, u); w = w if name == "Death" else np.maximum(w, 1 - ss(0, 4, n - 1 - u)); R[:, i] = slerp(R[:, i], R[:, h] @ (S[h].T @ S[i]), w)
def tails(R, root, z=.010):
    for S_ in 'LR':
        for k in (0, 1): i = ix[f'BowTail{S_}_{k}']; p = fk(R, root)[:, i]; e = p + np.einsum('nab,b->na', R[:, i] @ BR[i].T, BE[i] - Bp[i]); n = e.copy(); n[:, 2] = np.maximum(n[:, 2], z); m = n[:, 2] > e[:, 2]; aim(R, i, un(e - p), np.where(m[:, None], un(n - p), un(e - p)))
SOLE = sel('Shoe')
def ground(R, root, mode='feet', sig=1.):
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root = root.copy(); root[:, 2] -= gf(z, sig, mode='wrap' if mode == 'loop' else 'nearest') if mode != 'low' else np.percentile(z, 4); return root
CL, WHO = {}, {}; import os; DBG = 'DBG' in os.environ
def triad(d, n): n = un(n - d * (n * d).sum(-1, keepdims=True)); return np.stack([d, n, np.cross(d, n)], -1)
def ik(a, c, l1, l2, pole, soften=True):
    """elbow for shoulder a, wrist c (both n,3); returns elbow, reachable wrist"""
    v = c - a; d = np.linalg.norm(v, axis=1); dm = (l1 + l2) * .992; d2 = np.where(d > dm * .9, dm - (dm * .1) * np.exp(-(d - dm * .9) / (dm * .1)), d) if soften else np.minimum(d, (l1 + l2) * .9999); u = v / d[:, None]; c = a + u * d2[:, None]; x = (l1 ** 2 - l2 ** 2 + d2 ** 2) / 2 / d2; h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 1e-8)); q = pole - u * (pole * u).sum(1)[:, None]; return a + u * x[:, None] + un(q) * h[:, None], c
def aim(R, i, old, new):
    """turn bone i by the smallest rotation that takes direction old to new"""
    v = np.cross(old, new); an = np.arctan2(np.linalg.norm(v, axis=1), (old * new).sum(1)); q = rv(un(v + 1e-12) * an[:, None]); R[:, i] = q @ R[:, i]; return q
def plant(R, root, S0, s0, step=None):
    """feet stay where the standing pose has them; step: {'R': (forward metres, lift metres)} per frame. Straight-line legs would lock, so the reach is soft."""
    p0 = fk(S0[None], s0[None])[0]; p = fk(R, root); n = len(R)
    for S_ in 'LR':
        i, j, k, l = (ix[f'B_{S_}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); t = np.repeat(p0[k][None], n, 0).copy()
        if step and S_ in step: t[:, 1] += step[S_][0]; t[:, 2] += step[S_][1]
        l1, l2 = np.linalg.norm(p0[j] - p0[i]), np.linalg.norm(p0[k] - p0[j]); pole = p0[j] - (p0[i] + p0[k]) / 2; pole = pole if np.linalg.norm(pole[:2]) > 1e-4 else np.array([0, -1., 0]); dm = l1 + l2; v = t - p[:, i]; d = np.linalg.norm(v, axis=1); d2 = np.minimum(d, dm * .99999); u = v / d[:, None]; x = (l1 ** 2 - l2 ** 2 + d2 ** 2) / 2 / d2; h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 1e-9)); q = un(pole[None] - u * (u @ pole)[:, None]); b = p[:, i] + u * x[:, None] + q * h[:, None]; c = p[:, i] + u * d2[:, None]
        for b0, a0, new, bone in ((p0[j], p0[i], un(b - p[:, i]), i), (p0[k], p0[j], un(c - b), j)): X = S0[bone] @ BR[bone].T @ np.array([1., 0, 0]); R[:, bone] = triad(new, np.repeat(X[None], n, 0)) @ triad(un(b0 - a0), X).T @ S0[bone]
        R[:, k] = S0[k]; R[:, l] = S0[l]
    return R
nF = np.cross(V[F_[:, 1]] - V[F_[:, 0]], V[F_[:, 2]] - V[F_[:, 0]]); cF = V[F_].mean(1); rad = cF - np.array([0, -.03, 0]); rad[:, 2] = 0; NEAR = (np.abs(cF[:, 0] - .165) < .090) & (cF[:, 2] > .83) & (cF[:, 2] < 1.10) & (cF[:, 1] < -.10); DS_ = np.isin(FP, [i for i, n in enumerate(PARTS) if n in ('Bodice', 'Frill', 'Skirt', 'Apron', 'Band', 'Pocket', 'Bow')]) & ((nF * rad).sum(1) > 0); DRESS = F_[DS_]; fm = NEAR[DS_] * 1.
def clear_arm(R, root, S_, wt=1., margin=.005, it=7, extra=None, mode='nearest'):
    """push the hand, cuff and lower sleeve off the dress: the wrist moves out along the dress normal, smoothed over time, elbow by IK, hand keeps its direction"""
    u, ut, f, ft, h = (ix[f'B_{S_}_{k}'] for k in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')); sl = sel('Sleeve.' + S_); sl = sl[W[sl][:, [f, ft]].sum(1) > .6]; K = np.concatenate([sel('Hand.' + S_), sel('Cuff.' + S_), sl]); al = np.r_[np.full(len(sel('Hand.' + S_)), margin), np.full(len(sel('Cuff.' + S_)), CUFFM[0]), np.full(len(sl), -SLEEVE[0])]; l1, l2 = np.linalg.norm(Bp[f] - Bp[u]), np.linalg.norm(Bp[h] - Bp[f]); fs = DRESS if extra is None else np.vstack([DRESS, extra]); used = np.unique(fs); m_ = np.full(len(V), -1); m_[used] = np.arange(len(used)); X = skin(R, fk(R, root), used); TT = [Tree(x, m_[fs]) for x in X]; tot = np.zeros((len(R), 3)); first = 0
    for r in range(it):
        p = fk(R, root); Y = skin(R, p, K); push = np.zeros((len(R), 3))
        for n in range(len(R)):
            T = TT[n]; d, i, q, _, _ = T.near(Y[n], .12); dn = ((Y[n] - q) * T.fn[i]).sum(1); on = np.abs(dn) > d * .75; dep = np.where((d < .07) & on, al + (fm[i] * FM[0] if S_ == 'L' else 0) - dn, 0); m = dep.argmax()
            if dep[m] > .0005: push[n] = T.fn[i[m]] * dep[m]; WHO[n] = PARTS[part[K[m]]] + '>' + PARTS[part[used[T.f[i[m], 0]]]]
        if not push.any(): break
        if DBG: print('   push', r, {n: (round(float(np.linalg.norm(push[n]) * 1000)), WHO[n]) for n in range(len(R)) if push[n].any()})
        first = max(first, np.linalg.norm(push, axis=1).max()); a = np.linalg.norm(push, axis=1); w = np.maximum(gf((a > 0) * 1., 1.6, mode=mode), 1e-6); sm = gf(push, 1.6, axis=0, mode=mode); sm = np.where((a > 0)[:, None], push * .55 + sm * .45, sm); sm = sm * (wt if np.isscalar(wt) else wt[:, None]); sh, el, wr = p[:, u], p[:, f], p[:, h]; e, c = ik(sh, wr + sm, l1, l2, el - (sh + wr) / 2, False)
        aim(R, u, un(el - sh), un(e - sh)); q = R[:, f].copy(); aim(R, f, un(wr - el), un(c - e)); Q_ = R[:, f] @ T_(q); q = Q_ @ T_(np.repeat(np.eye(3)[None], len(R), 0)); R[:, ft] = Q_ @ R[:, ft]; R[:, ut] = R[:, u] @ (T_(BR[u]) @ BR[ut]) if False else R[:, ut]
        s = 1; R[:, ut] = R[:, u] @ rv(np.c_[-.5 * uptwist(R, S_), np.zeros((len(R), 2))])
    p = fk(R, root); return first
FM = [.04]; SLEEVE = [.045]; CUFFM = [-.008]
def arms(R, root, name, which='LR', loop=False):
    SLEEVE[0] = .060 if name == 'Attack' and which == 'R' else .045
    CUFFM[0] = .004 if name == 'Attack' and which == 'R' else -.008                # the reaching cuff stays off the dress, the hanging ones may rest on it
    FM[0] = .085 if name == 'Fidget3' else .04
    s = []
    for S_ in which:
        hd = {k: T_(R[:, ix[f'B_{S_}_Hand']]) @ R[:, ix[k]] for k in NM if any(k == f'B_{S_}_{f}{j}' for f in FN for j in '12')}; n = len(R); u = np.arange(n); a = clear_arm(R, root, S_, 1. if loop else np.maximum(ss(0, 5, u) * ss(0, 5, n - 1 - u), float(name == 'Death') * ss(0, 5, u)), mode='wrap' if loop else 'nearest'); s.append(f'{S_} {a * 1000:.0f}')
        for k, q in hd.items(): R[:, ix[k]] = R[:, ix[f'B_{S_}_Hand']] @ q
    print('  arm pushed off the dress, first mm:', name, *s)
def put(name, R, root, loop=False, drop=None, hold=None):
    """last step of every clip: cloth, ringlets, scissors (hold: share in the hand, its world pose), then stored"""
    if loop: R[-1], root[-1] = R[0], root[0]
    R, nodes = skirt(R, root, loop, drop, fl=dict(Death=.052, Running=.036, Walking=.022).get(name, .016), ft=dict(Running=.045, Walking=.020).get(name, 0.)); arms(R, root, name, loop=loop); ringlets(R, loop, root=root, name=name); tails(R, root); p = fk(R, root); q, t = pocketed(R, p); lo_ = t - q[:, :, 2] * .138; q = (rv([math.radians(dict(Running=7, Walking=4)[name]), 0, 0]) @ q) if name in ('Running', 'Walking') else q; t = lo_ + q[:, :, 2] * .138; n_ = np.arange(len(R)); t = t - q[:, :, 1] * (.009 * ss(8, 13, n_) * (1 - ss(19, 24, n_)) * (name == 'Death'))[:, None]; s = ix['Scissors']
    if hold: w, hq, ht = hold; q = slerp(q, hq, w); t = t * (1 - w[:, None]) + ht * w[:, None]
    R[:, s], p[:, s] = q, t; CL[name + '|R'], CL[name + '|p'] = R, p
