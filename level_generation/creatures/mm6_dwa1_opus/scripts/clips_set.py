# The clips themselves (run by clips.py). AUDITION=1 writes the raw donor clips on our body instead.
import os
if os.environ.get('AUDITION'):
    for nm, src, clip in (('chop', 'dwarf', 'chop'), ('Kchop', 'king', 'chop'), ('Kchop2', 'king', 'chop2'), ('stand', 'dwarf', 'stand'), ('Kstand', 'king', 'stand'), ('Kidle', 'king', 'idle'), ('flinch', 'dwarf', 'flinch'), ('Kflinch', 'king', 'flinch'), ('Kflinch2', 'king', 'flinch2'), ('Kfall1', 'king', 'fall1'), ('fall1', 'dwarf', 'fall1')):
        O, t = sample(src, clip); R, dr, K = body(src, O); 
        for s in 'LR':
            for x in ('Thigh', 'Calf', 'Foot'): R[:, ix[f'B_{s}_{x}']] = O[f'{s}_{x}']
        R = lefthand(wield(R, O['R_Hand'][:, :, 1])); R = finish(R); root = HIP0 + dr; p = fk(R, root); CL[nm + '|R'], CL[nm + '|p'] = R, p
    for nm, src, clip in (('walk', 'dwarf', 'walk'), ('Kwalk', 'king', 'walk'), ('run', 'dwarf', 'run'), ('Krun', 'king', 'run')):
        O, t = sample(src, clip); R, dr, K = body(src, O)
        for s in 'LR':
            for x in ('Thigh', 'Calf', 'Foot'): R[:, ix[f'B_{s}_{x}']] = O[f'{s}_{x}']
        R = lefthand(wield(R, CARRY)); R = finish(R); root = HIP0 + dr; p = fk(R, root); CL[nm + '|R'], CL[nm + '|p'] = R, p
