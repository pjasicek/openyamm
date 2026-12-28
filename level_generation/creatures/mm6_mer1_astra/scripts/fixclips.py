"""Claude round: repairs of the finished clips for the new body, then all clips into work/clips_claude.npz. Source is always work/approved.npz (never changed) plus work/attack_claude_M.npy (blow.py).
Skirt outside the wider boots in every clip; Death: shorter kneel, faster fall, sinking head; Death and Dead: boots on the floor; Standing: breath and weight shift. Clips that are not touched are copied bit for bit."""
from motion import *
nrm = lambda a: a / np.linalg.norm(a, axis=-1, keepdims=True); src = np.load(P / 'work/approved.npz'); ix = {k: i for i, k in enumerate(names)}; SK = [k for k in names if k.startswith('Skirt')]; BP = np.array(list(pos.values()))
ORD = []
def first(k):
    if k not in ORD:
        if par[k] is not None: first(par[k])
        ORD.append(k)
[first(k) for k in names]
import newbones, clutch; OUTW = 34.      # final review 2: resting palms turned towards the viewer, degrees
def resting(M):                                            # how far each hand is at rest: 1 near its place beside the hip
    H = {s: np.array([m[ix['Spine2'], :3, :3].T @ (m[ix[s + '_Hand'], :3, 3] - m[ix['Spine2'], :3, 3]) for m in M]) for s in 'RL'}; return [{s: float(np.exp(-(np.linalg.norm(H[s][i] - H[s][0]) / 70.) ** 2)) for s in 'RL'} for i in range(len(M))]
def world(role, plain=False):
    n = len(src[role + '_0']); g = np.tile(np.eye(4), (n, len(names), 1, 1))
    for k in ORD:                                          # parents first: the list of joints is not in that order
        i = ix[k]; L = np.tile(np.eye(4), (n, 1, 1)); (L.__setitem__((slice(None), slice(0, 3), 3), src[f'{role}_{2 * i}']), L.__setitem__((slice(None), slice(0, 3), slice(0, 3)), Rot.from_quat(src[f'{role}_{2 * i + 1}']).as_matrix())) if f'{role}_{2 * i}' in src.files else L.__setitem__((slice(None), slice(0, 3), 3), (pos[k] - pos[par[k]]) @ C * .001); g[:, i] = L if par[k] is None else g[:, ix[par[k]]] @ L
    M = np.tile(np.eye(4), (n, len(names), 1, 1)); M[:, :, :3, :3] = np.einsum('ab,fnbc,cd->fnad', C, g[:, :, :3, :3], C.T); M[:, :, :3, 3] = g[:, :, :3, 3] @ C.T * 1000; return M if plain else newbones.refinger(M, names, pos, STAND_OLD)
def local(M):
    g = np.tile(np.eye(4), (len(M), len(names), 1, 1)); g[:, :, :3, :3] = np.einsum('ab,fnbc,cd->fnad', C.T, M[:, :, :3, :3], C); g[:, :, :3, 3] = M[:, :, :3, 3] @ C * .001; o = []
    for i, k in enumerate(names):
        L = g[:, i] if par[k] is None else np.linalg.inv(g[:, ix[par[k]]]) @ g[:, i]; q = Rot.from_matrix(L[:, :3, :3]).as_quat()
        for a in range(1, len(q)): q[a] *= 1 if q[a] @ q[a - 1] >= 0 else -1
        o += [L[:, :3, 3], q]
    return o
def retime(M, tm):                                         # the clip at other times, positions and rotations between the frames
    lo = np.clip(tm.astype(int), 0, len(M) - 2); a = tm - lo; D = np.empty((len(tm),) + M.shape[1:])
    for i in range(len(tm)): D[i] = M[lo[i]]; D[i, :, :3, 3] = M[lo[i], :, :3, 3] * (1 - a[i]) + M[lo[i] + 1, :, :3, 3] * a[i]; rel = Rot.from_matrix(M[lo[i] + 1, :, :3, :3] @ M[lo[i], :, :3, :3].transpose(0, 2, 1)).as_rotvec(); D[i, :, :3, :3] = Rot.from_rotvec(rel * a[i]).as_matrix() @ M[lo[i], :, :3, :3]
    return D
def posed(m): h = m.copy(); h[:, :3, 3] -= np.einsum('iab,ib->ia', h[:, :3, :3], BP); return skin(h)
STAND_OLD = world('Standing', True)[0]
def need(m, gap=12):
    o = []; J_ = lambda k: m[ix[k], :3, 3]
    for k in SK:
        a = int(k[5:].split('_')[0]) * pi / 6; dv = np.array([sin(a), -cos(a), 0]); p = J_(k); h = -1e9
        for b in ('L_', 'R_'):
            pts = [J_(b + 'Thigh'), J_(b + 'Calf'), J_(b + 'Foot')]; rr = [114, 101, 88]
            for A_, B_, r0, r1 in ((pts[0], pts[1], rr[0], rr[1]), (pts[1], pts[2], rr[1], rr[2])):
                for q in np.linspace(0, 1, 9): c = A_ + (B_ - A_) * q; h = max(h, c @ dv + r0 + (r1 - r0) * q) if p[2] - 90 < c[2] < p[2] + 60 else h
        o.append(h + gap - p @ dv)
    return np.array(o)
stand = world('Standing'); clutch.palms_out(stand, OUTW); stand = stand[0]; n0 = np.maximum(need(stand), 0)
def skirt(M, wrap=False, w=None, cap=95):
    n = np.clip(np.array([need(m) for m in M]) - n0, 0, cap); n = n if w is None else n * w[:, None]
    n = n.reshape(len(n), 12, 3); n[:, :, 2] = np.maximum(n[:, :, 2], .85 * n[:, :, 1]); n = n.reshape(len(n), 36)      # below the knee the cloth hangs, it does not run back to the shin
    if wrap: n[:-1] = gaussian_filter1d(n[:-1], 1.1, axis=0, mode='wrap'); n[-1] = n[0]
    else: n = gaussian_filter1d(n, 1.1, axis=0, mode='nearest') * np.minimum(1, np.arange(len(M)) / 3)[:, None]
    for a_, k in enumerate(SK): a = int(k[5:].split('_')[0]) * pi / 6; M[:, ix[k], :3, 3] += np.array([sin(a), -cos(a), 0]) * n[:, a_, None]
    return round(float(n.max()), 1)
