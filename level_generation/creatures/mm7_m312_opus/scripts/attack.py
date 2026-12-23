"""Her attack: takes the scissors from the pocket on her left hip, raises them in a reverse grip, steps in and stabs down in front, puts them back.
Trunk, head, left arm: the source clip named in work/sources.json (its change from its first frame, laid on her standing pose). Legs: planted by IK. Right arm: IK on a grip path."""
from mot import *
from scipy.interpolate import Akima1DInterpolator as AK, PchipInterpolator as PC
T = 1.60; BLOW = .80; N = int(round(T * 30)) + 1; t = np.arange(N) / 30
K = dict(don=[(0, 0), (.30, 1.0), (.42, 4), (.54, 7.5), (.64, 9.6), (.72, 11.2), (.80, 13), (.90, 15), (1.0, 16.5), (1.12, 20), (1.24, 24), (1.42, 28), (1.6, 30)],
         reach=[(0, 0), (.20, 1), (.32, 1), (.52, 0), (1.06, 0), (1.22, 1), (1.36, 1), (1.6, 0)], fwd=[(0, 0), (.45, .0), (.60, .03), (.80, -.17), (.95, -.19), (1.05, -.17), (1.24, 0), (1.6, 0)], sink=[(0, 0), (.55, 0), (.80, -.035), (1.0, -.035), (1.24, 0), (1.6, 0)], step=[(0, 0), (.54, 0), (.76, 1), (1.02, 1), (1.24, 0), (1.6, 0)],
         lift=[(0, 0), (.27, 0), (.31, .01), (.42, .15), (1.6, .15)], sink2=[(0, .15), (1.10, .15), (1.17, .12), (1.29, 0), (1.6, 0)], rel=[(.36, (.16, -.36, -.05)), (.46, (.0, -.37, .10)), (.56, (-.09, -.17, .28)), (.64, (-.07, .03, .33)), (.72, (-.04, -.20, .33)), (.80, (.05, -.40, .02)), (.87, (.09, -.34, -.19)), (.97, (.10, -.30, -.25)), (1.06, (.09, -.35, -.18)), (1.18, (.16, -.37, -.05))],
         blade=[(.30, (0, .1, -1)), (.42, (.05, -.35, -.9)), (.54, (.10, -.95, -.2)), (.64, (.08, -1, .0)), (.72, (.05, -.92, -.30)), (.80, (.0, -.62, -.78)), (.90, (0, -.12, -1)), (1.0, (.0, .02, -1)), (1.14, (.02, .02, -1))])