else:
    ARMOUT = {'L': 6.0, 'R': 6.0}
    def arms(R): 
        for s in 'LR': R = spread(R, s, ARMOUT[s])
        return R
    # --- standing: the donor's stand with breathing
    n = 79; t = np.arange(n) / 30; O, _ = sample('dwarf', 'stand', dur=(n - 1) / 30); O = {k: full(n, x[0]) for k, x in O.items()}; br = np.sin(2 * math.pi * t / t[-1]); br2 = np.sin(2 * math.pi * t / t[-1] - .9)
    R, dr, K = body('dwarf', O, lean=.014 * br); R = spread(R, 'L', -3.); R = spread(R, 'R', -3.); R = spread(R, 'L', 1.6 * br2, 1.2 * br); R = spread(R, 'R', 1.6 * br2, 1.0 * br); R = lefthand(wield(R, CARRY + np.outer(br2, (0, .02, .02))), curl=.12); root = full(n, HIP0) + np.outer(br, (0, 0, .0025)) + np.outer(np.sin(2 * math.pi * t / t[-1] + .6), (.004, 0, 0)); R, root = planted(R, root)
    put('Standing', R, root, True); ST, st = CL['Standing|R'][0].copy(), CL['Standing|p'][0][0].copy()
    LHAND = (0.0, 0.0, .12)
    def doing(k): return not ONLY or k in ONLY      # ONLY=Attack,Death solves these alone
    def once(src, clip, warp, ein=.14, eout=.24, lean=None, gain=1.0, haft=None, hipx=(1, 1, 1), curl=None, extra=None, roll=0.0, tip=0.0, share=1.0, hold=None):
        """One donor clip on planted feet that starts and ends in the stand. haft: where the axe points, as {time: direction} on top of the donor's own (None = donor)."""
        O, t = sample(src, clip, warp); n = len(t); R, dr, K = body(src, O, 0.0 if lean is None else np.interp(t, *zip(*lean)), trunk_gain=gain); R = arms(R)
        if extra: R = extra(R, t)
        root = HIP0 + dr * np.array(hipx); w = np.maximum(1 - ss(0, ein, t), ss(t[-1] - eout, t[-1], t)); b = O['R_Hand'][:, :, 1]
        if haft is not None: ks = sorted(haft); q = unit(np.stack([np.interp(t, ks, [unit(np.array(haft[k], float))[c] if haft[k] is not None else 0 for k in ks]) for c in range(3)], 1)); m = np.interp(t, ks, [0 if haft[k] is None else 1 for k in ks]); b = unit(b * (1 - m)[:, None] + q * m[:, None]) if any(haft[k] is None for k in ks) else q
        wb = hold if hold is not None else (.30, .45); u = np.maximum(1 - ss(0, wb[0], t), ss(t[-1] - wb[1], t[-1], t))[:, None]; b = unit(gf(unit(CARRY * u + b * (1 - u)), 1.0, axis=0, mode='nearest'))
        Rb, root = blend(R.copy(), root, ST, st, w); c_ = np.interp(t, *zip(*curl)) if curl else .12; r_ = np.interp(t, *zip(*roll)) if isinstance(roll, list) else roll; tp = np.interp(t, *zip(*tip)) if isinstance(tip, list) else tip; R = lefthand(wield(Rb, b), r_, tp, c_); return R, root, t
    def inchest(R, root, q):                                # points (n,3) given in the rest pose, carried along by the chest
        i = ix['B_Spine1']; q = np.broadcast_to(np.asarray(q, float), (len(R), 3)); return fk(R, root)[:, i] + np.einsum('nij,nj->ni', R[:, i] @ BR[i].T, q - Bp[i])
    from scipy.interpolate import PchipInterpolator
    def way(t, k, q): return gf(PchipInterpolator(k, np.array(q, float))(t), 1.2, axis=0, mode='nearest')
    # --- attack: the king's overhead chop. The game fits the time up to the blow into 0.50 s, so the wind-up is short (blow at 0.64 s = 1.28 times);
    if doing('Attack'):
        # he steps into it with the left foot, the right heel lifts and the hips go with the axe, then everything comes back.
        TM = ([0, .34, .62, .74, .80, .86, 1.02, 1.60], [0, .27, .46, .57, .64, .70, .86, 1.46]); tm = lambda x: float(np.interp(x, *TM)); I = lambda t, xs, ys: np.interp(t, [tm(x) for x in xs], ys); KEY = lambda L: [(tm(a_), b_) for a_, b_ in L]; ta_ = np.arange(45) / 30; WLIM[0] = -.40 - .32 * ss(.52, .59, ta_) * (1 - ss(.70, .84, ta_))      # the wrist whips the head forward for an instant at the blow
        R, root, t = once('king', 'chop', KEY([(0, 0), (.34, .17), (.62, .31), (.74, .37), (.86, .45), (1.02, .53), (1.60, 1.0)]), lean=KEY([(0, 0), (.4, -.04), (.70, -.04), (.88, -.06), (1.05, -.10), (1.6, 0)]), hipx=(.6, .55, .5), curl=KEY([(0, .12), (.35, .85), (1.2, .85), (1.6, .12)]), hold=(.24, .45), extra=lambda R, t: spread(spread(R, 'R', I(t, [0, .35, .5, .70, .82, 1.6], [0, 0, -9, -9, 0, 0])), 'L', I(t, [0, .2, .62, .80, 1.6], [0, -7, -10, 0, 0]), I(t, [0, .2, .62, .80, 1.6], [0, -8, -4, 0, 0])))
        cy = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; cy = np.minimum(0, np.arctan2(cy[:, 1, 0], cy[:, 0, 0]) + .10); LEGS = ('Thigh', 'Calf', 'Foot', 'Toe', 'Pelvis', 'Skirt')      # wind-up: a little less twist of the chest, and the head goes with it, so that the left shoulder plate stays clear of the beard
        for i, m in enumerate(NM):
            if not any(x in m for x in LEGS): k = .34 if m in ('B_Neck', 'B_Head') else -.13 if m == 'B_Spine' else -.26; R[:, i] = rv(np.outer(cy * k, (0, 0, 1))) @ R[:, i]
        fwd_ = ss(.36, .64, t) * (1 - ss(.92, 1.30, t)); back_ = ss(.04, .30, t) * (1 - ss(.34, .50, t)); drop_ = gf(I(t, [0, .35, .66, .86, 1.05, 1.60], [0, .008, .010, .050, .045, 0]), 1.5, mode='nearest'); root = root + np.outer(fwd_, (0, -.105, 0)) + np.outer(back_, (-.010, .022, 0)) - np.outer(drop_, (0, 0, 1))
        HB = haftof(R); up_ = ss(.10, .36, t) * (1 - ss(.48, .59, t)); R = armik(R, root, 'R', inchest(R, root, way(t, [0, .18, .35, .45, .54, 1.6], [(-.34, -.22, 1.00), (-.34, -.20, 1.08), (-.345, -.09, 1.275), (-.335, .040, 1.340), (-.325, .03, 1.350), (-.325, .03, 1.350)])), (-.80, -.45, .10), up_); R = wield(R, HB)      # axe up beside the head, then laid back over the shoulder, the elbow out and at the height of the face (atb, atc); never a straight arm over the head
        w2 = ss(.05, .24, t) * (1 - ss(1.04, 1.34, t)); m_ = ss(.46, .68, t)[:, None]; want = unit(np.array([-.25, .85, -.45]) * (1 - m_) + np.array([-.1, .35, -.95]) * m_); cl = I(t, [0, .35, 1.2, 1.6], [.12, .9, .9, .12]); R = lefthand(R, palmrollv(R, want, w2), 0.0, cl)
        HB = haftof(R); WR = fk(finish(R.copy()), root)[:, ix['B_R_Hand']]; out_ = ss(.49, .59, t) * (1 - ss(1.06, 1.34, t)); po_ = way(t, [0, .56, .68, .82, .95, 1.6], [(-.80, .05, .55), (-.80, .05, .55), (-.86, .05, .35), (-.94, .05, -.05), (-.94, .05, -.30), (-.94, .05, -.30)]); of_ = way(t, [0, .54, .60, .64, .70, .80, .95, 1.1, 1.6], [(-.02, 0, 0), (-.03, 0, .01), (-.12, .02, .02), (-.15, .02, .04), (-.13, .02, .08), (-.06, .02, .12), (-.04, -.02, .10), (-.04, -.03, .03), (-.04, -.03, .01)]); R = armik(R, root, 'R', WR + of_, po_, out_)
        kh = [0, .48, .54, .575, .605, .64, .68, .78, .95, 1.6]; hv = unit(way(t, kh, [(0, .95, .3), (0, .95, .3), (.02, .55, .83), (.02, -.05, 1.0), (.02, -.68, .73), (.01, -.93, .36), (0, -.985, .15), (0, -.96, .25), (-.10, -.88, .46), (-.10, -.88, .46)])); q = (ss(.50, .56, t) * (1 - ss(.90, 1.12, t)))[:, None]; R = wield(R, unit(HB * (1 - q) + hv * q))      # the head of the axe overtakes the hand, so that the edge leads      # on the way back the elbow swings out, clear of plait and skirt
        u1, u2 = np.clip((t - .40) / .20, 0, 1), np.clip((t - 1.00) / .26, 0, 1); go = u1 ** 2 * (3 - 2 * u1) - u2 ** 2 * (3 - 2 * u2); lift_ = .050 * np.sin(math.pi * u1) ** 1.2 + .034 * np.sin(math.pi * u2) ** 1.2; heel = np.radians(24) * ss(.44, .64, t) * (1 - ss(.90, 1.20, t)); fr_ = yawm(math.radians(-14)) @ [-math.sin(math.radians(14)), -math.cos(math.radians(14)), 0]; anc = fr_ * .100 + [0, 0, .030 - ANK]; Rp = rv(np.outer(heel, np.cross([0, 0, 1.], fr_)))
        A_ = {'L': full(len(t), FP['L']) + np.outer(go, (.012, -.125, 0)) + np.outer(lift_, (0, 0, 1)), 'R': full(len(t), FP['R']) + anc - np.einsum('nij,j->ni', Rp, anc)}; F_ = {'L': full(len(t), FR_['L']), 'R': Rp @ FR_['R']}; R, root = ik(R, root, A_, F_, {'L': full(len(t), unit(fwd['L'])), 'R': Rp @ unit(fwd['R'])}); i = ix['B_R_Toe0']; R[:, i] = full(len(t), FR_['R']) @ BR[ix['B_R_Foot']].T @ BR[i]      # the toes stay flat under the lifted heel
        out_ = 1 - ss(1.00, 1.24, t); nod_ = np.radians(13) * ss(.46, .64, t) * out_; NA, NB, N0, N1 = map(float, os.environ.get('NODQ', '20,.8,.50,.70').split(',')); nod2 = np.radians(NA) * ss(N0, N1, t) * out_      # bent over the blow he keeps the chin lower, so that nape and tail do not sink into the collar; from .50 s on lower still (the hit is at .633 s)
        for m, k, k2 in (('B_Neck', .5, NB), ('B_Head', 1., 1.)): i = ix[m]; R[:, i] = rx(nod_ * k + nod2 * k2) @ R[:, i]
        put('Attack', R, root); WLIM[0] = -.44; pv = CL['Attack|p']; print('attack line: pelvis mm', (np.ptp(pv[:, 0], axis=0) * 1000).round(), 'head', (np.ptp(pv[:, ix['B_Head']], axis=0) * 1000).round(), 'wrist tip deg', np.degrees(np.arcsin((R[:, ix['B_R_Hand']][:, :, 1] * R[:, ix['B_R_Forearm']][:, :, 0]).sum(1))).round()[::3].tolist())
    # --- hit: a short jolt: ducks, rocks back; the left arm swings out below the chest, the axe out to his right, and back (wia..wic)
    if doing('Hit'):
        R, root, t = once('dwarf', 'flinch', [(0, 0), (.20, .22), (.40, .56), (1.0, 1.4)], ein=.12, eout=.28, gain=.85, hipx=(.6, .6, .6), haft={0: CARRY, .34: (-.30, -.92, -.10), .54: (-.30, -.92, -.10), 1.0: CARRY}, curl=[(0, .12), (.25, .30), (1.0, .12)])
        w = ss(.01, .28, t) * (1 - ss(.45, .92, t)); R = calmrot(R, ['B_R_UpperArm', 'B_R_Forearm', 'B_L_UpperArm', 'B_L_Forearm', 'B_Head', 'B_Neck'], 1.3, ss(0, .07, t) * ss(0, .07, t[::-1])); R = wield(R, unit(gf(haftof(R), 1.0, axis=0, mode='nearest'))); R = armik(R, root, 'L', inchest(R, root, (.44, -.27, .775)), (.85, .30, -.10), w); R = spread(R, 'R', 10 * w, 0); HB = haftof(R); R = wield(R, HB); R = lefthand(R, 0.0, 0.0, .12 + .22 * w); R, root = planted(R, root); put('Hit', R, root)
    # --- fidget: haft up in front of the belly, the axe head goes over to the shoulder and comes down again (fia..fif)
    if doing('Fidget'):
        T_ = 2.8; R, root, t = once('king', 'idle', [(0, 0), (T_, 3.0)], ein=.35, eout=.45, hipx=(.5, .5, .5), haft={0: CARRY, .35: CARRY, .95: (-.22, -.32, .92), 1.25: (-.26, -.16, .95), 1.60: (-.42, .14, .90), 1.95: (-.42, .12, .90), 2.35: (-.16, -.62, .60), T_: CARRY}, hold=(.30, .40)); R, root = planted(R, root)
        WS = CL['Standing|p'][0][ix['B_R_Hand']]; HB = haftof(R); w = ss(.10, .60, t) * (1 - ss(2.15, 2.70, t)); q = way(t, [0, .35, .95, 1.25, 1.60, 1.95, 2.35, T_], [(-.36, -.14, .66), (-.33, -.24, .70), (-.225, -.315, .800), (-.230, -.315, .815), (-.275, -.275, .865), (-.275, -.275, .860), (-.30, -.27, .74), (-.36, -.14, .66)])
        R = armik(R, root, 'R', inchest(R, root, q), (-.85, .30, -.45), w); R = lefthand(wield(R, HB), curl=np.interp(t, [0, .9, 2.0, T_], [.12, .35, .35, .12])); put('Fidget', R, root)
    # --- gaits: trunk and arms of the donor, feet on a clean path: constant speed on the ground, heel strike, roll over the toe joint
    def calm(R, c):
        """The head's path in a gait (HEAD_BOB.md). Every trunk joint turns about its own upright axis first and leans afterwards, so the lean always points ahead; then the swing of nod and roll about the loop's
        mean is scaled per joint (c[joint] = nod, roll, turn), the standing side lean taken down to c['mean'], and only the first three harmonics stay."""
        for b_ in ('Pelvis', 'Spine', 'Spine1', 'Neck', 'Head'):
            i_ = ix['B_' + b_]; e = np.unwrap(Ro.from_matrix(R[:-1, i_] @ BR[i_].T).as_euler('XYZ'), axis=0); f_ = np.fft.rfft(e, axis=0); f_[1:4] *= c[b_]; f_[4:] = 0; f_[0, 1] *= c['mean']; e = np.fft.irfft(f_, len(e), axis=0); R[:-1, i_] = Ro.from_euler('XYZ', e).as_matrix() @ BR[i_]; R[-1, i_] = R[0, i_]
        return R
    SO = {s: V[SOLE & (V[:, 0] * k > 0)] for s, k in (('L', 1), ('R', -1))}
    def gait(name, src, clip, T, stride, stance, y0, lift, up, strike, toeoff, hip, width, lean, armfw=0, armout=0, gain=1.0, swing=1.0, headup=.0, bounce=0.0, close=None, turn=6, elbow=0, tilt=0.0, upright=0.0, quiet=None):
        n = round(T * 30) + 1; T = (n - 1) / 30; O, t = sample(src, clip, close=(1 / 30 if close is None else close), dur=T); R, dr, K = body(src, O, lean, headup, gain); R = arms(R); ph = t / T; q_ = Ro.from_matrix(R[:, 0] @ BR[0].T); e_ = q_.as_rotvec(); print(name, 'pelvis turn deg x y z', np.degrees(e_).min(0).round(), np.degrees(e_).max(0).round()); R[:, 0] = Ro.from_rotvec(e_ * [.15, .8, 1]).as_matrix() @ BR[0]
        if tilt:                                           # in a run the hips lean with the chest, so the breastplate does not hang over the belt
            pit = lambda i_: np.arctan2((R[:, i_] @ BR[i_].T)[:, 2, 1], (R[:, i_] @ BR[i_].T)[:, 2, 2]); wrap_ = lambda x: gf(x[:-1], 1., mode='wrap')[np.r_[0:n - 1, 0]]; low_ = {i for i, m in enumerate(NM) if m == 'B_Pelvis' or m.startswith('Skirt') or any(x in m for x in ('Thigh', 'Calf', 'Foot', 'Toe'))}; q = rx(-upright * wrap_(pit(ix['B_Spine1']))); par_ = g['parent'].astype(int); under = lambda j: j >= 0 and (j == ix['B_Neck'] or under(par_[j])); top_ = [j for j in range(len(NM)) if j not in low_ and not under(j) and j != 0]; R[:, top_] = np.einsum('nij,nkjl->nkil', q, R[:, top_]); more = tilt * pit(ix['B_Spine1']) - pit(0); more = gf(more[:-1], 1., mode='wrap')[np.r_[0:n - 1, 0]]
            for i_, f_ in ((0, 1.), (ix['B_Spine'], .5)): R[:, i_] = rx(more * f_) @ R[:, i_]
        R = calm(R, quiet); dr = dr * [quiet['side'], 1, 1]
        fy = O['L_Foot.p'][:, 1] - O['Pelvis.p'][:, 1]; k0 = np.angle(np.exp(2j * math.pi * ph[:-1]) @ (-(fy[:-1] - fy[:-1].mean()))) / (2 * math.pi)      # phase in which his left foot is farthest ahead
        v = stride / T; st_ = stance; A, F, TOE = {}, {}, {}
        for s, off in (('L', 0), ('R', .5)):
            q = (ph - k0 - off + .06) % 1; k = 1 if s == 'L' else -1; tr = v * T * st_; f0 = yawm(math.radians(-k * (14 - turn))) @ FOOT0[s]; yw = np.array([k * math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0]); u = np.clip((q - st_) / (1 - st_), 0, 1); d_ = v * T * (1 - st_)
            y = np.where(q < st_, y0 - tr / 2 + tr * q / st_, 0); h0, h1 = y0 + tr / 2, y0 - tr / 2; m = d_; y = np.where(q >= st_, h0 * (2 * u ** 3 - 3 * u ** 2 + 1) + m * (u ** 3 - 2 * u ** 2 + u) + h1 * (3 * u ** 2 - 2 * u ** 3) + m * (u ** 3 - u ** 2), y)
            pit = np.interp(q, [0, .10, st_ - up, st_, st_ + (1 - st_) * .28, st_ + (1 - st_) * .75, 1], [strike, 0, 0, -toeoff, -toeoff * 1.15, strike * .6, strike]); pit = gf(np.r_[pit[:-1]], .7, mode='wrap')[np.r_[0:n - 1, 0]]; hgt = lift * np.sin(math.pi * u) ** 1.3 * (q >= st_)
            ax_ = np.array([math.cos(math.radians(turn)), k * math.sin(math.radians(turn)), 0]); Rp = rv(np.outer(-np.radians(pit), ax_)); ank = np.c_[np.full(n, k * width), y, full(n, ANK)] ; toe = yw * .100 + [0, 0, .030 - ANK]; heel = -yw * .085 + [0, 0, -ANK]; anc = np.where((pit < 0)[:, None], toe, heel); A[s] = ank + anc - np.einsum('nij,nj->ni', Rp, anc) + np.outer(hgt, (0, 0, 1)); F[s] = Rp @ f0; TOE[s] = np.minimum(0, pit) * (1 - ss(.15, .55, u)); TOE[s] = gf(TOE[s][:-1], .8, mode='wrap')[np.r_[0:n - 1, 0]]; TOE[s] = (TOE[s], ax_)
        for s in 'LR':
            R = spread(R, s, armout, armfw)
            if elbow: R = bendarm(R, s, elbow)
        root = full(n, HIP0) * [0, 1, 1] + np.c_[dr[:, 0] - dr[:-1, 0].mean(), 0 * ph, dr[:, 2] - dr[:-1, 2].mean() if bounce is None else bounce * np.cos(4 * math.pi * (ph - k0) + math.pi)]; root[:, 2] += hip; R, r2 = ik(R, root, A, F, {s: full(n, unit([(.14 if s == 'L' else -.14), -1, 0])) for s in 'LR'})
        dz = r2[:, 2] - root[:, 2]; dz = gf(np.minimum.reduce([np.roll(dz[:-1], j) for j in (-1, 0, 1)]), 1.0, mode='wrap')[np.r_[0:n - 1, 0]]; root[:, 2] += dz; lo_ = root[:, 2].min(); root[:, 2] = lo_ + quiet['up'] * (root[:, 2] - lo_); R, root = ik(R, root, A, F, {s: full(n, unit([(.14 if s == 'L' else -.14), -1, 0])) for s in 'LR'})
        for s in 'LR': a_, ax_ = TOE[s]; i = ix[f'B_{s}_Toe0']; R[:, i] = rv(np.outer(np.radians(a_), ax_)) @ R[:, i]
        b = sway(O, share=swing * .35, c0=CARRY if elbow == 0 else RUNC); R = lefthand(wield(R, b), curl=.55); put(name, R, root, True); INFO[name].update({'stride m': stride, 'speed m/s': round(stride / T, 3), 'hip drop mm': round(float(dz.min()) * 1000)})
    RUNC = unit(np.array([-.20, -.52, .83]))                # running, with the elbow bent, the axe head is up and ahead
    def sway(O, share, c0): q = gf(O['R_Hand'][:-1, :, 1], 1.5, axis=0, mode='wrap')[np.r_[0:len(O['Pelvis']) - 1, 0]]; return unit(c0 + share * (q - q[:-1].mean(0)))
    QW = dict(side=.5, up=.60, mean=.35, Pelvis=(1, .8, 1), Spine=(.7, .6, 1), Spine1=(.6, .5, .95), Neck=(.4, .3, .5), Head=(.8, .7, 1))
    QR = dict(side=.15, up=.75, mean=.35, Pelvis=(1, .7, 1), Spine=(.7, .5, 1), Spine1=(.6, .28, .85), Neck=(.4, .25, .20), Head=(.55, .35, 1))
    if doing('Walk2'): gait('Walk2', 'king', 'walk', .767, .96, .60, .010, .038, .20, 14, 30, -.012, .112, .02, quiet=QW)
    if doing('Run2'): gait('Run2', 'king', 'run', .533, 1.52, .36, .045, .075, .16, 8, 38, -.012, .100, -.22, bounce=.018, armout=3, elbow=30, tilt=.70, upright=.40, quiet=QR)
    if doing('Sprint'): gait('Sprint', 'king', 'run', .400, 2.01, .27, .050, .082, .16, 6, 44, -.016, .096, -.20, bounce=.018, armout=3, elbow=30, tilt=.45, upright=.50, quiet=dict(QR, up=.85))
    # --- death: reels, falls on both knees, forward on his face; the axe flat on the floor before him (dya..dyf). The donor's second rise is left out: kneeling (0.60 s) goes over into the fall (1.60 s)
    if doing('Death'):
        TD = 1.5; O1, t = sample('king', 'fall1', [(0, 0), (.46, .50), (.62, .62), (TD, .75)]); O2, _ = sample('king', 'fall1', [(0, 1.50), (.56, 1.60), (.95, 1.86), (TD, 2.20)]); n = len(t); m = ss(.46, .74, t); mix = lambda a, b, u: (Ro.from_matrix(a) * Ro.from_rotvec((Ro.from_matrix(a).inv() * Ro.from_matrix(b)).as_rotvec() * u[:, None])).as_matrix(); O = {k: O1[k] * (1 - m[:, None]) + O2[k] * m[:, None] if k.endswith('.p') else mix(O1[k], O2[k], m) for k in O1}
        R, dr, K = body('king', O); R = arms(R); w = 1 - ss(.02, .30, t)
        for s in 'LR':
            for x in ('Thigh', 'Calf'): R[:, ix[f'B_{s}_{x}']] = O[f'{s}_{x}']
            fr = S0['king'][f'{s}_Foot'][0].T; R[:, ix[f'B_{s}_Foot']] = O[f'{s}_Foot'] @ fr @ FR_[s]; R[:, ix[f'B_{s}_Toe0']] = R[:, ix[f'B_{s}_Foot']] @ BR[ix[f'B_{s}_Foot']].T @ BR[ix[f'B_{s}_Toe0']]
        root = HIP0 + dr; R, root = blend(R, root, ST, st, w); HB = unit(CARRY * (1 - ss(0, .3, t))[:, None] + O['R_Hand'][:, :, 1] * ss(0, .3, t)[:, None]); late = ss(.82, 1.08, t)
        LIM = [(('Tunic', 'Belt', 'Buckle'), None), (('Helm', 'Band', 'Skin'), ('Neck', 'Head'))]; TRV = np.isin(PN, ('Tunic', 'Belt', 'Buckle')); HDV = np.isin(PN, ('Helm', 'Band', 'Skin')); KNV = np.isin(PN, ('Leg.L', 'Leg.R', 'Boot.L', 'Boot.R', 'BootSole.L', 'BootSole.R', 'BootCuff.L', 'BootCuff.R')); LEGV = {s: np.isin(PN, (f'Leg.{s}', f'Boot.{s}', f'BootSole.{s}', f'BootCuff.{s}')) for s in 'LR'}
        few = np.arange(len(V)) % 3 == 0; HDV, KNV = HDV & few, KNV & few; LEGV = {s: x & few for s, x in LEGV.items()}
        def reach(R, root, ex=0., exl=0.):                                    # both arms end on the floor before his head, the haft flat across
            p = fk(finish(R.copy()), root); hd = p[:, ix['B_Head']]; w_ = ss(.48, .84, t); tR = np.c_[hd[:, 0] - .27, hd[:, 1] - .17, np.full(n, .085) + ex]; tL = np.c_[hd[:, 0] + .43, hd[:, 1] - .09, np.full(n, .092) + exl]
            R = calmrot(R, [f'B_{s_}_{x}' for s_ in 'LR' for x in ('UpperArm', 'Forearm')], 1.5, ss(0, .10, t)); w_ = ss(.44, .88, t)
            for _ in range(3): R = armik(R, root, 'R', tR, (-.80, .10, -.45), w_); R = armik(R, root, 'L', tL, (.95, .10, -.15), w_)      # the collar bones follow the arms: again until they stand still
            e = -R[:, ix['B_R_Forearm']][:, :, 0]; fl = full(n, unit(np.array([.84, -.54, 0]))); wf_ = ss(.40, .66, t); b = unit(gf(unit(HB * (1 - wf_)[:, None] + fl * wf_[:, None]), 1.0, axis=0, mode='nearest')); return lefthand(wield(R, b), gf(palmroll(R, (0, 0, -1), ss(.40, .95, t)), 1.5, mode='nearest'), 0.0, np.interp(t, [0, .4, TD], [.12, .3, .05]))
        # The feet stay where they stand: the hips sink while the knees go forward and the heels rise over the balls of the feet; the knees meet the floor; then he falls forward about his knees, and belly and chest carry him.
        KNZ, ZL = .078, .056; T0, T1, T2, T3 = .10, .50, .60, 1.00; u_ = np.clip((t - T0) / (T1 - T0), 0, 1); sink = u_ ** 1.7 * (1 - .25 * (1 - u_) * u_); ft = np.clip((t - T2) / (T3 - T2), 0, 1) ** 1.8; HL_ = {s_: loc[ix[f'B_{s_}_Thigh']] for s_ in 'LR'}; KP, AK, BALL, FWD = {}, {}, {}, {}
        for s_ in 'LR':
            f_ = FR_[s_] @ FOOT0[s_].T @ np.array([(1 if s_ == 'L' else -1) * math.sin(math.radians(14)), -math.cos(math.radians(14)), 0]); FWD[s_] = f_; BALL[s_] = FP[s_] + f_ * .100 + [0, 0, .030 - ANK]
        def footat(s_, pit):                                   # foot turned up by pit (n) about the ball, which stays on the floor
            ax_ = np.cross([0, 0, 1.], FWD[s_]); Rp = rv(np.outer(pit, ax_)); return BALL[s_] + np.einsum('nij,j->ni', Rp, FP[s_] - BALL[s_]), Rp @ FR_[s_]
        pk = math.radians(72)
        for s_ in 'LR':
            AK[s_] = footat(s_, np.array([pk]))[0][0]; d_ = np.array([FWD[s_][0] * .6, -1., 0]); d_ /= np.linalg.norm(d_); KP[s_] = AK[s_] + d_ * math.sqrt(L2[s_] ** 2 - (AK[s_][2] - KNZ) ** 2); KP[s_][2] = KNZ
        hk = np.mean([KP[s_] + [0, .035, math.sqrt(L1[s_] ** 2 - .035 ** 2)] for s_ in 'LR'], 0); hr = np.mean([Bp[ix[f'B_{s_}_Thigh']] - Bp[0] for s_ in 'LR'], 0); Rkn = hk - hr      # hips over the knees
        R0L = R.copy(); r1 = st * (1 - sink)[:, None] + Rkn * sink[:, None]; r1[:, 1] += .030 * np.sin(math.pi * u_) + (root - st)[:, 1] * .5 * (1 - sink) * w; r1[:, 0] = r1[:, 0] + (root - st)[:, 0] * .3 * (1 - sink); hipoff = lambda R_: np.mean([np.einsum('nij,j->ni', R_[:, 0], HL_[s_]) for s_ in 'LR'], 0)
        from scipy.optimize import least_squares
        def hips(z=None):                                      # middle of the hip joints for every frame, so that both knees rest on their places; z: wanted height (falling), without it he kneels upright
            C = np.zeros((n, 3)); c_ = np.array([*hk[:2], hk[2]]) if z is None else np.array([hk[0], km_[1] - .12, .28])
            for f in range(n):
                o_ = np.stack([R[f, 0] @ HL_[s_] for s_ in 'LR']); o_ = o_ - o_.mean(0); K_ = np.stack([KP[s_] for s_ in 'LR']) + [0, 0, .052 * ss(T2 - .02, T3 - .10, t[f])]; l_ = np.array([L1[s_] for s_ in 'LR'])
                C[f] = least_squares(lambda c: np.r_[(np.linalg.norm(c + o_ - K_, axis=1) - l_) * 10, (c[0] - hk[0]) * 2, (c[1] - hk[1]) * 2 if z is None else (c[2] - z[f]) * 10], c_).x
            return C
        km_ = np.mean([KP[s_] for s_ in 'LR'], 0); r1 = r1 + (hips() - hk + hr - hipoff(R)) * sink[:, None]      # with the pelvis as it really leans
        low_ = lambda R_, r_, m_: skin(finish(R_.copy()), fk(R_, r_), m_)[..., 2].min(1); km = np.mean([KP[s_] for s_ in 'LR'], 0); l1 = np.mean([L1[s_] for s_ in 'LR']); th0 = math.asin((km[1] - (Rkn + hr)[1]) / l1)
        KUP = np.zeros((n, 3)); KUP[:, 2] = .052 * ss(T2 - .02, T3 - .10, t)      # kneeling, the knee joint is lower than later, when the wide cuffs lie flat
        FUP = {s_: np.zeros(n) for s_ in 'LR'}; BTV = {s_: np.isin(PN, (f'Boot.{s_}', f'BootSole.{s_}')) for s_ in 'LR'}
        def legs(R, root):
            """Feet, knees and shins for this path of the hips: on the balls of the feet until he kneels, then the boots tip over and lie on their insteps."""
            pit = pk * sink + (math.radians(158) - pk) * ss(T2 + .02, T3 - .02, t); A, F = {}, {}; dn = ss(T2 - .06, T3 - .08, t)[:, None]; po = {}
            for s_ in 'LR':
                a1, f1 = footat(s_, pk * sink); a2 = AK[s_] * [1, 1, 0] + [0, 0, ZL]; v_ = ss(T2 + .02, T3 - .02, t)[:, None]; A[s_] = a1 * (1 - v_) + a2 * v_ + np.outer(FUP[s_], (0, 0, 1)); F[s_] = rv(np.outer(pit, np.cross([0, 0, 1.], FWD[s_]))) @ FR_[s_]; po[s_] = unit(unit(fwd[s_])) * (1 - np.minimum(1, sink * 1.2))[:, None] + unit(KP[s_] + KUP - .5 * (A[s_] + root + np.einsum('nij,j->ni', R[:, 0], HL_[s_]))) * np.minimum(1, sink * 1.2)[:, None]; po[s_] = unit(po[s_])      # the knee goes to its place on the floor and stays there
            R, r_ = ik(R, root, A, F, po)
            for s_ in 'LR': i = ix[f'B_{s_}_Toe0']; bend_ = -np.radians(58) * sink * (1 - ss(T2, T2 + .16, t)); R[:, i] = rv(np.outer(bend_, np.cross([0, 0, 1.], FWD[s_]))) @ R[:, i]      # the toes stay flat on the floor while the heels rise
            return R, r_
        for _ in range(3):
            zt_ = low_(R, r1, TRV); z_ = r1[:, 2] + hipoff(R)[:, 2]      # the belly may sink 12 mm into the floor at the end, never before
            arc = km + l1 * np.stack([0 * t, -np.sin(-th0 + ft * (math.pi / 2 + th0)), np.cos(-th0 + ft * (math.pi / 2 + th0))], 1); need = z_ - zt_ + .002; hz = np.where(t > T2, np.maximum(arc[:, 2], need), z_); hz = np.where(t > T2, gf(hz, 1.0, mode='nearest'), hz); hc_ = hips(hz); g_ = ss(T2 - .04, T2 + .10, t); ro = hipoff(R); r2 = np.stack([hc_[:, 0], np.where(ft > .02, hc_[:, 1], r1[:, 1] + ro[:, 1]), hz], 1) - ro; root = r1 * (1 - g_)[:, None] + r2 * g_[:, None]; root = np.where((t > T2 - .10)[:, None], gf(root, 1.0, axis=0, mode='nearest'), root); 
            for _k2 in range(3):                               # the turning boots roll over the toes instead of through the floor
                R, root = legs(R, root)
                for s_ in 'LR': FUP[s_] = gf(np.maximum(0, FUP[s_] - low_(R, root, BTV[s_]) + .002), .8, mode='nearest') * ss(.05, .20, t)
            R, root = legs(R, root); r1 = np.where((t > T2)[:, None], root, r1)
            m_, ids, sg = HDV, [ix['B_Neck'], ix['B_Head']], -1; need = np.zeros(n)
            for a in np.radians(np.arange(0, 50, 2.0)):
                Q_ = R.copy()
                for i_ in ids: Q_[:, i_] = rx(np.full(n, sg * a * (.5 if i_ == ix['B_Neck'] else 1))) @ Q_[:, i_]
                bad = low_(Q_, root, m_) < .002; need[bad] = a + math.radians(2)
            need = gf(need, 1.5, mode='nearest') * late
            for i_ in ids: R[:, i_] = rx(sg * need * (.5 if i_ == ix['B_Neck'] else 1)) @ R[:, i_]
            print('death settle', _, 'head deg', round(math.degrees(need[-1]), 1), 'hip z mm', (root[::4, 2] * 1000).round().tolist(), 'boots lowest mm', (np.minimum(low_(R, root, LEGV['L']), low_(R, root, LEGV['R']))[::4] * 1000).round().tolist(), 'trunk', round(float(low_(R, root, TRV)[-1]) * 1000))
        axlow = lambda: (CL['Death|p'][:, ix['Axe']][:, None] + np.einsum('nij,kj->nki', CL['Death|R'][:, ix['Axe']], AXEV))[..., 2].min(1); R0_ = R.copy(); ex, exl, HLV = np.zeros(n), np.zeros(n), PN == 'Hand.L'
        for _ in range(5):                                     # the hand keeps the axe off the floor, not the whole body
            R = reach(R0_, root, ex, exl); put('Death', R.copy(), root); hl_ = .003 - skin(CL['Death|R'], CL['Death|p'], HLV)[..., 2].min(1); exl += gf(np.maximum(hl_, np.minimum(hl_, 0) * ss(.70, .95, t)), 1., mode='nearest') / np.maximum(ss(.44, .88, t), .25); ex += gf(maximum_filter1d(np.maximum(0, .003 - axlow()), 3), 1., mode='nearest') / np.maximum(ss(.48, .84, t), .25)
        R = reach(R0_, root, ex, exl); p_ = fk(finish(R.copy()), root)[-1]; print('death end: elbow, wrist z mm', [(s, round(p_[ix[f'B_{s}_Forearm']][2] * 1000), round(p_[ix[f'B_{s}_Hand']][2] * 1000)) for s in 'LR'], 'shoulder', round(p_[ix['B_R_UpperArm']][2] * 1000)); Rk = R.copy(); put('Death', R, root); FLV = ~np.isin(PN, ('Beard', 'Moustache.L', 'Moustache.R', 'Skirt')); xz_ = skin(CL['Death|R'], CL['Death|p'], FLV)[..., 2]; lo_ = np.maximum(0, .002 - xz_.min(1)); print('death lowest part', [(f_, str(PN[FLV][xz_[f_].argmin()]), round(float(xz_[f_].min()) * 1000)) for f_ in range(0, n, 3)]); _k = fk(finish(R.copy()), root); print('death knee, ankle, hip z mm', [(f_, [round(float(_k[f_, ix[f'B_{s_}_{b_}'], 2]) * 1000) for s_ in 'LR' for b_ in ('Calf', 'Foot', 'Thigh')]) for f_ in range(0, n, 3)]); ax_ = (CL['Death|p'][:, ix['Axe']][:, None] + np.einsum('nij,kj->nki', CL['Death|R'][:, ix['Axe']], AXEV))[..., 2].min(1); print('death axe lowest mm', (ax_[::3] * 1000).round().tolist()); lo_ = np.maximum(lo_, .002 - ax_); _b = np.isin(PN, ('Beard', 'Moustache.L', 'Moustache.R')); print('death beard lowest mm', (skin(CL['Death|R'], CL['Death|p'], _b)[..., 2].min(1)[::3] * 1000).round().tolist()); print('death lift mm', (lo_[::4] * 1000).round().tolist()); lo_ = gf(maximum_filter1d(lo_, 5), 1.2, mode='nearest') * ss(.1, .4, t); put('Death', Rk, root + np.outer(lo_, (0, 0, 1)))
        # the corpse's beard: pressed between breast and floor it swings aside; solved for the last frame, faded in while he goes down
        from scipy.optimize import minimize
        BRD = np.isin(PN, ('Beard',)); bv = np.nonzero(BRD)[0]; bi = [ix[f'Beard{k}'] for k in range(1, 5)]; Ff = g['f'][BRD[g['f'][:, 0]]]; Eb = np.unique(np.sort(np.vstack([Ff[:, [0, 1]], Ff[:, [1, 2]], Ff[:, [2, 0]]]), 1), axis=0); Lb = np.linalg.norm(V[Eb[:, 0]] - V[Eb[:, 1]], axis=1); Eb, Lb = Eb[Lb > .004], Lb[Lb > .004]; pos_ = np.full(len(V), -1); pos_[bv] = np.arange(len(bv))
        Re, pe = CL['Death|R'][-1].copy(), CL['Death|p'][-1].copy(); hq = Re[ix['B_Head']] @ BR[ix['B_Head']].T; c1 = ix['B_Spine1']; Ac = Re[c1] @ BR[c1].T; tc = pe[c1] - Ac @ Bp[c1]
        def beard(x):                                          # x: swing (about his own side axis) and yaw of every bone against the head
            R_, p__ = Re.copy(), pe.copy(); q = hq.copy()
            for k, i in enumerate(bi):
                q = q @ rv(np.array([x[2 * k], 0, x[2 * k + 1]]))
                if k: j = bi[k - 1]; p__[i] = p__[j] + R_[j] @ BR[j].T @ (Bp[i] - Bp[j])
                R_[i] = q @ BR[i]
            return R_, p__
        HE = lambda X: 1 - np.linalg.norm((((X - pe[ix['B_Head']]) @ hq + Bp[ix['B_Head']]) - np.array([0, -.03, 1.225])) / np.array([.118, .132, .108]), axis=1)      # > 0: inside helmet and face
        he0 = 1 - np.linalg.norm((V[bv] - np.array([0, -.03, 1.225])) / np.array([.118, .132, .108]), axis=1); free_ = he0 < 0
        def costb(x):
            R_, p__ = beard(x); X = skin(R_[None], p__[None], BRD)[0]; d = np.maximum(0, .002 - X[:, 2]); l = np.linalg.norm(X[pos_[Eb[:, 0]]] - X[pos_[Eb[:, 1]]], axis=1) / Lb; cp = np.linalg.norm(chest_push(X.copy(), Ac, tc, 0., -1) - X, axis=1); return 4e4 * (d ** 2).sum() + 30 * (np.maximum(0, l - 1.7) ** 2).sum() + 3e4 * (np.maximum(0, cp - .004) ** 2).sum() + .4 * (x ** 2).sum() + 60 * (np.maximum(0, np.abs(x) - 1.2) ** 2).sum() + 40 * (np.maximum(0, HE(X)[free_]) ** 2).sum()
        best = min((minimize(costb, x0, method='Powell', options=dict(maxiter=12)) for x0 in (np.zeros(8), np.tile([-.2, .4], 4), np.tile([-.2, -.4], 4), np.tile([-.5, 0], 4))), key=lambda o: o.fun); Rb, pb = beard(best.x); Xb = skin(Rb[None], pb[None], BRD)[0]; print('death beard: angles', np.degrees(best.x).round().tolist(), 'lowest mm', round(float(Xb[:, 2].min() * 1000)), 'inside the head', round(float(HE(Xb)[free_].max()), 2), 'stretch', round(float((np.linalg.norm(Xb[pos_[Eb[:, 0]]] - Xb[pos_[Eb[:, 1]]], axis=1) / Lb).max()), 2))
        ub = ss(.62, .98, t); hA = CL['Death|R'][:, ix['B_Head']] @ BR[ix['B_Head']].T
        for i in bi: a_ = np.einsum('nji,njk->nik', hA, CL['Death|R'][:, i]); b_ = hq.T @ Rb[i]; CL['Death|R'][:, i] = hA @ mix(a_, np.repeat(b_[None], n, 0), ub)
        for k, i in enumerate(bi[1:]): j = bi[k]; CL['Death|p'][:, i] = CL['Death|p'][:, j] + np.einsum('nij,j->ni', CL['Death|R'][:, j] @ BR[j].T, Bp[i] - Bp[j])
        CL['Death|p'] = pushout(CL['Death|R'], CL['Death|p'], ('Beard',), [f'Beard{k}' for k in range(1, 5)], OB_F, False, True, 'beard corpse', lim=.055); k_ = ss(.80, 1.15, t)[:, None, None]; T_h, hp_ = CL['Death|R'][:, ix['B_Head']] @ BR[ix['B_Head']].T, CL['Death|p'][:, ix['B_Head']][:, None]; mv = np.einsum('nji,nkj->nki', T_h, CL['Death|p'][:, bi] - hp_); mv = mv * (1 - k_) + mv[-1:] * k_; CL['Death|p'][:, bi] = hp_ + np.einsum('nij,nkj->nki', T_h, mv)      # once he lies, the beard lies too: it goes to its last place against the head and stays (it shivered by 16 mm per frame)
        m = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], m, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], m, 0)
    for c in [x for x in ('Standing', 'Attack', 'Hit', 'Fidget') if x + '|R' in CL]:      # does a planted foot slide?
        s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); INFO[c]['foot slide mm, lift mm'] = [round(float(np.linalg.norm(s[:, (V[SOLE][:, 0] * k > 0)].mean(1)[:, :2] - s[0, (V[SOLE][:, 0] * k > 0)].mean(0)[:2], axis=1).max() * 1000), 1) for k in (1, -1)] + [round(float(s[..., 2].min(1).max() * 1000), 1)]