def bow(M, hem=1.0, top=.52):
    """Stop C2: over a knee the cloth is one round bow. The knee pushed only the middle joint of a panel out: a corner there, and the cloth ran back to the shin below it. Now the joint above takes a share of the push and the joint below at least as much, so the cloth hangs from the knee."""
    p = ix['Pelvis']; most = 0; rb = np.flatnonzero(lab == 'Robe')[:540].reshape(15, 36)
    for m in M:
        f = m[p, :3, 1] * [1, 1, 0]; Rz = Z(np.degrees(np.arctan2(-f[0], f[1])))
        for k in range(12):
            a = k * pi / 6; dv = Rz @ np.array([sin(a), -cos(a), 0]); js = [ix[f'Skirt{k}_{l}'] for l in range(3)]; d = [(m[j, :3, 3] - m[p, :3, 3] - Rz @ (pos[f'Skirt{k}_{l}'] - pos['Pelvis'])) @ dv for l, j in enumerate(js)]
            if d[1] <= 0: continue
            for l, want in ((0, top * d[1]), (2, hem * d[1])):
                if want > d[l]: m[js[l], :3, 3] += dv * (want - d[l]); most = max(most, want - d[l])
        for _ in range(3):                                 # and measured on the cloth itself: the hem no further back than the bow of the knee
            w = posed(m)[rb]; add = np.zeros(12)
            for k in range(12):
                a = k * pi / 6; dv = Rz @ np.array([sin(a), -cos(a), 0]); r = w[:, 3 * k] @ dv; r0 = V[rb[:, 3 * k]] @ np.array([sin(a), -cos(a), 0]); q = r - r0; d1 = (m[ix[f'Skirt{k}_1'], :3, 3] - m[p, :3, 3] - Rz @ (pos[f'Skirt{k}_1'] - pos['Pelvis'])) @ dv; add[k] = max(0, q[4:7].max() + 3 - q[8:11].min()) * float(np.clip((d1 - 8) / 40, 0, 1))
            add = np.maximum(add, .5 * (np.roll(add, 1) + np.roll(add, -1)) * .8)
            for k in range(12): a = k * pi / 6; m[ix[f'Skirt{k}_2'], :3, 3] += Rz @ np.array([sin(a), -cos(a), 0]) * add[k]
    return round(float(most), 1)
def clear(M, wrap=False, on=None, gap=3., rounds=14, floor=False):
    """Stop C2: what is left of cloth inside a boot, measured on the faces as legs.py does it, goes out by the shortest way; the 36 joints of the skirt share the move so that neighbours go along."""
    rb = np.flatnonzero(lab == 'Robe')[:540]; row = np.full(len(lab), -1); row[rb] = np.repeat(np.arange(15), 36); out_ = F[(lab[F] == 'Robe').all(1)]; out_ = out_[(row[out_].max(1) <= 11) & (row[out_].min(1) >= 0)]; g = np.array([(a / 4, b / 4, 1 - (a + b) / 4) for a in range(5) for b in range(5 - a)]); jk = [ix[k] for k in SK]; col = {j: a for a, j in enumerate(jk)}; WV = np.zeros((len(lab), 36))
    for c in range(pt_.J.shape[1]):
        for i in rb:
            if pt_.J[i, c] in col: WV[i, col[pt_.J[i, c]]] += pt_.W[i, c]
    B_ = np.einsum('gk,fkj->gfj', g, WV[out_]).reshape(-1, 36); L_ = np.zeros((36, 36))
    for k in range(12):
        for l in range(3):
            for o in ([((k + 1) % 12) * 3 + l] + ([k * 3 + l + 1] if l < 2 else [])): i = k * 3 + l; L_[i, i] += 1; L_[o, o] += 1; L_[i, o] -= 1; L_[o, i] -= 1
    bt = {b: F[(lab[F] == b).all(1)] for b in ('L_Boot', 'R_Boot')}; tot = np.zeros((len(M), 36, 3)); first_ = last_ = 0
    for it in range(rounds):
        add = np.zeros_like(tot); worst = 0
        for i, m in enumerate(M):
            if on is not None and on[i] <= 0: continue
            h = m.copy(); h[jk, :3, 3] += tot[i]; w = posed(h); p = np.einsum('gk,fkc->gfc', g, w[out_]).reshape(-1, 3); A_, y_ = [], []
            for b, f_ in bt.items():
                t = Tr_(w * .001, f_); d, _, q, _, n_ = t.near(p * .001); d = d * 1000; q = q * 1000; s = np.where(((p - q) * n_).sum(1) < 0, -d, d); c = np.flatnonzero(s < gap); c = c[(s[c] > 0) | t.inside(p[c] * .001)]
                if not len(c): continue
                worst = max(worst, float(-s[c].min())); c = c[np.argsort(s[c])[:400]]; n = np.where((s[c] < -.2)[:, None], (q[c] - p[c]) / np.maximum(d[c], 1e-6)[:, None], n_[c]); A_.append((B_[c][:, :, None] * n[:, None, :]).reshape(len(c), 108)); y_.append(gap - s[c])
            if floor:
                z = w[rb, 2]; c = np.flatnonzero(z < 1.5)
                if len(c): A_.append((WV[rb[c]][:, :, None] * np.array([0, 0, 1.])).reshape(len(c), 108)); y_.append(1.5 - z[c])
            if not A_: continue
            A_, y_ = np.vstack(A_), np.concatenate(y_); K = np.kron(np.eye(36) * .02 + L_ * .05, np.eye(3)) * max(1, len(y_) / 60); add[i] = np.linalg.solve(A_.T @ A_ + K, A_.T @ y_).reshape(36, 3)
        first_ = first_ or worst; last_ = worst
        if worst < 1.: break
        if wrap: add[:-1] = gaussian_filter1d(add[:-1], .8, axis=0, mode='wrap'); add[-1] = add[0]
        else: add = gaussian_filter1d(add, .8, axis=0, mode='nearest')
        tot += add * 1.1 * (1 if on is None else np.asarray(on)[:, None, None])
    T_ = M[:, :, :3, 3]; T_[:, jk] += tot; return f'cloth in a boot {first_:.1f} -> {last_:.1f} mm in {it + 1} rounds, joints moved at most {np.linalg.norm(tot, axis=2).max():.1f}'