def key(n, x=t, kind=PC): a = K[n]; return kind([q[0] for q in a], np.array([q[1] for q in a], float))(np.clip(x, a[0][0], a[-1][0]))
GRIP = json.load(open(P / 'scripts/grip.json')) if (P / 'scripts/grip.json').exists() else dict(d=.088, palm=.032, thumb=.0, z=.032, tilt=12, fist=[46, 52, 66, 78], reach=[4, 6, 18, 22])
def build(S0, s0, blend):
    d = Donor('att', SRC['Attack'], None); f = key('don'); M = np.zeros((N, d.M.shape[1], 4, 4))
    for j in range(d.M.shape[1]): m = d.M[:, j, :3, :3]; m = m / np.linalg.norm(m, axis=1, keepdims=True); M[:, j, :3, :3] = Slerp(np.arange(len(m)), Ro.from_matrix(m))(f).as_matrix(); M[:, j, :3, 3] = np.c_[[np.interp(f, np.arange(len(m)), d.M[:, j, c, 3]) for c in range(3)]].T
    D = lambda n, k=1.: (lambda q: rv(Ro.from_matrix(q @ q[0].T).as_rotvec() * k))(M[:, d.i[n], :3, :3])
    R = np.repeat(S0[None], N, 0); r = key('reach'); own = lambda yaw, lean: rv(np.outer(r, [math.radians(lean), 0, 0])) @ rv(np.outer(r, [0, 0, math.radians(yaw)]))
    sp, s1, hd = D('Bip01 Spine1', .72), D('Bip01 Spine2', .78), D('Bip01 Head', .55); setb = lambda n, q: R.__setitem__((slice(None), ix[n]), q @ S0[ix[n]])
    setb('B_Pelvis', slerp(np.repeat(np.eye(3)[None], N, 0), own(10, 3) @ sp, .38)); setb('B_Spine', own(18, 8) @ sp); setb('B_Spine1', own(30, 12) @ s1); setb('B_Neck', own(18, 5) @ slerp(s1, hd, .5)); setb('B_Head', own(12, 7) @ hd)
    for S_ in 'LR': setb(f'B_{S_}_Clavicle', own(30, 12) @ s1)
    q = R[:, ix['B_R_Clavicle']]; R[:, ix['B_R_Clavicle']] = rv(np.outer(np.maximum(r, ss(.70, .80, t) * (1 - ss(1.0, 1.2, t)) * .7) * math.radians(34), [0, 0, 1.])) @ rv(np.outer(ss(.40, .60, t) * (1 - ss(.72, .84, t)) * math.radians(20), [0, 1., 0])) @ q
    # left arm: the donor's directions
    for a, b, i in (('UpperArm', 'Forearm', 'UpperArm'), ('Forearm', 'Hand', 'Forearm')):
        v = un(M[:, d.i['Bip01 L ' + b], :3, 3] - M[:, d.i['Bip01 L ' + a], :3, 3]); w = np.array([np.cross(v[0], x) for x in v]); an = np.arctan2(np.linalg.norm(w, axis=1), v @ v[0]); q = rv(un(w + 1e-12) * (an * .85)[:, None]); R[:, ix['B_L_' + i]] = rv(np.outer(r * math.radians(20), [.5, -1., 0])) @ q @ S0[ix['B_L_' + i]]
    lh = ix['B_L_Hand']; R[:, lh] = R[:, ix['B_L_Forearm']] @ (S0[ix['B_L_Forearm']].T @ S0[lh]); R[:, ix['B_L_ForearmTwist']] = R[:, ix['B_L_Forearm']] @ (S0[ix['B_L_Forearm']].T @ S0[ix['B_L_ForearmTwist']]); R[:, ix['B_L_UpperArmTwist']] = R[:, ix['B_L_UpperArm']] @ (S0[ix['B_L_UpperArm']].T @ S0[ix['B_L_UpperArmTwist']]); fingers(R, 'L', RELAX)
    p0 = fk(S0[None], s0[None])[0]; hip = lambda R, p: (p[:, ix['B_L_Thigh']] + p[:, ix['B_R_Thigh']]) / 2; root = np.repeat(s0[None], N, 0).copy(); p = fk(R, root); root += (p0[ix['B_L_Thigh']] + p0[ix['B_R_Thigh']]) / 2 - hip(R, p); root[:, 1] += key('fwd'); root[:, 2] += key('sink'); p = fk(R, root); st = key('step')
    plant(R, root, S0, s0, dict(R=(-.27 * st, .055 * np.sin(math.pi * st))))
    p = fk(R, root); R, nodes = skirt(R, root); arms(R, root, 'Attack', 'L'); ringlets(R, False, root=root, name='Attack'); tails(R, root); p = fk(R, root); pq, pt = pocketed(R, p)
    # The grip is solved: the scissors tip in the pocket to the pose the fist will hold them in, the hand path is corrected until it arrives there,
    # They turn 60 degrees about their own axis as she takes them: the ring beside the wrist would else sit in the cuff.
    # and from the frame the fist has closed (FA) to the frame it opens (FR) they are rigid in the hand.
    FA, FR = 9, 39; R0, pq0, pt0 = R.copy(), pq.copy(), pt.copy(); low_ = pt0 - pq0[:, :, 2] * .138; tip_ = ss(.09, .27, t) * (t < .7) + (1 - ss(1.33, 1.50, t)) * (t >= .7); near_ = (1 - ss(.30, .46, t)) * (t < .7) + ss(1.10, 1.28, t) * (t >= .7); tilt_ = np.radians(GRIP.get('lean', 19)) * tip_; pq = rv(np.outer(tilt_, [1., 0, 0])) @ pq0 @ rv(np.outer(-np.radians(60) * tip_, [0, 0, 1.])); pt = low_ + pq[:, :, 2] * .138; Goff = np.zeros((N, 3)); roll = 0.; bfix = np.zeros((2, 3))
    for rep in range(12):
        R = R0.copy(); p = fk(R, root)
        s, u, fo, h = (ix['B_R_' + k] for k in ('UpperArm', 'UpperArm', 'Forearm', 'Hand')); sh = p[:, u]; l1, l2 = np.linalg.norm(Bp[fo] - Bp[u]), np.linalg.norm(Bp[h] - Bp[fo]); z = GRIP['z']; ax = pq[:, :, 2]
        pocket = pt + ax * (z + np.minimum(key('lift'), 9) * (t < .7) + key('sink2') * (t >= .7))[:, None]; pocket[:, 1] -= .75 * np.where(t < .7, np.minimum(key('lift'), 9), key('sink2')) ; G = sh + key('rel', kind=AK); wp = (1 - ss(.34, .50, t)) * (t < .7) + ss(1.04, 1.20, t) * (t >= .7); G = pocket * wp[:, None] + G * (1 - wp[:, None]) + Goff; B = un(key('blade', kind=PC)); B = un(np.einsum('nab,nb->na', rv(np.where((t < .7)[:, None], bfix[0], bfix[1])), -ax) * wp[:, None] + B * (1 - wp[:, None]))
        rr = ss(0, .20, t) * (1 - ss(.38, .64, t)) + ss(.96, 1.22, t) * (1 - ss(1.42, 1.6, t)); pole = np.repeat([[-.75, .15, -.65]], N, 0) + np.outer(rr, [-1.0, -1.0, 1.1]) + np.outer(ss(.44, .58, t) * (1 - ss(.74, .84, t)), [-.3, .1, .35]); tl = math.radians(GRIP['tilt']); H = np.repeat((p0[h] - G[0])[None] * 0, N, 0); hd_ = un(np.repeat([[1., -.3, 0]], N, 0)); lim = math.radians(24)
        for it in range(60):
            # hand frame: knuckles h, thumb a, palm m; blade = -(a cos tilt) + h sin tilt
            m = un(np.cross(-B, hd_)); th = np.cross(hd_, m) * -1; th = un(np.cross(m, hd_)) * np.sign((np.cross(m, hd_) * -B).sum(1))[:, None]
            W_ = G - hd_ * GRIP['d'] - m * GRIP['palm'] - th * GRIP['thumb']; e, c = ik(sh, W_, l1, l2, pole); fd = un(c - e)
            # knuckle direction wanted by the blade, in the plane of blade and forearm, then wrist limits
            m2 = un(np.cross(-B, fd)); want = np.cos(tl) * un(np.cross(m2, -B)) * np.sign((np.cross(m2, -B) * fd).sum(1))[:, None] + math.sin(tl) * B; an = np.arctan2((np.cross(fd, want) * m2).sum(1), (fd * want).sum(1)); an = soft(an, lim); new = np.einsum('nab,nb->na', rv(m2 * an[:, None]), fd); hd_ = un(hd_ * .5 + new * .5)
        m = un(np.cross(-B, hd_)); th = un(np.cross(m, hd_)); th *= np.sign((th * -B).sum(1))[:, None]; m = np.cross(th, hd_); G2 = c + hd_ * GRIP['d'] + m * GRIP['palm'] + th * GRIP['thumb']
        zs = un(th * math.cos(tl) - hd_ * math.sin(tl)); xs = np.cross(m, zs); SQ = np.stack([xs, m, zs], -1) @ rv([0, 0, roll]); SP = G2 - zs * z
        F1r = BR[h]; h0, a0 = F1r[:, 0], F1r[:, 1]; HR = np.stack([hd_, th, np.cross(hd_, th)], -1) @ np.c_[h0, a0, np.cross(h0, a0)].T @ BR[h]
        nr = un(np.cross(Bp[fo] - Bp[u], Bp[h] - Bp[fo])); nn = un(np.cross(e - sh, c - e)); A = R.copy(); A[:, u] = triad(un(e - sh), nn) @ triad(un(Bp[fo] - Bp[u]), nr).T @ BR[u]; A[:, fo] = triad(fd, nn) @ triad(un(Bp[h] - Bp[fo]), nr).T @ BR[fo]
        set_hand(A, 'R', HR, 60.); w = ss(0, .25, t) * (1 - ss(1.355, 1.60, t))
        for k in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand'): j = ix['B_R_' + k]; R[:, j] = slerp(R[:, j], A[:, j], w)
        g_ = ss(.21, .29, t) * (1 - ss(1.30, 1.38, t)); op = np.maximum(ss(.02, .20, t) * (1 - g_), 0) * (1 - ss(1.38, 1.6, t)); fingers(R, 'R', [RELAX[k] * (1 - g_ - op) + GRIP['reach'][k] * op + (GRIP['fist'] if k > 1 else RELAX)[k] * g_ for k in range(4)], (46, 52, g_))
        Lq = T_(HR) @ SQ; Lp = np.einsum('nba,nb->na', HR, SP - c); arms(R, root, 'Attack', 'R'); p = fk(R, root); SQ = R[:, h] @ Lq; SP = p[:, h] + np.einsum('nab,nb->na', R[:, h], Lp); j = ix['Scissors']
        Lq, Lp = Lq[N // 2], Lp[N // 2]; SQ = R[:, h] @ Lq; SP = p[:, h] + R[:, h] @ Lp                # one relation for the whole clip
        E = pq[FA].T @ SQ[FA]; a_ = math.atan2(E[1, 0] - E[0, 1], E[0, 0] + E[1, 1]); roll -= a_ if rep < 4 else 0
        Gh = SP + SQ[:, :, 2] * z; tq = pq0.copy(); res = np.zeros((2, 3)); tn = []
        for q_, (k_, side) in enumerate(((FA, t < .7), (FR, t >= .7))):
            a0 = pq0[k_][:, 2]; a1 = un(Gh[k_] - low_[k_]); v_ = np.cross(a0, a1); an_ = math.atan2(np.linalg.norm(v_), a0 @ a1); a1 = rv(un(v_) * min(an_, math.radians(42))) @ a0; w_ = np.cross(SQ[k_][:, 2], a1); e_ = un(w_ + 1e-12) * math.atan2(np.linalg.norm(w_), SQ[k_][:, 2] @ a1); bfix[q_] += .7 * e_; O = rv(e_) @ SQ[k_]; tq[side] = slerp(pq0[side], pq0[side] @ (pq0[k_].T @ O), tip_[side]); tn.append(math.degrees(min(an_, 9)))
        pq = pq * .3 + tq * .7 if rep < 5 else tq; u_, _, vt_ = np.linalg.svd(pq); pq = u_ @ vt_; pt = low_ + pq[:, :, 2] * .138; res = pt - SP; Goff = Goff + (res[FA][None] * (t < .7)[:, None] + res[FR][None] * (t >= .7)[:, None]) * near_[:, None] * .5
        print('  grip', rep, 'left mm', (np.linalg.norm(res[[FA - 1, FA, FR, FR + 1]], axis=1) * 1000).round(1), 'angle left', np.degrees(Ro.from_matrix(T_(pq[[FA, FR]]) @ SQ[[FA, FR]]).magnitude()).round(1), 'lean', np.round(tn), {n_: WHO[n_] for n_ in (8, 9, 39) if n_ in WHO})
    pq, pt = pq0.copy(), pt0.copy()                          # the last millimetres: the pocketed scissors go exactly to the held pose, their tip shifting inside the pocket
    for k_, side in ((FA, t < .7), (FR, t >= .7)):
        rq = pq0[k_].T @ SQ[k_]; rt = pq0[k_].T @ (SP[k_] - SQ[k_][:, 2] * .138 - low_[k_]); q_ = slerp(pq0, pq0 @ rq, tip_); l_ = low_ + np.einsum('nab,b->na', pq0, rt) * tip_[:, None]; pq[side] = q_[side]; pt[side] = (l_ + q_[:, :, 2] * .138)[side]; print('  tip shifts in the pocket mm', (rt * 1000).round(1))
    j = ix['Scissors']; hold = ((np.arange(N) >= FA) & (np.arange(N) <= FR)) * 1.; R[:, j] = np.where(hold[:, None, None] > 0, SQ, pq); p[:, j] = np.where(hold[:, None] > 0, SP, pt); CL['Attack|R'], CL['Attack|p'] = R, p
    tip = p[:, j] - R[:, j][:, :, 2] * .138; v = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30; sw = np.degrees(np.arccos(np.clip((fd * hd_).sum(1), -1, 1))); jump = lambda k: np.degrees(Ro.from_matrix(T_(R[:-1, ix[k]]) @ R[1:, ix[k]]).magnitude()).max(); np.savez(P / 'work/attack.npz', tip=tip, G=G, G2=G2, hold=hold, wrist=sw, t=t, SQ=SQ, SP=SP)
    print('tip speed peak', v.max().round(2), 'at', t[v.argmax()] + 1 / 60, 'blow', BLOW, 'tip', tip[int(BLOW * 30)].round(2), 'grip', G2[int(BLOW * 30)].round(2)); print('path missed mm', (np.linalg.norm(G - G2, axis=1) * 1000)[(t > .25) & (t < 1.33)].round().astype(int)); print('wrist', sw[(t > .2) & (t < 1.4)].round().astype(int)); A_ = {k: np.degrees(Ro.from_matrix(T_(R[:-1, ix['B_R_' + k]]) @ R[1:, ix['B_R_' + k]]).magnitude()).round().astype(int) for k in ('UpperArm', 'Forearm', 'Hand')}; print(*[f'{k} {v}' for k, v in A_.items()], sep='\n'); print('hand-over mm', (np.linalg.norm(SP - pt, axis=1) * 1000)[[7, 8, 9, 10, 38, 39, 40, 41]].round()); print('turn/frame', {k: jump('B_R_' + k).round() for k in ('UpperArm', 'Forearm', 'ForearmTwist', 'Hand')})
