"""How she carries the bow, how the free hand hangs, how the corpse lies. Runs after others.py, changes work/cr/clips.npz in place (every clip that begins or ends in Standing keeps meeting it).
Bow: direction from the rear to the front tip as on the native bitmaps (sa2 with sa3, wa2..wh2 with wa3..wh3): Standing 22 degrees up and 17 inwards; in the walk 9 degrees at the left step to
31 after the right step, with the swing of the left arm. The hand turns with the bow, so the grip never changes."""
import sys
from reik import *
sys.path.insert(0, str(P / 'scripts')); import motion as m
from motion import keys, ss, rv, fingers, slerpR
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import brentq
f0 = P / 'work/cr/clips.npz'; d = dict(np.load(f0)); d |= {k: v for k, v in np.load(P / 'work/cr/clips0.npz').items() if k.split('|')[0] in ('Walking', 'Running', 'Fidget', 'Death', 'Dead')}; D = np.radians; g = dict(np.load(P / 'work/rig.npz', allow_pickle=True)); part = np.array([str(x) for x in g['parts']])[g['part']]; Vb, Wb = g['v'], g['w']
HL, HR, BO, NO = (ix[n] for n in ('B_L_Hand', 'B_R_Hand', 'Bow', 'BowNock')); kids = lambda j: [i for i in range(len(NM)) if j in chain(i)[1:]]
def chain(i):
    r = [i]
    while PAR[r[-1]] >= 0: r.append(PAR[r[-1]])
    return r
def posed(R, p, sel): A = R @ AX.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, pos); return np.einsum('vj,jab,vb->va', Wb[sel], A, Vb[sel]) + Wb[sel] @ t
b = Vb[part == 'Bow']; ax = np.linalg.svd(b - b.mean(0), full_matrices=False)[2][0]; t = (b - b.mean(0)) @ ax; TIP = AX[BO].T @ (b[t.argmax()] - b[t.argmin()]); TIP = TIP / np.linalg.norm(TIP)
MT = np.array([str(x) for x in g['mats']])[g['mat']]; sv_ = np.zeros(len(Vb), bool); sv_[np.unique(g['f'][MT == 'String'])] = True
gf_ = g['f'][(part[g['f']] == 'Mail.L').any(1) | (part[g['f']] == 'Arm.L').any(1)]; gu_ = np.unique(gf_); gs_ = np.zeros(len(Vb), bool); gs_[gu_] = True; gf_ = np.searchsorted(gu_, gf_)
def over_string(R, p, k=20):
    """room between the forearm with its bracer and the string that passes on the palm side of it, m (one frame); below 0 the string cuts the arm; 9 if they do not cross"""
    S = posed(R, p, sv_); c = S.mean(0); a = np.linalg.svd(S - c, full_matrices=False)[2][0]; fa = unit(p[HL] - p[ix['B_L_Forearm']]); up = np.cross(a, fa); up = unit(up); back = -(R[HL] @ AX[HL].T @ unit(posed_mid('Bow') - pos[HL])); up = up * np.sign(up @ back); w = np.cross(a, up)
    T = posed(R, p, gs_)[gf_]; q = np.concatenate([(i * T[:, 0] + j * T[:, 1] + (k - i - j) * T[:, 2]) / k for i in range(k + 1) for j in range(k + 1 - i)]) - c; on = np.abs(q @ w) < .003; return float((q[on] @ up).min() - .002) if on.any() else 9.
def posed_mid(q): x = Vb[part == q]; t_ = (x - x.mean(0)) @ ax; return x[np.abs(t_) < .06].mean(0)
def to_dir(R, p, want, w):
    """hand and bow turn together the short way until the bow points along want (n,3), share w (n)"""
    now = np.einsum('nij,j->ni', R[:, BO], TIP); sg = np.sign((now * want).sum(1))[:, None]; q = Ro.from_matrix(minrots(now * sg, want)).as_rotvec(); swing(R, p, HL, rv(q * np.asarray(w)[:, None])); return np.degrees(np.linalg.norm(q, axis=1) * w)