def around(M, w, gap=20, rad=(108, 100, 88)):                                  # a leg that does not stand: points of the cloth keep their distance from the axis of thigh and calf in space, and hand the push to their joints. Joints alone are 30 degrees apart: the cloth between two of them still lies inside the leg
    import parts as pt; RJ, RW = pt.J, pt.W
    rv = np.flatnonzero(lab == 'Robe'); isk = np.array([ix[k] for k in SK]); S_ = np.zeros((len(rv), len(SK)))
    for c in range(RJ.shape[1]):
        for a_, k in enumerate(isk): S_[:, a_] += RW[rv, c] * (RJ[rv, c] == k)
    S_[:, [a_ for a_, k in enumerate(SK) if k.endswith('_0')]] = 0; use = S_.sum(1) > .4; rv, S_ = rv[use], S_[use]; tot = np.zeros((len(M), len(SK), 3)); left = 0
    lr = np.array([[SK.index(f"Skirt{(int(k[5:].split('_')[0]) + d) % 12}_{k.split('_')[1]}") for k in SK] for d in (-1, 1)])
    for it in range(28):
        P_ = np.zeros_like(tot); left = 0
        for i, m in enumerate(M):
            if w[i] == 0: continue
            h = m.copy(); h[isk, :3, 3] += tot[i]; p = posed(h)[rv]; best = np.zeros((len(p), 3)); bl = np.zeros(len(p))
            for b in ('L_', 'R_'):
                t, c, f = (m[ix[b + q], :3, 3] for q in ('Thigh', 'Calf', 'Foot'))
                for A_, B_, r0, r1 in ((t, c, rad[0], rad[1]), (c, f, rad[1], rad[2])):
                    q = np.clip((p - A_) @ (B_ - A_) / ((B_ - A_) @ (B_ - A_)), 0, 1); d = p - A_ - (B_ - A_) * q[:, None]; l = np.linalg.norm(d, axis=1); n = r0 + (r1 - r0) * q + (gap if np.isscalar(gap) else gap[i]) - l; on = (n > bl) & ((q > 0) if A_ is t else (q < 1))      # the knee counts too
                    best[on] = (d / np.maximum(l, 1)[:, None] * n[:, None])[on]; bl[on] = n[on]
            best[(best[:, 2] < 0) & (p[:, 2] < 60), 2] = 0; left = max(left, bl.max() * w[i])
            for a_ in range(len(SK)):
                q = S_[:, a_] * bl
                if q.max() > 0: P_[i, a_] = best[q.argmax()] * S_[q.argmax(), a_] * w[i]
        Pn = P_ + .30 * (P_[:, lr[0]] + P_[:, lr[1]]); tot += gaussian_filter1d(Pn, 1.0, axis=0, mode='nearest') * .7      # the neighbours go along: one joint alone tears the hem up into an ear
    tot = gaussian_filter1d(tot, .8, axis=0, mode='nearest'); [M[i].__setitem__((isk, slice(3), 3), M[i][isk, :3, 3] + tot[i]) for i in range(len(M))]; print('left inside', round(float(left), 1)); return round(float(np.linalg.norm(tot, axis=2).max()), 1)
def boots(M):                                              # first the foot is stretched, then the leg is raised by what is left; smoothed over time, never below the floor
    f0 = {b: np.zeros(len(M)) for b in ('L_', 'R_')}; up = {b: np.zeros(len(M)) for b in ('L_', 'R_')}
    def low(m, b): return posed(m)[lab == b + 'Boot', 2].min()
    def pitch(m, b, d): m = m.copy(); i, t = ix[b + 'Foot'], ix[b + 'Toe0']; R = m[i, :3, :3] @ X(d) @ m[i, :3, :3].T; c = m[i, :3, 3].copy(); m[t, :3, 3] = R @ (m[t, :3, 3] - c) + c; m[i, :3, :3] = R @ m[i, :3, :3]; m[t, :3, :3] = R @ m[t, :3, :3]; return m
    for b in f0:
        for i, m in enumerate(M):
            if low(m, b) > -.5: continue
            c = [(low(pitch(m, b, d), b), d) for d in range(0, 34, 3)]; best = max(c)[0]; f0[b][i] = next(d for l, d in c if l > min(best - 1.5, -.5) - 1e-6)
        f0[b] = gaussian_filter1d(f0[b], 1.6, mode='nearest')
        for i in range(len(M)): M[i] = pitch(M[i], b, f0[b][i]); up[b][i] = max(0, -low(M[i], b))
        s = np.maximum(gaussian_filter1d(up[b], 1.4, mode='nearest'), up[b])
        for k in ('Thigh', 'Calf', 'Foot', 'Toe0'): M[:, ix[b + k], 2, 3] += s
    return {b: (round(float(f0[b].max()), 1), round(float(up[b].max()), 1)) for b in f0}
# ---- stop A2: the club hangs in its loop (gear.py) and swings out of the way of the cloth. Before, its joint stood in a corner of the belt and the club went 4 to 12 mm into belt and skirt
import parts as pt_; from near import Tree as Tr_; LP = np.load(P / 'work/loop.npy') * 1000; trunk_f = F[np.isin(lab[F[:, 0]], ['Doublet', 'Belt', 'Robe', 'Purse', 'Flap'])]; far_c = np.linalg.norm(pt_.B[:, :2], axis=1).max()
pu_v = np.isin(lab, ['Purse', 'Flap']); robe_f = F[np.isin(lab[F[:, 0]], ['Robe'])]
def ride(M, on=None, wrap=False, allow=-10., look=1):
    """The purse hangs from the belt on its own joint and lies on the skirt: it is lifted about the belt line by the angle at which its back stands in the cloth no deeper than in the stand. Rigid on the pelvis it sank 70 mm into the skirt at every step."""
    n = len(M); on = np.ones(n) if on is None else on; si, pi_ = ix['Satchel'], ix['Pelvis']; ax0 = np.cross([0, 0, 1.], [-.50, -.866, 0]); ang = np.zeros(n)
    def put(i, a): ax = M[i, pi_, :3, :3] @ ax0; return Rot.from_rotvec(np.radians(-a) * ax / np.linalg.norm(ax)).as_matrix() @ M[i, si, :3, :3]
    for i in range(n):
        if on[i] <= 0: continue
        tr = Tr_(posed(M[i]) * .001, robe_f)
        def deep(a): m = M[i].copy(); m[si, :3, :3] = put(i, a); return tr.signed(posed(m)[pu_v] * .001).min() * 1000
        a = 0.
        while deep(a) < allow and a < 60: a += 2.
        ang[i] = a
    if wrap: top_ = np.array([max(ang[(i + d) % (n - 1)] for d in (-1, 0, 1)) for i in range(n)]); s_ = gaussian_filter1d(top_[:-1], 1.2, mode='wrap'); top_ = np.r_[s_, s_[0]]
    else: top_ = gaussian_filter1d(np.array([ang[max(0, i - look):i + look + 1].max() for i in range(n)]), 1.2, mode='nearest')
    top_ = top_ * on
    cap = np.full(n, 99.)
    for i in range(n):                                     # lying down the floor wins over the cloth: he lies on his purse
        def low_(a): m = M[i].copy(); m[si, :3, :3] = put(i, a); return posed(m)[pu_v, 2].min()
        a = float(top_[i])
        while low_(a) < 0 and a > -20: a -= 1; cap[i] = a
    if cap.min() < 99: c = np.array([cap[max(0, i - 2):i + 3].min() for i in range(n)]); top_ = gaussian_filter1d(np.minimum(top_, c), 1.0, mode='nearest')
    for i in range(n): M[i, si, :3, :3] = put(i, top_[i])
    print('   purse lifted by the skirt, degrees', np.round(top_, 0).astype(int).tolist()); return round(float(top_.max()), 1)
def tap(n, a=4): return np.array([float(min(1, i / a, (n - 1 - i) / a)) for i in range(n)])
def hang(M, on=None, wrap=False, gap=6.):
    """Pivot is the loop. The old swing stays; on top of it the club is turned outwards by the angle that keeps it gap mm off cloth, purse and belt, smoothed over the largest of the neighbouring frames."""
    n = len(M); on = np.ones(n) if on is None else on; ci, pi_ = ix['Club'], ix['Pelvis']; piv = np.array([(m[pi_] @ np.r_[LP - pos['Pelvis'], 1])[:3] for m in M]); up_ = 63.; O_ = M[:, ci, :3, :3].copy(); outw = np.array([m[pi_, :3, :3] @ np.array([-1, .16, 0]) for m in M]); outw /= np.linalg.norm(outw, axis=1)[:, None]
    def put(i, a): ax = np.cross(np.array([0, 0, -1.]), outw[i]); R = Rot.from_rotvec(np.radians(a) * ax / np.linalg.norm(ax)).as_matrix(); r = R @ O_[i]; return r, piv[i] + r[:, 2] * up_      # the club's own z points to its head
    ang = np.zeros(n)
    for i in range(n):
        if on[i] <= 0: continue
        sk = posed(M[i]) * .001; tr = Tr_(sk, trunk_f)
        def free(a): r, o = put(i, a); q = (pt_.B @ r.T + o) * .001; d = tr.signed(q[pt_.B[:, 2] > -30]) * 1000; return d[d > -80].min(initial=99)
        a = 0.
        while free(a) < gap and a < 40: a += 1.
        ang[i] = a
    top_ = np.array([ang[max(0, i - 2):i + 3].max() for i in range(n)]) if not wrap else np.array([max(ang[(i + d) % (n - 1)] for d in range(-2, 3)) for i in range(n)])
    if wrap: s_ = gaussian_filter1d(top_[:-1], 1.4, mode='wrap'); top_ = np.r_[s_, s_[0]]
    else: top_ = gaussian_filter1d(top_, 1.4, mode='nearest')
    for i in range(n):
        if on[i] <= 0: continue
        r, o = put(i, top_[i]); M[i, ci, :3, 3] = M[i, ci, :3, 3] * (1 - on[i]) + o * on[i]; M[i, ci, :3, :3] = turn(M[i, ci, :3, :3], r, on[i]) if on[i] < 1 else r
    return round(float(ang.max()), 1), round(float(top_.max()), 1)