def swing(R, p, j, Q):
    o = p[:, j].copy(); ks = [j] + kids(j)
    for i in ks: R[:, i] = Q @ R[:, i]; p[:, i] = o + np.einsum('nij,nj->ni', Q, p[:, i] - o)
dirv = lambda pitch, yaw=17.: np.stack([-np.sin(D(yaw)) * np.cos(D(pitch)), -np.cos(D(yaw)) * np.cos(D(pitch)), np.sin(D(pitch))], -1)
STAND = dirv(np.array(22.4))
# the free hand: fingers side by side, each a little more bent than the last, thumb beside the index finger
CURL = np.array([[2, 8, 8], [1, 11, 7], [4, 14, 8], [8, 18, 9], [12, 21, 11]], float); PN = AX[HR][:, 2]; F_ = [ix[f'B_R_Finger{k}'] for k in range(5)]; dirs = [-AX[k][:, 0] for k in F_]; flat = lambda v: unit(v - (v @ PN) * PN); an = lambda v: np.arctan2(np.cross(flat(dirs[2]), flat(v)) @ PN, flat(dirs[2]) @ flat(v)); BASE = np.array([PN * -(an(v) * q) for v, q in zip(dirs, (.38, .92, 0, .92, .90))]); print('spread of the fingers in the bind, degrees', [round(np.degrees(an(v))) for v in dirs])
def relax(R, p, w, k=1.):
    n = len(R); w = np.broadcast_to(np.asarray(w, float), n); R2 = R.copy(); fingers(R2, 'R', (CURL * k).ravel().reshape(1, 5, 3) * np.ones((n, 1, 1)), BASE); O = R.copy()
    for f in range(5):
        for i in range(3):
            j = ix[f'B_R_Finger{f}{i if i else ""}']; q = PAR[j]; A = O[:, q].transpose(0, 2, 1) @ O[:, j]; B = R2[:, q].transpose(0, 2, 1) @ R2[:, j]; R[:, j] = R[:, q] @ slerpR(A, B, w); p[:, j] = p[:, q] + np.einsum('nij,j->ni', R[:, q] @ AX[q].T, pos[j] - pos[q])
# how she stands (lengths.py: rows of sa0..sa4): 2.4 % too low, bow hand 3 % too high, right shoulder 34 mm under the left one. Share w of: hips up, knees straighter, shoulders level, head up, hands down
Y_ = np.array([0, 1., 0]); UPZ = dict(hip=.0068, roll=3.6, neck=-7., head=5.); HANDZ = {'L': .912, 'R': .914}; dZ = {}
# elbows (outline_fit.py): on sa0 they are 30.1 % of her height apart, ours were 32.2 (walk 30.7 against 33.6): the elbow hangs behind the line from shoulder to hand and a little inwards of it, not outside
TUCK = dict(Standing=(.15, .012, 0.), Walking=(-.12, .003, .003), Running=(-.12, .003, 0.))      # inward share of the elbow's direction (1 = as much inwards as back), hand inwards m: left, right
def tuck(R, p, s, w, inw):
    a, b, h = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); sg = 1. if s == 'L' else -1.; q = unit(p[:, h] - p[:, a]); e = p[:, b] - p[:, a]; along = (e * q).sum(1)[:, None] * q; e = e - along; ln = np.linalg.norm(e, axis=1)[:, None]; side = np.array([sg, 0, 0]) - (q @ [sg, 0, 0])[:, None] * q; side = unit(side); bk = unit(e - (e * side).sum(1)[:, None] * side)
    now = np.arctan2((e * side).sum(1), (e * bk).sum(1)); to = np.minimum(now, np.arctan(-inw)); g = now + (to - now) * w; Rk = R[:, h].copy(); p[:, b] = p[:, a] + along + ln * (bk * np.cos(g)[:, None] + side * np.sin(g)[:, None]); limb(R, p, s, 'arm', .9999); R[:, h] = Rk; return np.degrees(now - g).max()