def thumbs(M, clear=-1.5, wrap=False, grip=None):
    """No thumb inside palm or index: the thumb's pose is taken towards that of the stand (there it lies free) by the smallest share that clears it. The clips had thumb angles made for a rest pose in which it lay in the finger."""
    res = {}; wv = np.zeros((len(V), len(names)))
    for a_ in range(J.shape[1]): np.add.at(wv, (np.arange(len(V)), J[:, a_]), W[:, a_])
    for b in ('R_', 'L_'):
        T = [ix[b + f'Thumb{k}'] for k in range(3)]; h = ix[b + 'Hand']; pal = lab == b + 'Palm'; th = wv[:, T].sum(1); f_ = F[(pal & (th < .25))[F].all(1)]; q = pal & (wv[:, T[1:]].sum(1) > .8); mi = np.diag([1. if b == 'R_' else -1., 1, 1]); goal = [mi @ stand[ix['R_Hand'], :3, :3].T @ stand[ix[f'R_Thumb{k}'], :3, :3] @ mi for k in range(3)]; n = len(M); s = np.zeros(n)
        def put(m, k):
            m = m.copy(); Rh, ph = m[h, :3, :3], m[h, :3, 3]; p = m[T[0], :3, 3].copy(); prev = None
            for t, g_ in zip(T, goal):
                l = Rh.T @ m[t, :3, :3]
                if prev is not None: p = m[prev, :3, 3] + m[prev, :3, :3] @ (BP[t] - BP[prev])
                m[t, :3, :3] = Rh @ turn(l, g_, k); m[t, :3, 3] = p; prev = t
            return m
        def free(m): w_ = posed(m) * .001; d = Tr_(w_, f_).signed(w_[q]) * 1000; return d[np.abs(d) < 25].min(initial=25)
        for i in range(n):
            while free(put(M[i], s[i])) < clear and s[i] < 1: s[i] = min(1, s[i] + .125)
        t_ = np.array([s[max(0, i - 2):i + 3].max() for i in range(n)]); t_ = gaussian_filter1d(t_, 1.2, mode='wrap' if wrap else 'nearest')
        if grip is not None and b == 'R_': t_ = t_ * (1 - grip)      # round the handle the thumb lies on the fingers: here it was opened to the free pose and stuck out of the fist
        if t_.max() > 0:
            for i in range(n): M[i] = put(M[i], t_[i])
        res[b] = (round(float(s.max()), 2), round(float(min(free(m) for m in M[::3])), 1))
    print('   thumbs: share of the free thumb, clearance mm', res)
def lay(M):
    """Hands and the end of the belt on the floor, not under it: the thumb is turned up about its root, what is left is lifted with hand and forearm."""
    n = len(M); res = {}; TH_ = {}
    wv = np.zeros((len(V), len(names))); [np.add.at(wv, (np.arange(len(V)), J[:, a_]), W[:, a_]) for a_ in range(J.shape[1])]
    for b in ('R_', 'L_'):
        T = [ix[b + f'Thumb{k}'] for k in range(3)]; q = (lab == b + 'Palm') & (wv[:, T].sum(1) > .5); pal = lab == b + 'Palm'
        def up(m, a):
            m = m.copy(); d = m[T[2], :3, 3] - m[T[0], :3, 3]; ax = np.cross(d, [0, 0, 1.]); R = Rot.from_rotvec(np.radians(a) * ax / np.linalg.norm(ax)).as_matrix(); c = m[T[0], :3, 3].copy()
            for t in T: m[t, :3, 3] = R @ (m[t, :3, 3] - c) + c; m[t, :3, :3] = R @ m[t, :3, :3]
            return m
        s = np.zeros(n)
        for i in range(n):
            while posed(up(M[i], s[i]))[q, 2].min() < .3 and s[i] < 50: s[i] += 2
        s = gaussian_filter1d(np.array([s[max(0, i - 1):i + 2].max() for i in range(n)]), 1.0, mode='nearest')
        for i in range(n): M[i] = up(M[i], s[i])
        lift = np.array([max(0, .3 - posed(m)[pal, 2].min()) for m in M]); lift = np.maximum(gaussian_filter1d(lift, 1.2, mode='nearest'), lift); H_ = [ix[k] for k in names if k.startswith(b) and any(x in k for x in ('Hand', 'Finger', 'Thumb', 'Forearm'))]
        for j in H_: M[:, j, 2, 3] += lift
        res[b] = (round(float(s.max()), 1), round(float(lift.max()), 1))
    t_ = np.array([max(0, .3 - posed(m)[lab == 'Tail', 2].min()) for m in M]); M[:, ix['BeltEnd'], 2, 3] += np.maximum(gaussian_filter1d(t_, 1.2, mode='nearest'), t_); print('   floor: thumb turned up deg, hand lifted mm', res, 'end of the belt', round(float(t_.max()), 1))
def tall(M, share, w):                                     # final review 1: less knee bend: all above the ankles is raised by a share of what the hips sank, the legs solved again on the same feet
    up = np.maximum(0, stand[ix['Pelvis'], 2, 3] - M[:, ix['Pelvis'], 2, 3]) * share * w; legs = [b + k for b in ('L_', 'R_') for k in ('Thigh', 'Calf', 'Foot', 'Toe0')]
    for i, m in enumerate(M):
        if up[i] < .01: continue
        for k in names:
            if k not in legs: m[ix[k], 2, 3] += up[i]
        for b in ('L_', 'R_'):
            t, c, ft = (m[ix[b + k], :3, 3].copy() for k in ('Thigh', 'Calf', 'Foot')); t2 = t + [0, 0, up[i]]; a, c_ = np.linalg.norm(c - t), np.linalg.norm(ft - c); L = np.linalg.norm(t2 - ft); t2 = ft + (t2 - ft) * min(1, (a + c_ - .5) / L); kn = hinge(t2, a, c_, ft, nrm(c - (t + ft) / 2)); m[ix[b + 'Thigh'], :3, :3] = axis(c - t, kn - t2) @ m[ix[b + 'Thigh'], :3, :3]; m[ix[b + 'Calf'], :3, :3] = axis(ft - c, ft - kn) @ m[ix[b + 'Calf'], :3, :3]; m[ix[b + 'Thigh'], :3, 3] = t2; m[ix[b + 'Calf'], :3, 3] = kn
    return round(float(up.max()), 1)
def wrists(M, lim, w):                                    # final review 1: a wrist bent back by 52 degrees looks broken over the open cuff
    top = 0
    for b in ('L_', 'R_'):
        h, e = ix[b + 'Hand'], ix[b + 'Forearm']; js = [ix[k] for k in names if k.startswith(b) and any(x in k for x in ('Hand', 'Finger', 'Thumb'))]
        for i, m in enumerate(M):
            d = nrm(m[h, :3, 3] - m[e, :3, 3]); z = -m[h, :3, 2]; a = np.degrees(np.arccos(np.clip(d @ z, -1, 1))); top = max(top, a); soft = lim * np.tanh(a / lim) if a > 1e-3 else a
            if a < 1: continue
            ax = nrm(np.cross(z, d)); R = Rot.from_rotvec(ax * np.radians((a - soft) * w[i])).as_matrix(); c = m[h, :3, 3].copy()
            for j in js: m[j, :3, 3] = R @ (m[j, :3, 3] - c) + c; m[j, :3, :3] = R @ m[j, :3, :3]
    return round(float(top), 1)
def chin(M, w, bow=(4., 9.), side=(.45, .55), turn_=(.62, .86)):      # final review 2: neck and head bent 32 and 45 degrees against a chest that turns 48 away: the chin went 34 mm into the tunic. Bow and tilt against the chest are held to a few degrees and the neck stands up; the head takes most of the turn. First value neck, second head
    n, h, c, s = (ix[k] for k in ('Neck', 'Head', 'Cheeks', 'Spine2')); soft = lambda p, l: l * np.tanh(p / l) if p > 0 else p; most = 0.
    for i, m in enumerate(M):
        k = min(1., w[i] * 1.6); S_ = m[s, :3, :3]; p = m[n, :3, 3].copy(); hp = m[h, :3, 3] - p; cp = m[c, :3, 3] - m[h, :3, 3]; new_ = []
        for j, q in ((n, 0), (h, 1)): y_, r_, x_ = Rot.from_matrix(S_.T @ m[j, :3, :3]).as_euler('ZYX', degrees=True); R = S_ @ Z(y_ * turn_[q]) @ Y(r_ * side[q]) @ X(soft(x_, bow[q])); new_.append(turn(m[j, :3, :3], R, k)); most = max(most, (x_ - soft(x_, bow[q])) * k)
        dn, dh = new_[0] @ m[n, :3, :3].T, new_[1] @ m[h, :3, :3].T; m[n, :3, :3] = new_[0]; m[h, :3, 3] = p + dn @ hp; m[h, :3, :3] = new_[1]; m[c, :3, 3] = m[h, :3, 3] + dh @ cp; m[c, :3, :3] = dh @ m[c, :3, :3]
    return round(float(most), 1)
def joined(M, n0=6, n1=6):                                 # final review 2: the ends of the one-shots are the stand: fingers and skirt too
    n = len(M); SKi = [ix[k] for k in SK]; lo = lambda m, k: m[ix[par[k]], :3, :3].T @ m[ix[k], :3, :3]; fk_ = [k for k in names if 'Finger' in k or 'Thumb' in k]; most = 0.
    for e, w in ((0, [float(fade(i, n0, 0)) for i in range(n)]), (n - 1, [float(fade(i, n - 1 - n1, n - 1)) for i in range(n)])):
        dq = {k: lo(stand, k) @ lo(M[e], k).T for k in fk_}; ds = stand[SKi, :3, 3] - M[e][SKi, :3, 3]; dr = [stand[j, :3, :3] @ M[e][j, :3, :3].T for j in SKi]; most = max(most, float(np.linalg.norm(ds, axis=1).max()))
        for i in range(n):
            if w[i] <= 0: continue
            m = M[i]; L = {k: turn(I, dq[k], w[i]) @ lo(m, k) for k in fk_}
            for k in sorted(fk_, key=lambda x: x[-1]): p = ix[par[k]]; m[ix[k], :3, 3] = m[p, :3, 3] + m[p, :3, :3] @ (pos[k] - pos[par[k]]); m[ix[k], :3, :3] = m[p, :3, :3] @ L[k]
            m[SKi, :3, 3] += ds * w[i]
            for j, R in zip(SKi, dr): m[j, :3, :3] = turn(I, R, w[i]) @ m[j, :3, :3]
    return round(most, 1)
def seated(M, w):                                          # and the back of the skirt hangs from the seat
    p = ix['Pelvis']
    for i, m in enumerate(M):
        for k in SK:
            a, l = k[5:].split('_'); t_, R_, s_ = newbones.seat(m[p, :3, 3], m[p, :3, :3], int(a), int(l), pos); q = s_ * w[i]; m[ix[k], :3, 3] = blend(m[ix[k], :3, 3], t_, q); m[ix[k], :3, :3] = turn(m[ix[k], :3, :3], R_, q)