def stand(R, p, w):
    n = len(R); w = np.broadcast_to(np.asarray(w, float), n); ft = {s: (p[:, [ix[f'B_{s}_Foot']] + kids(ix[f'B_{s}_Foot'])].copy()) for s in 'LR'}; p += np.outer(w * UPZ['hip'], [0, 0, 1.])[:, None]
    hz = {s: p[:, ix[f'B_{s}_Hand']].copy() for s in 'LR'}
    swing(R, p, ix['B_Spine1'], rv(np.outer(D(UPZ['roll']) * w, Y_))); swing(R, p, ix['B_Neck'], rv(np.outer(-D(UPZ['roll']) * w, Y_))); swing(R, p, ix['B_Neck'], rv(np.outer(D(UPZ['neck']) * w, [1., 0, 0]))); swing(R, p, ix['B_Head'], rv(np.outer(D(UPZ['head']) * w, [1., 0, 0])))
    for s in 'LR':
        F = ix[f'B_{s}_Foot']; p[:, [F] + kids(F)] = ft[s]; far = limb(R, p, s, 'leg', .9995); H = ix[f'B_{s}_Hand']; t_ = hz[s].copy(); dZ.setdefault(s, HANDZ[s] - float(hz[s][0][2])); t_[:, 2] += w * dZ[s]; t_[:, 0] -= w * (TUCK['Standing'][1] if s == 'L' else -TUCK['Standing'][2]); t_[:, 1] += w * .025 * (s == 'R'); q = t_ - p[:, H]
        for i in [H] + kids(H): p[:, i] += q
        a_ = ix[f'B_{s}_UpperArm']; b_ = ix[f'B_{s}_Forearm']; fa = limb(R, p, s, 'arm', .9955); mx = (np.linalg.norm(p[:, H] - p[:, a_], axis=1)); lim = .9955 * (np.linalg.norm(pos[b_] - pos[a_]) + np.linalg.norm(pos[H] - pos[b_])); sh = np.maximum(mx - lim, 0) * (w > 0); u_ = (p[:, a_] - p[:, H]) / mx[:, None]
        for i in [H] + kids(H): p[:, i] += u_ * sh[:, None]
        tk = tuck(R, p, s, w, TUCK['Standing'][0] if s == 'L' else -.35)
        print(f'   elbow {s} turned in by at most {tk:.0f} degrees'); print(f'   stand {s}: leg {-1000 * far[np.argmax(w)]:.1f} mm short of straight, hand moved {1000 * np.abs(q).max():.0f} mm, held back {1000 * sh.max():.0f}')