import os; ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]; KEPT = P / 'work/tmp/new_M.npz'
new = {k: v for k, v in np.load(KEPT).items() if k not in ONLY} if ONLY else {}      # ONLY=Hit,Death: the other clips as they were made last
do = lambda r: not ONLY or r in ONLY
# ---- standing: one breath in 2 s, one shift of the weight in 4 s; frame 0 is the old stand
if do('Standing'):
    n = 120; S = []
    for f in range(n + 1):
        u = f / n; m = stand.copy(); br = (1 - cos(4 * pi * u)) / 2; sw = sin(2 * pi * u); dp = np.array([15 * sw, 3 * sin(4 * pi * u), -2.5 * sw * sw]); ch = dp * [.55, 1, 1]; up = {'Spine1': 2.5, 'Spine2': 5}
        for k in names:
            i = ix[k]
            if k in ('Pelvis', 'Spine', 'Club', 'Loop', 'Satchel', 'BeltEnd') or k.startswith('Skirt'): m[i, :3, 3] += dp * ([1, .62, .28][int(k[-1])] if k.startswith('Skirt') else 1)
            elif k == 'Belly': m[i, :3, 3] += dp + np.array([0, -7.5, 2]) * br
            elif k in ('Spine1', 'Spine2'): m[i, :3, 3] += (dp if k == 'Spine1' else ch) + np.array([0, -1.5, up[k]]) * br
            elif k in ('Neck', 'Head', 'Cheeks'): m[i, :3, 3] += ch + np.array([0, -1, 5.5]) * br
            elif not k.endswith(('Thigh', 'Calf', 'Foot', 'Toe0')): s = 1 if k[0] == 'L' else -1; far_ = float(k[2:] not in ('Clavicle', 'UpperArm')); m[i, :3, 3] += ch + np.array([s * 3.2 * far_, -1.5, 6 - 1.5 * far_]) * br
        c = m[ix['Neck'], :3, 3].copy(); Rh = Z(2.6 * sin(2 * pi * u)) @ X(-1.1 * br)
        for k in ('Neck', 'Head', 'Cheeks'): q = Rh if k != 'Neck' else turn(I, Rh, .4); m[ix[k], :3, 3] = Rh @ (m[ix[k], :3, 3] - c) + c; m[ix[k], :3, :3] = q @ m[ix[k], :3, :3]
        m[ix['Spine2'], :3, :3] = X(-.9 * br) @ m[ix['Spine2'], :3, :3]
        for b in ('L_', 'R_'):
            t0, k0, ft = (stand[ix[b + k], :3, 3] for k in ('Thigh', 'Calf', 'Foot')); th = t0 + dp; a, c_ = np.linalg.norm(k0 - t0), np.linalg.norm(ft - k0); th = ft + (th - ft) * min(1, (a + c_ - .05) / np.linalg.norm(th - ft)); kn = hinge(th, a, c_, ft, nrm(k0 - (t0 + ft) / 2)) if 0 < f < n else k0
            for k, p, q, o0 in ((b + 'Thigh', th, kn, k0 - t0), (b + 'Calf', kn, ft, ft - k0)): m[ix[k], :3, 3] = p; m[ix[k], :3, :3] = axis(o0, q - p) @ stand[ix[k], :3, :3]
        S.append(m)
    S[0] = S[-1] = stand; new['Standing'] = np.array(S); print('club at the belt, degrees outwards needed, given: Standing', hang(new['Standing'], wrap=True)); stand = new['Standing'][0].copy(); np.save(P / 'work/club_hang.npy', stand[ix['Club']]); print('Standing: largest joint step in a frame, mm', np.linalg.norm(np.diff(new['Standing'][:, :, :3, 3], axis=0), axis=2).max().round(2))
else: stand = new['Standing'][0].copy()
# ---- gaits, idle, hit: only the skirt
for r in filter(do, ('Walk2', 'Walking', 'Jog', 'Running')): M = world(r); print(r, 'palms turned', clutch.palms_out(M, OUTW)); print(r, 'skirt moved at most', skirt(M, True), 'bow', bow(M), clear(M, True)); print('   purse', ride(M, wrap=True), 'club', hang(M, wrap=True)); new[r] = M
u = np.clip((np.arange(27.) - 12) / 14, 0, 1); hit_t = np.where(np.arange(27) <= 12, np.arange(27.), 12 + 14 * (u + u * u - u ** 3))      # Hit: the way back slows down to a stand; before, he moved 28 mm a frame and stopped dead
for r in filter(do, ('Fidget', 'Hit')):
    M = retime(world(r), hit_t) if r == 'Hit' else world(r); hw = np.minimum(1, np.minimum(np.arange(len(M)) / 4, (len(M) - 1 - np.arange(len(M))) / 6)); print(r, 'palms turned', clutch.palms_out(M, OUTW, resting(M))); r == 'Hit' and print('Hit, left palm turned', clutch.warding(M)); r == 'Hit' and print('Hit raised by', tall(M, .5, hw)); r == 'Hit' and seated(M, hw); r == 'Hit' and print('Hit, wrist bent at most', wrists(M, 36., hw)); r == 'Hit' and print('Hit, chin raised by at most deg', chin(M, hw)); print(r, 'skirt moved at most', skirt(M), 'bow', bow(M), clear(M, on=hw if r == 'Hit' else None)); print('   purse', ride(M, tap(len(M)) * (r == 'Hit')), 'club', hang(M)); [M.__setitem__((e_, ix['Club']), stand[ix['Club']]) for e_ in (0, -1)]; new[r] = M
# ---- death: 14 frames of kneeling upright become 10, he topples in 10 instead of 13 and settles longer; the head hangs before he falls
if do('Death'):
    M = world('Death'); tm = PchipInterpolator([0, 9, 17, 25, 35, 45, 60], [0, 11, 24, 38, 51, 55.5, 60])(np.arange(61.)); lo = np.clip(tm.astype(int), 0, 59); a = tm - lo; D = np.empty_like(M)
    for i in range(61):
        D[i] = M[lo[i]]; D[i, :, :3, 3] = M[lo[i], :, :3, 3] * (1 - a[i]) + M[lo[i] + 1, :, :3, 3] * a[i]; rel = Rot.from_matrix(M[lo[i] + 1, :, :3, :3] @ M[lo[i], :, :3, :3].transpose(0, 2, 1)).as_rotvec(); D[i, :, :3, :3] = Rot.from_rotvec(rel * a[i]).as_matrix() @ M[lo[i], :, :3, :3]
        w = 0.; c = D[i, ix['Neck'], :3, 3].copy(); ax = D[i, ix['Spine2'], :3, 0]; R = Rot.from_rotvec(np.radians(27) * w * ax / np.linalg.norm(ax)).as_matrix()
        for k in ('Neck', 'Head', 'Cheeks'): q = R if k != 'Neck' else turn(I, R, .45); D[i, ix[k], :3, 3] = R @ (D[i, ix[k], :3, 3] - c) + c; D[i, ix[k], :3, :3] = q @ D[i, ix[k], :3, :3]
    clutch.palms_out(D[:4], OUTW, [1, .75, .3, .05]); J0_ = clutch.trunk(D); print('Death, hands to the coat mm', clutch.arms(D, J0_, stand))
    print('Death skirt', skirt(D, w=np.array([float(fade(i, 13, 7)) for i in range(61)]))); import fallen; fallen.legs(D); fallen.cloth_down(D); print('Death boots: foot stretched deg, leg raised mm', boots(D)); print('Death, skirt away from the legs, mm', around(D, np.array([float(fade(i, 6, 12)) for i in range(61)]), gap=np.array([8 + 26 * float(fade(i, 10, 13) * fade(i, 22, 19)) for i in range(61)]), rad=(100, 84, 64))); fallen.knee(D); fallen.belly(D, posed); print('Death', clear(D, on=np.array([float(fade(i, 8, 12)) for i in range(61)]), floor=True, rounds=24)); print('Death purse', ride(D, look=3, on=np.array([min(1, i / 4) for i in range(61)]))); fallen.floor(D, posed, np.flatnonzero(lab == 'Robe'), pt_.J[lab == 'Robe'], pt_.W[lab == 'Robe']); fallen.upright(D, LP, stand[ix['Club'], :3, :3]); print('Death, club in its ring', hang(D, on=np.array([float(i <= 28) for i in range(61)]), gap=6)); fallen.club(D, pt_.B, LP); print('Death, after the floor:', clear(D, on=np.array([float(fade(i, 8, 12)) for i in range(61)]), floor=True, rounds=16)); new['Death'] = D; new['Dead'] = np.repeat(D[-1:], len(src['Dead_0']), 0)
if do('Attack'):
    new['Attack'] = np.load(P / 'work/attack_claude_M.npy')
    h_ = new['Attack'][:, ix['R_Finger10' if 'R_Finger10' in ix else 'R_Hand'], :3, 3]; d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h_, axis=0), axis=1))]; want = np.array([2.9, 3.3, 4.9, 6.5, 7.9, 9.0, 9.5, 9.7]); want = d_[9] + np.cumsum(want) / want.sum() * (d_[17] - d_[9])      # final review rule 15: the hand peaked at 11.1 m/s with a jump from 3 to 11 in five frames; the same way and the same hit, spread over frames 9 to 17
    tm_ = np.arange(45.); tm_[10:18] = np.interp(want, d_[9:18], np.arange(9., 18.)); tm_[17] = 17; new['Attack'] = retime(new['Attack'], tm_); print('Attack, times of the frames 10 to 17', tm_[10:18].round(2).tolist()); aw = np.array([float(fade(i, 0, 3) * fade(i, 44, 41)) for i in range(45)]); A0 = new['Attack'].copy(); print('Attack bow', bow(new['Attack'])); new['Attack'][:, :, :3, 3] = A0[:, :, :3, 3] * (1 - aw[:, None, None]) + new['Attack'][:, :, :3, 3] * aw[:, None, None]; print('Attack', clear(new['Attack'], on=aw)); print('Attack purse', ride(new['Attack'], tap(len(new['Attack'])) * (1 - .55 * np.exp(-((np.arange(len(new['Attack'])) - 28.) / 3.2) ** 2))))
order = list(dict.fromkeys(k.split('_')[0] for k in src.files)); out = {}
e = max(np.abs(a_ - src[f'Hit_{i}']).max() if i % 2 == 0 else (1 - np.abs((a_ * src[f'Hit_{i}']).sum(1))).max() for i, a_ in enumerate(local(world('Hit', True))) if f'Hit_{i}' in src.files); assert e < 1e-5, e
for r_ in new:
    if r_ != 'Dead' and do(r_): thumbs(new[r_], wrap=r_ in ('Standing', 'Walk2', 'Walking', 'Jog', 'Running'), grip=np.array([float(fade(i, 1, 3) * fade(i, 43, 40)) for i in range(45)]) if r_ == 'Attack' else None)
    if r_ == 'Death' and do(r_): lay(new[r_])
    if r_ == 'Death' and do(r_):                           # final review 2: the belly spreads on the floor and took the buckle in: the belt end slides down in front of the skirt
        for i, m in enumerate(new[r_]): j_ = ix['BeltEnd']; m[j_, :3, 3] -= m[j_, :3, 2] * float(np.interp(i, [27, 30, 33, 40, 60], [0, 14, 34, 24, 17]))
new['Dead'] = np.repeat(new['Death'][-1:], len(new['Dead']), 0)
for r_ in ('Attack', 'Hit', 'Fidget'):
    if do(r_): print(r_, 'ends brought to the stand, hem moved at most mm', joined(new[r_], 4 if r_ == 'Attack' else 6))
full = {r_: np.ones(len(new[r_])) for r_ in new}; full['Attack'] = np.array([1 - float(fade(i, 4.2, 6.5) * fade(i, 39.4, 37)) for i in range(45)]); full['Death'] = np.array([1 - float(fade(i, 29, 33)) for i in range(61)]); full['Dead'] = np.zeros(len(new['Dead']))
for r_ in new: newbones.shoulders(new[r_], names, pos); newbones.ring(new[r_], names, full[r_])
np.savez(KEPT, **new)
for r in order:
    if r in new: out |= {f'{r}_{i}': a_.astype('f4') for i, a_ in enumerate(local(new[r]))}
    else: out |= {k: src[k] for k in src.files if k.startswith(r + '_')}; print(r, 'copied')
np.savez_compressed(P / 'work/clips_claude.npz', **out); import clubkeys; clubkeys.write(out, names, par, pos); print('clips', {r: len(out[r + '_0']) for r in order}, 'round trip', e)