for k in ('Standing', 'Walking', 'Running', 'Attack', 'Hit', 'Fidget', 'Death'):
    R, p = d[k + '|R'].copy(), d[k + '|p'].copy(); n = len(R); f = np.arange(n, dtype=float); e = n - 1
    if k == 'Standing': want, w, h = np.tile(STAND, (n, 1)), np.ones(n), np.ones(n)
    elif k in ('Walking', 'Running'):
        q = p[:, ix['B_L_Foot'], 1] - p[:, ix['B_R_Foot'], 1]; q = q / np.abs(q).max(); lag = np.roll(q[:-1], max(1, round((n - 1) / 16))); lag = np.r_[lag, lag[0]]; c_ = np.fft.rfft(lag[:-1]); c_[3:] = 0; lag = np.fft.irfft(c_, n - 1); lag = np.r_[lag, lag[0]]
        want, w, h = dirv((20 + 11 * lag) if k == 'Walking' else (20 + 6 * lag), 17.5), np.ones(n), np.ones(n); print(k, 'bow pitch', (20 + (11 if k == 'Walking' else 6) * lag).round().astype(int).tolist())
    elif k == 'Attack': want, w, h = np.tile(STAND, (n, 1)), np.maximum(ss(9, 0, f), ss(43, 53, f)), np.maximum(ss(4, 0, f), ss(44, 52, f))
    elif k == 'Hit': want, w, h = np.tile(STAND, (n, 1)), np.maximum(ss(4, 0, f), ss(11, e, f)), np.maximum(ss(4, 0, f), ss(10, e, f)) * .5 + .5
    elif k == 'Fidget': want, w, h = np.tile(STAND, (n, 1)), np.maximum(ss(12, 0, f), ss(e - 14, e, f)), np.maximum(ss(12, 2, f), ss(e - 14, e - 3, f))
    else: want, w, h = np.tile(STAND, (n, 1)), ss(7, 0, f), np.maximum(ss(6, 0, f), ss(16, 30, f)) * .6 + .4
    if k not in ('Walking', 'Running'): print(k); stand(R, p, w)
    else:
        for s, i_ in (('L', 1), ('R', 2)):
            H = ix[f'B_{s}_Hand']; q = np.zeros((n, 3)); q[:, 0] = -TUCK[k][i_] if s == 'L' else TUCK[k][i_]
            for i in [H] + kids(H): p[:, i] += q
            limb(R, p, s, 'arm', .9985); print(k, s, 'elbow turned in by at most', round(tuck(R, p, s, np.ones(n), TUCK[k][0])), 'degrees')
    a = to_dir(R, p, want, w); relax(R, p, h, 1.5 if k == 'Running' else 1.)
    if k == 'Death':
        # the corpse: the upper back sinks on the quiver until it lies along the floor, the head rests on its back turned to her left, hands and bow on the floor
        W = ss(14, 25, f); W[f >= 25] = 1; X_ = np.array([1., 0, 0]); lowest = lambda R, p, names, i=-1: posed(R[i], p[i], np.isin(part, names))[:, 2].min()
        def lie(deg, hd):
            R_, p_ = R.copy(), p.copy(); swing(R_, p_, ix['B_Spine1'], rv(np.outer(-D(deg) * W, X_)))
            for j, sh in (('B_Neck', .45), ('B_Head', .55)): swing(R_, p_, ix[j], rv(np.outer(D(hd * sh) * W, X_)))
            return R_, p_
        # solved for every frame: the back sinks only as far as the quiver has room (she still bounces up to frame 30), the head comes forward as far as the floor asks
        def one(i, dg, h_, names):
            R_, p_ = R[i:i + 1].copy(), p[i:i + 1].copy(); swing(R_, p_, ix['B_Spine1'], rv(np.outer(-D([dg]), X_)))
            for j, sh in (('B_Neck', .45), ('B_Head', .55)): swing(R_, p_, ix[j], rv(np.outer(D([h_ * sh]), X_)))
            return lowest(R_, p_, names, 0)
        def even(x, how): from scipy.ndimage import gaussian_filter1d, minimum_filter1d, maximum_filter1d; return gaussian_filter1d((minimum_filter1d if how < 0 else maximum_filter1d)(x, 3, mode='nearest'), 1.2, mode='nearest')
        room = np.zeros(n); G_ = np.arange(0, 11.5, .5)
        for i in range(12, n): z_ = np.array([one(i, q, 0, ['Quiver', 'Pouch', 'Arrows', 'Fletching']) for q in G_]); room[i] = G_[np.nonzero(z_ > .0005)[0][-1]] if (z_ > .0005).any() else 0
        room[:12] = room[12]; dg = np.minimum(even(room, -1), 11) * W; dg[-1] = min(room[-1], 11); hd = np.zeros(n)
        for i in range(14, n): h_ = np.arange(0, 60, 2.); z_ = np.array([one(i, dg[i], q, ['Head']) for q in h_]); hd[i] = np.interp(.002, z_, h_) if z_[0] < .002 else 0
        last = brentq(lambda q: one(n - 1, dg[-1], q, ['Head']) - .002, -5, 60); hd = np.maximum(even(hd, 1), last * W); hd[-1] = last; print('back sinks, degrees', dg.round(1).tolist(), '\nhead comes forward', hd.round().astype(int).tolist()); hands = {s: p[:, ix[f'B_{s}_Hand']].copy() for s in 'LR'}
        swing(R, p, ix['B_Spine1'], rv(np.outer(-D(dg), X_)))
        for j, sh in (('B_Neck', .45), ('B_Head', .55)): swing(R, p, ix[j], rv(np.outer(D(hd * sh), X_)))
        for s, H in (('L', HL), ('R', HR)):                      # hands: flat on the floor, elbows beside the body and never under it; the bow level under the fingers
            q = hands[s] - p[:, H]
            for i in [H] + kids(H): p[:, i] += q
            if s == 'L':                                         # the bow level on the floor, the hand on top of it, palm down (the recorded fall wrung the forearm by 156 degrees)
                F_L = ix['B_L_Forearm']; AF = lambda: R[:, F_L] @ AX[F_L].T; AH = lambda: R[:, H] @ AX[H].T; rel = AF().transpose(0, 2, 1) @ AH(); now = R[-1, BO] @ TIP; lv = minrots(now[None], unit(now * [1, 1, 0])[None])[0]
                q_ = posed(R[-1], p[-1], part == 'Bow') @ lv.T; nb = np.linalg.svd(q_ - q_.mean(0), full_matrices=False)[2][2]; nb = nb * np.sign(nb[2]); t2 = minrots(nb[None], np.array([[0, 0, 1.]]))[0]; pal = lambda M_: (M_ @ AH()[-1] @ PL)[2]; PL = unit(posed_mid('Bow') - pos[H]); al_ = unit(now * [1, 1, 0]); best = min((t2 @ lv, Ro.from_rotvec(np.pi * np.cross([0, 0, 1.], al_)).as_matrix() @ t2 @ lv), key=pal)
                d0 = unit(pos[H] - pos[F_L]); hd_ = best @ AH()[-1] @ d0; fd_ = AF()[-1] @ d0; yaw = np.arctan2(fd_[1], fd_[0]) - np.arctan2(hd_[1], hd_[0]); best = Ro.from_rotvec([0, 0, yaw]).as_matrix() @ best      # the hand straight on from the forearm
                want_ = best @ AH()[-1]; r1 = AF()[-1].T @ want_; r0 = rel[13]; g_ = ss(13, 27, f); rl = np.stack([slerpR(np.repeat(r0[None], n, 0), np.repeat(r1[None], n, 0), g_)])[0]; tgt = np.where((f > 13)[:, None, None], AF() @ rl, AH()); swing(R, p, H, tgt @ AH().transpose(0, 2, 1))
            else: swing(R, p, H, rv(np.outer(W, Ro.from_matrix(minrots(R[-1:, H][:, :, 2], unit(np.array([[.15, .1, -1.]]))))[0].as_rotvec() * .75)))
            if s == 'L':                                         # the thumb slides out from under the bow and lies beside it; the rear limb sinks to the floor
                T0 = ix['B_L_Finger0']; th = (Wb[:, [T0] + kids(T0)].sum(1) > .5) & (part == 'Hand.L'); bw = part == 'Bow'; a_l = unit(R[-1, BO] @ TIP); lb_ = lambda R_, p_: posed(R_[-1], p_[-1], bw)[:, 2].min() - posed(R_[-1], p_[-1], th)[:, 2].min(); o_ = []
                import grip; grip.setup(); tn = R[-1, T0] @ AX[T0].T @ unit(pos[ix['B_L_Finger02']] - pos[T0]); a_o = unit(np.cross(a_l, tn)); at_ = lambda u, k_=1.: np.outer(D(u[0]) * W * k_, a_l) + np.outer(D(u[1]) * W * k_, a_o)
                def thumb(u, k_=1.): R_, p_ = R.copy(), p.copy(); swing(R_, p_, T0, rv(at_(u, k_))); return R_, p_
                for q_ in range(-90, 91, 10):
                    for o in range(-50, 51, 10): u = (q_, o); A_ = thumb(u); dp = grip.depth(A_[0][-1], A_[1][-1])[0]; o_.append((max(dp - 2.9, 0) + 1000 * max(lb_(*A_), .002) + .02 * (abs(q_) + abs(o)), u))
                o_ = sorted(o_)[:12]; o_ = sorted((c_ + 2 * max(max(grip.depth(*(x[-1] for x in thumb(u, k_)))[0] for k_ in (.25, .5, .75)) - 3.2, 0), u) for c_, u in o_); u = o_[0][1]; A_ = thumb(u); print('thumb turned', u, 'reaches under the bow by mm', round(1000 * lb_(*A_)), 'deep in the bow mm on the way', [round(float(grip.depth(*(x[-1] for x in thumb(u, k_)))[0]), 1) for k_ in (0, .25, .5, .75, 1)]); R, p = A_
                hl_ = posed(R[-1], p[-1], part == 'Hand.L')[:, 2].min(); bz = posed(R[-1], p[-1], bw)[:, 2].min(); tl = np.arcsin(np.clip((bz - hl_) / .60, 0, .07)); swing(R, p, H, rv(np.outer(tl * W, np.cross(a_l, [0, 0, 1.])))); print('bow tilted, degrees', round(np.degrees(tl), 1))
            nm = ['Hand.' + s] + ['Bow'] * (s == 'L'); low = np.array([lowest(R, p, nm, i) if i > 13 else 1. for i in range(n)]); low = np.maximum(even(np.maximum(.003 - low, 0), 1), W * (.003 - low[-1])); low[-1] = .003 - lowest(R, p, nm)
            for i in [H] + kids(H): p[:, i] += np.outer(low, [0, 0, 1.])
            a_, b_ = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_Forearm']; mid = .5 * (p[:, a_] + p[:, H]); el = p[:, b_] - mid; ln = np.linalg.norm(el, axis=1)[:, None]; up = 0.
            def arm(up):
                R_, p_ = R.copy(), p.copy(); e2 = unit(np.array([0, 1., up])); p_[:, b_] = mid + ln * unit(unit(el) * (1 - W[:, None]) + e2 * W[:, None]); Rk = R_[:, H].copy(); limb(R_, p_, s, 'arm', .9985); R_[:, H] = Rk; helpers(R_, p_); return R_, p_
            f_ = lambda u: (lambda A_: min(lowest(*A_, ['Mail.' + s, 'Arm.' + s]) - .002, over_string(A_[0][-1], A_[1][-1]) - .002 if s == 'L' else 9.))(arm(u)); us = np.linspace(-1.5, 3, 46); zs = np.array([f_(u) for u in us]); up = us[int(np.argmax(zs > 0))] if (zs > 0).any() else us[int(zs.argmax())]; print(s, 'elbow raised', round(up, 2), 'lowest mm', round(1000 * f_(up) + 2)); R, p = arm(up)
            for _ in range(4):                                   # hand lower, elbow again: until both lie
                q = .003 - lowest(R, p, nm)
                if abs(q) < .0005: break
                for i in [H] + kids(H): p[:, i] += np.outer(W * q, [0, 0, 1.])
                mid = .5 * (p[:, a_] + p[:, H]); zs = np.array([f_(u) for u in us]); up = us[int(np.argmax(zs > 0))] if (zs > 0).any() else us[int(zs.argmax())]; R, p = arm(up)
        # the recorded fall went on rocking to its last frame (pelvis 7 to 22 degrees, chest rolling 18): from frame 23 it runs out into the resting pose and lies still from frame 32
        u = ss(23, 32, f); E_ = R[-1].copy(); root = p[:, 0] + (p[-1, 0] - p[:, 0]) * u[:, None]; R = np.stack([slerpR(R[:, j_], np.repeat(E_[None, j_], n, 0), u) for j_ in range(len(NM))], 1); pe = p[-1].copy(); q_ = m.fk(R, root); print('chain against the solved resting pose, mm', round(1000 * float(np.abs(q_[-1] - pe)[[j_ for j_ in range(len(NM)) if not NM[j_].startswith(('Arrow', 'Socket'))]].max()), 2)); go = f > 23; p = np.where(go[:, None, None], q_, p)
        # the string stays on the palm side of the forearm all the way down: where it would cut the bracer the wrist bends back
        room = lambda i, q_=0.: (lambda R_, p_: over_string(R_[0], p_[0]))(*turned(i, q_)); ax_ = lambda i: R[i, BO] @ TIP
        def turned(i, q_): R_, p_ = R[i:i + 1].copy(), p[i:i + 1].copy(); swing(R_, p_, HL, rv(D(q_) * ax_(i)[None])); return R_, p_
        r0_ = np.array([room(i) if i > 12 else 9. for i in range(n)]); th = np.zeros(n)
        for i in np.nonzero(r0_ < .0015)[0]:
            for q_ in sorted(np.arange(-60, 60.5, 2), key=abs):
                if room(i, q_) > .002: th[i] = q_; break
            else: print('no room for the string at', i)
        print('string to forearm, mm', (1000 * r0_[13:]).round().astype(int).tolist(), '\nwrist bends back, degrees', th[13:].astype(int).tolist()); sg_ = np.sign(th.sum()) or 1.; th = sg_ * even(np.maximum(sg_ * th, 0), 1) * 1.3; th[-1] = 0 if r0_[-1] >= .0015 else th[-1]; swing(R, p, HL, rv(np.stack([D(th[i]) * ax_(i) for i in range(n)]))); print('after, mm', [round(1000 * over_string(R[i], p[i])) for i in range(13, n)])
        al = sorted(set(part) - {'Arrow.live'}); low = np.array([lowest(R, p, al, i) if i > 16 else 1. for i in range(n)]); up_ = even(np.maximum(.001 - low, 0), 1) * ss(15, 20, f); up_[f >= 32] = max(0, .001 - low[-1]); p = p + np.outer(up_, [0, 0, 1.])[:, None]; print('lifted, mm', (1000 * up_[21:]).round(1).tolist())
        for q in ('Quiver', 'Head', 'Hand.L', 'Hand.R', 'Bow', 'Mail.L', 'Mail.R', 'Arm.L', 'Arm.R', 'Arrows'): z_ = np.array([lowest(R, p, [q], i) for i in range(14, n)]); print('   lowest over the fall', q, round(1000 * z_.min()), 'at frame', 14 + int(z_.argmin()))
        r = helpers(R, p); print('floor in Dead, mm', {q: round(1000 * lowest(R, p, [q])) for q in ('Head', 'Quiver', 'Hand.L', 'Hand.R', 'Bow', 'Mail.L', 'Mail.R', 'Arm.L', 'Arm.R', 'Arrows', 'Fletching', 'Chest')}, 'bow highest', round(1000 * posed(R[-1], p[-1], part == 'Bow')[:, 2].max()))
        q = (R[-1, ix['B_Spine1']] @ AX[ix['B_Spine1']].T).T @ (R[-1, ix['B_Head']] @ AX[ix['B_Head']].T); print('head against chest, degrees', np.degrees(Ro.from_matrix(q).as_rotvec()).round())
    r = helpers(R, p); L = max(abs(np.linalg.norm(p[:, i] - p[:, PAR[i]], axis=1) - np.linalg.norm(pos[i] - pos[PAR[i]])).max() for i in range(len(NM)) if PAR[i] >= 0 and not NM[i].startswith(('Bow', 'Arrow', 'Socket'))); print(f'{k:9s} hand turned at most {a.max():.0f} degrees, bone error mm {1000 * L:.2f}'); d |= {k + '|R': R, k + '|p': p}
for q in 'Rps': n = len(d['Dead|' + q]); d['Dead|' + q] = np.repeat(d['Death|' + q][-1:], n, 0)
S0R, S0p = d['Standing|R'][0], d['Standing|p'][0]
for k, i in (('Attack', 0), ('Attack', -1), ('Hit', 0), ('Hit', -1), ('Fidget', 0), ('Fidget', -1), ('Death', 0)): print(k, i, 'against Standing mm', round(1000 * float(np.abs(d[k + '|p'][i] - S0p)[[j for j in range(68) if not NM[j].startswith(('Arrow', 'Socket'))]].max()), 2))
np.savez(f0, **d)
