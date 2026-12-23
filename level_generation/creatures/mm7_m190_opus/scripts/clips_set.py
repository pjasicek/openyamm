# The clips themselves (run by clips.py). AUDITION=1 writes the raw donor clips on our body instead.
import os
if os.environ.get('AUDITION'):
    for nm, src, clip in (('chop', 'dwarf', 'chop'), ('chop2', 'dwarf', 'chop2'), ('Kchop', 'king', 'chop'), ('Kchop2', 'king', 'chop2'), ('smash', 'dwarf', 'smash'), ('OAttack', 'old', 'Attack'), ('stand', 'dwarf', 'stand'), ('alert', 'dwarf', 'alert'), ('Ktaunt', 'king', 'taunt'), ('Kstroke', 'king', 'stroke'), ('flinch', 'dwarf', 'flinch'), ('Kflinch', 'king', 'flinch'), ('fall1', 'dwarf', 'fall1'), ('fall2', 'dwarf', 'fall2'), ('Kfall2', 'king', 'fall2')):
        O, t = sample(src, clip); R, dr, K = body(src, O); 
        for s in 'LR':
            for x in ('Thigh', 'Calf', 'Foot'): R[:, ix[f'B_{s}_{x}']] = O[f'{s}_{x}']
        R = lefthand(wield(R, O['R_Hand'][:, :, 1])); R = finish(R); root = HIP0 + dr; p = fk(R, root); CL[nm + '|R'], CL[nm + '|p'] = R, p
    for nm, src, clip in (('walk', 'dwarf', 'walk'), ('Kwalk', 'king', 'walk'), ('OWalk2', 'old', 'Walk2'), ('OWalking', 'old', 'Walking'), ('run', 'dwarf', 'run'), ('Krun', 'king', 'run'), ('ORun', 'old', 'Running'), ('OSprint', 'old', 'Sprint')):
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
    R, dr, K = body('dwarf', O, lean=.014 * br); R = arms(R); R = spread(R, 'L', 1.6 * br2, 1.2 * br); R = spread(R, 'R', 1.6 * br2, 1.0 * br); R = lefthand(wield(R, CARRY + np.outer(br2, (0, .02, .02))), curl=.12); root = full(n, HIP0) + np.outer(br, (0, 0, .0025)) + np.outer(np.sin(2 * math.pi * t / t[-1] + .6), (.004, 0, 0)); R, root = planted(R, root)
    put('Standing', R, root, True); ST, st = CL['Standing|R'][0].copy(), CL['Standing|p'][0][0].copy()
    LHAND = (0.0, 0.0, .12)
    def once(src, clip, warp, ein=.14, eout=.24, lean=None, gain=1.0, haft=None, hipx=(1, 1, 1), curl=None, extra=None, roll=0.0, tip=0.0, share=1.0, hold=None):
        """One donor clip on planted feet that starts and ends in the stand. haft: where the axe points, as {time: direction} on top of the donor's own (None = donor)."""
        O, t = sample(src, clip, warp); n = len(t); R, dr, K = body(src, O, 0.0 if lean is None else np.interp(t, *zip(*lean)), trunk_gain=gain); R = arms(R)
        if extra: R = extra(R, t)
        root = HIP0 + dr * np.array(hipx); w = np.maximum(1 - ss(0, ein, t), ss(t[-1] - eout, t[-1], t)); b = O['R_Hand'][:, :, 1]
        if haft is not None: ks = sorted(haft); q = unit(np.stack([np.interp(t, ks, [unit(np.array(haft[k], float))[c] if haft[k] is not None else 0 for k in ks]) for c in range(3)], 1)); m = np.interp(t, ks, [0 if haft[k] is None else 1 for k in ks]); b = unit(b * (1 - m)[:, None] + q * m[:, None]) if any(haft[k] is None for k in ks) else q
        wb = hold if hold is not None else (.30, .45); u = np.maximum(1 - ss(0, wb[0], t), ss(t[-1] - wb[1], t[-1], t))[:, None]; b = unit(gf(unit(CARRY * u + b * (1 - u)), 1.0, axis=0, mode='nearest'))
        Rb, root = blend(R.copy(), root, ST, st, w); c_ = np.interp(t, *zip(*curl)) if curl else .12; r_ = np.interp(t, *zip(*roll)) if isinstance(roll, list) else roll; tp = np.interp(t, *zip(*tip)) if isinstance(tip, list) else tip; R = lefthand(wield(Rb, b), r_, tp, c_); return R, root, t
    # --- attack: the king's overhead chop. The game fits the time up to the blow into 0.50 s, so the wind-up is short (blow at 0.64 s = 1.28 times);
    # he steps into it with the left foot, the right heel lifts and the hips go with the axe, then everything comes back.
    TM = ([0, .34, .62, .74, .80, .86, 1.02, 1.60], [0, .20, .44, .57, .64, .70, .86, 1.46]); tm = lambda x: float(np.interp(x, *TM)); I = lambda t, xs, ys: np.interp(t, [tm(x) for x in xs], ys); KEY = lambda L: [(tm(a_), b_) for a_, b_ in L]; WLIM[0] = -.40
    R, root, t = once('king', 'chop', KEY([(0, 0), (.34, .17), (.62, .31), (.74, .37), (.86, .45), (1.02, .53), (1.60, 1.0)]), lean=KEY([(0, 0), (.4, -.04), (.70, -.04), (.88, .10), (1.05, .08), (1.6, 0)]), hipx=(.6, .55, .5), curl=KEY([(0, .12), (.35, .85), (1.2, .85), (1.6, .12)]), hold=(.24, .45), extra=lambda R, t: spread(spread(R, 'R', I(t, [0, .35, .5, .70, .82, 1.6], [0, 0, -9, -9, 0, 0])), 'L', I(t, [0, .2, .62, .80, 1.6], [0, 24, 24, 0, 0]), I(t, [0, .2, .62, .80, 1.6], [0, -8, -4, 0, 0])))
    cy = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; cy = np.minimum(0, np.arctan2(cy[:, 1, 0], cy[:, 0, 0]) + .10); LEGS = ('Thigh', 'Calf', 'Foot', 'Toe', 'Pelvis', 'Skirt')      # wind-up: a little less twist of the chest, and the head goes with it, so that the left shoulder plate stays clear of the beard
    for i, m in enumerate(NM):
        if not any(x in m for x in LEGS): k = .34 if m in ('B_Neck', 'B_Head') else -.13 if m == 'B_Spine' else -.26; R[:, i] = rv(np.outer(cy * k, (0, 0, 1))) @ R[:, i]
    fwd_ = ss(.36, .64, t) * (1 - ss(.92, 1.30, t)); back_ = ss(.04, .30, t) * (1 - ss(.34, .50, t)); drop_ = gf(I(t, [0, .35, .66, .86, 1.05, 1.60], [0, .008, .010, .050, .045, 0]), 1.5, mode='nearest'); root = root + np.outer(fwd_, (0, -.105, 0)) + np.outer(back_, (-.010, .022, 0)) - np.outer(drop_, (0, 0, 1))
    w2 = ss(.05, .24, t) * (1 - ss(1.04, 1.34, t)); m_ = ss(.46, .68, t)[:, None]; want = unit(np.array([-.25, .85, -.45]) * (1 - m_) + np.array([-.1, .35, -.95]) * m_); cl = I(t, [0, .35, 1.2, 1.6], [.12, .9, .9, .12]); R = lefthand(R, palmrollv(R, want, w2), 0.0, cl)
    HB = R[:, ix['B_R_Hand']][:, :, 1].copy(); WR = fk(finish(R.copy()), root)[:, ix['B_R_Hand']]; out_ = ss(.60, .71, t) * (1 - ss(1.06, 1.34, t)); R = armik(R, root, 'R', WR + [-.040, -.030, .010], (-.94, .05, -.30), out_ * .9); R = wield(R, HB)      # on the way back the elbow swings out, clear of plait and skirt
    u1, u2 = np.clip((t - .40) / .20, 0, 1), np.clip((t - 1.00) / .26, 0, 1); go = u1 ** 2 * (3 - 2 * u1) - u2 ** 2 * (3 - 2 * u2); lift_ = .050 * np.sin(math.pi * u1) ** 1.2 + .034 * np.sin(math.pi * u2) ** 1.2; heel = np.radians(24) * ss(.44, .64, t) * (1 - ss(.90, 1.20, t)); fr_ = yawm(math.radians(-14)) @ [-math.sin(math.radians(16)), -math.cos(math.radians(16)), 0]; anc = fr_ * .095 + [0, 0, .030 - ANK]; Rp = rv(np.outer(heel, np.cross([0, 0, 1.], fr_)))
    A_ = {'L': full(len(t), FP['L']) + np.outer(go, (.012, -.125, 0)) + np.outer(lift_, (0, 0, 1)), 'R': full(len(t), FP['R']) + anc - np.einsum('nij,j->ni', Rp, anc)}; F_ = {'L': full(len(t), FR_['L']), 'R': Rp @ FR_['R']}; R, root = ik(R, root, A_, F_, {s: full(len(t), unit(fwd[s])) for s in 'LR'}); i = ix['B_R_Toe0']; R[:, i] = full(len(t), FR_['R']) @ BR[ix['B_R_Foot']].T @ BR[i]      # the toes stay flat under the lifted heel
    put('Attack', R, root); WLIM[0] = -.62; pv = CL['Attack|p']; print('attack line: pelvis mm', (np.ptp(pv[:, 0], axis=0) * 1000).round(), 'head', (np.ptp(pv[:, ix['B_Head']], axis=0) * 1000).round(), 'wrist tip deg', np.degrees(np.arcsin((R[:, ix['B_R_Hand']][:, :, 1] * R[:, ix['B_R_Forearm']][:, :, 0]).sum(1))).round()[::3].tolist())
    # --- hit
    R, root, t = once('dwarf', 'flinch', [(0, 0), (.9, 1.4)], ein=.08, eout=.24, hipx=(.6, .6, .6), haft={0: CARRY, .9: CARRY}, curl=[(0, .12), (.2, .5), (.9, .12)]); R, root = planted(R, root); put('Hit', R, root)
    # --- fidget: his left hand strokes the beard, the axe stays at his side
    R, root, t = once('king', 'stroke', [(0, 0), (3.0, 3.0)], ein=.35, eout=.45, hipx=(.5, .5, .5), haft={0: CARRY, 3.0: CARRY}); R, root = planted(R, root)
    k = np.array([0, .35, .75, 1.15, 1.45, 1.80, 2.20, 2.55, 3.0]); pts = np.array([[.36, -.10, .62], [.30, -.30, .74], [.135, -.345, .935], [.125, -.352, .800], [.140, -.365, .860], [.135, -.345, .945], [.125, -.352, .800], [.28, -.29, .72], [.36, -.10, .62]]); from scipy.interpolate import CubicSpline, PchipInterpolator
    tg = PchipInterpolator(k, pts)(t); tg = gf(tg, 1.5, axis=0, mode='nearest'); w = ss(.0, .5, t) * (1 - ss(2.35, 2.95, t)); T_ = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; ps = fk(R, root)[:, ix['B_Spine1']]; tg = ps + np.einsum('nij,nj->ni', T_, tg - Bp[ix['B_Spine1']])
    R = armik(R, root, 'L', tg, (.75, -.10, -.65), w); w2 = ss(.25, .75, t) * (1 - ss(2.15, 2.75, t)); R = lefthand(R, palmroll(R, (-.35, .94, 0), w2), 0.0, np.interp(t, [0, .5, 1.1, 1.45, 1.8, 2.2, 3.0], [.12, .25, .42, .25, .25, .42, .12])); put('Fidget', R, root)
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
            q = (ph - k0 - off + .06) % 1; k = 1 if s == 'L' else -1; tr = v * T * st_; f0 = yawm(math.radians(-k * (16 - turn))) @ FOOT0[s]; yw = np.array([k * math.sin(math.radians(turn)), -math.cos(math.radians(turn)), 0]); u = np.clip((q - st_) / (1 - st_), 0, 1); d_ = v * T * (1 - st_)
            y = np.where(q < st_, y0 - tr / 2 + tr * q / st_, 0); h0, h1 = y0 + tr / 2, y0 - tr / 2; m = d_; y = np.where(q >= st_, h0 * (2 * u ** 3 - 3 * u ** 2 + 1) + m * (u ** 3 - 2 * u ** 2 + u) + h1 * (3 * u ** 2 - 2 * u ** 3) + m * (u ** 3 - u ** 2), y)
            pit = np.interp(q, [0, .10, st_ - up, st_, st_ + (1 - st_) * .28, st_ + (1 - st_) * .75, 1], [strike, 0, 0, -toeoff, -toeoff * 1.15, strike * .6, strike]); pit = gf(np.r_[pit[:-1]], .7, mode='wrap')[np.r_[0:n - 1, 0]]; hgt = lift * np.sin(math.pi * u) ** 1.3 * (q >= st_)
            ax_ = np.array([math.cos(math.radians(turn)), k * math.sin(math.radians(turn)), 0]); Rp = rv(np.outer(-np.radians(pit), ax_)); ank = np.c_[np.full(n, k * width), y, full(n, ANK)] ; toe = yw * .095 + [0, 0, .030 - ANK]; heel = -yw * .085 + [0, 0, -ANK]; anc = np.where((pit < 0)[:, None], toe, heel); A[s] = ank + anc - np.einsum('nij,nj->ni', Rp, anc) + np.outer(hgt, (0, 0, 1)); F[s] = Rp @ f0; TOE[s] = np.minimum(0, pit) * (1 - ss(.15, .55, u)); TOE[s] = gf(TOE[s][:-1], .8, mode='wrap')[np.r_[0:n - 1, 0]]; TOE[s] = (TOE[s], ax_)
        for s in 'LR':
            R = spread(R, s, armout, armfw)
            if elbow: R = bendarm(R, s, elbow)
        root = full(n, HIP0) * [0, 1, 1] + np.c_[dr[:, 0] - dr[:-1, 0].mean(), 0 * ph, dr[:, 2] - dr[:-1, 2].mean() if bounce is None else bounce * np.cos(4 * math.pi * (ph - k0) + math.pi)]; root[:, 2] += hip; R, r2 = ik(R, root, A, F, {s: full(n, unit([(.14 if s == 'L' else -.14), -1, 0])) for s in 'LR'})
        dz = r2[:, 2] - root[:, 2]; dz = gf(np.minimum.reduce([np.roll(dz[:-1], j) for j in (-1, 0, 1)]), 1.0, mode='wrap')[np.r_[0:n - 1, 0]]; root[:, 2] += dz; lo_ = root[:, 2].min(); root[:, 2] = lo_ + quiet['up'] * (root[:, 2] - lo_); R, root = ik(R, root, A, F, {s: full(n, unit([(.14 if s == 'L' else -.14), -1, 0])) for s in 'LR'})
        for s in 'LR': a_, ax_ = TOE[s]; i = ix[f'B_{s}_Toe0']; R[:, i] = rv(np.outer(np.radians(a_), ax_)) @ R[:, i]
        b = sway(O, share=swing * .35); R = lefthand(wield(R, b), curl=.55); put(name, R, root, True); INFO[name].update({'stride m': stride, 'speed m/s': round(stride / T, 3), 'hip drop mm': round(float(dz.min()) * 1000)})
    def sway(O, share): q = gf(O['R_Hand'][:-1, :, 1], 1.5, axis=0, mode='wrap')[np.r_[0:len(O['Pelvis']) - 1, 0]]; return unit(CARRY + share * (q - q[:-1].mean(0)))
    QW = dict(side=.5, up=.60, mean=.35, Pelvis=(1, .8, 1), Spine=(.7, .6, 1), Spine1=(.6, .5, .95), Neck=(.4, .3, .5), Head=(.8, .7, 1))
    QR = dict(side=.15, up=.75, mean=.35, Pelvis=(1, .7, 1), Spine=(.7, .5, 1), Spine1=(.6, .28, .85), Neck=(.4, .25, .20), Head=(.55, .35, 1))
    gait('Walk2', 'king', 'walk', .767, .96, .60, .010, .038, .20, 14, 30, -.012, .112, .02, quiet=QW)
    gait('Running', 'king', 'run', .533, 1.52, .36, .045, .075, .16, 8, 38, -.012, .100, -.22, bounce=.018, armout=3, elbow=30, tilt=.70, upright=.40, quiet=QR)
    gait('Sprint', 'king', 'run', .400, 2.01, .27, .050, .082, .16, 6, 44, -.016, .096, -.20, bounce=.018, armout=3, elbow=30, tilt=.45, upright=.50, quiet=dict(QR, up=.85))
    # --- death: doubles over, sits down, falls on his back; the axe ends flat on the floor beside his head
    O, t = sample('king', 'fall2', [(0, 0), (.30, .25), (.70, .62), (.95, .82), (1.60, 1.3)]); n = len(t); R, dr, K = body('king', O); R = arms(R); w = 1 - ss(.02, .32, t)
    for s in 'LR':
        for x in ('Thigh', 'Calf'): R[:, ix[f'B_{s}_{x}']] = O[f'{s}_{x}']
        fr = S0['king'][f'{s}_Foot'][0].T; R[:, ix[f'B_{s}_Foot']] = O[f'{s}_Foot'] @ fr @ FR_[s]; R[:, ix[f'B_{s}_Toe0']] = R[:, ix[f'B_{s}_Foot']] @ BR[ix[f'B_{s}_Foot']].T @ BR[ix[f'B_{s}_Toe0']]
    R = spread(R, 'L', 14 * ss(.03, .12, t) * (1 - ss(.25, .4, t)), 0)
    T0 = R[:, 0] @ BR[0].T                                 # he does not fold more than the skirt can follow: the thighs stop short of the belly
    for s in 'LR':
        d_ = np.einsum('nji,nj->ni', T0, -R[:, ix[f'B_{s}_Thigh']][:, :, 0]); an = np.arctan2(-d_[:, 1], -d_[:, 2]); q = rv(T0[:, :, 0] * (an - soft(an, -2, 1.06, .25))[:, None]); print('death hip', s, 'deg', np.degrees(an).max().round())
        for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = q @ R[:, ix[f'B_{s}_{x}']]
    LY = {'Thigh': (.10, -.985, -.06), 'Calf': (.05, -.985, -.10)}      # he ends with his legs flat
    for s, k in (('L', 1), ('R', -1)):
        for x, d_ in LY.items(): i = ix[f'B_{s}_{x}']; tgt = aim(full(n, unit(np.array(d_) * [k, 1, 1])), full(n, (-1., 0, 0))); a_ = Ro.from_matrix(R[:, i]); b_ = Ro.from_matrix(tgt); R[:, i] = (a_ * Ro.from_rotvec((a_.inv() * b_).as_rotvec() * (.8 * ss(.75, 1.15, t))[:, None])).as_matrix()
    root = HIP0 + dr + np.outer(ss(.35, .95, t), (0, .22, 0)); R, root = blend(R, root, ST, st, w); e = -R[:, ix['B_R_Forearm']][:, :, 0]; flat = unit(np.cross(e, full(n, (0, 0, 1.)))); flat *= np.sign(flat[-1, 1]); u = ss(.35, .95, t)[:, None]; d0 = O['R_Hand'][:, :, 1]; u0 = (1 - ss(0, .3, t))[:, None]
    b = unit(gf(unit(CARRY * u0 + d0 * (1 - u0)) * (1 - u) + flat * u, 1.0, axis=0, mode='nearest')); R = lefthand(wield(R, b), curl=np.interp(t, [0, .4, 1.6], [.12, .5, .25]))
    BODYV = np.isin(PN, ('Plate_front', 'Plate_back', 'Mail', 'Boot.L', 'Boot.R', 'Boot.L_sole', 'Boot.R_sole', 'Boot.L_foot', 'Boot.R_foot', 'Helm', 'Helm_rim', 'Horn.L', 'Horn.R', 'Pauldron.L', 'Pauldron.R', 'Hand.L', 'Hand.R', 'Bracer.L', 'Bracer.R', 'Legs', 'Belt', 'Breeches'))
    LEGV = {s: np.char.startswith(PN, f'Boot.{s}') | ((PN == 'Legs') & (V[:, 0] * (1 if s == 'L' else -1) > 0)) for s in 'LR'}; HDV = np.isin(PN, ('Helm', 'Helm_rim', 'Horn.L', 'Horn.R')); TRV = np.isin(PN, ('Plate_back', 'Belt', 'Pauldron.L', 'Pauldron.R', 'Mail')) ; late = ss(.80, 1.20, t)
    for _ in range(3):                                     # he comes to rest on back and shoulder plates; legs and head give way until they lie on the floor too
        low_ = lambda m: skin(finish(R), fk(R, root), m)[..., 2].min(1); z = low_(BODYV) * (1 - late) + low_(TRV) * late; root[:, 2] -= gf(z, .8, mode='nearest') if _ < 2 else z
        for m, ids, sg in [(LEGV[s], [ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')], -1) for s in 'LR'] + [(HDV, [ix['B_Neck'], ix['B_Head']], 1)]:
            need = np.zeros(n)
            for a in np.radians(np.arange(0, 32, 1.0)):
                Q_ = R.copy()
                for i_ in ids: Q_[:, i_] = rx(np.full(n, sg * a * (.5 if i_ == ix['B_Neck'] else 1))) @ Q_[:, i_]
                bad = skin(finish(Q_), fk(Q_, root), m)[..., 2].min(1) < .002; need[bad] = a + math.radians(1)
            need = gf(need, 1.5, mode='nearest') * late
            for i_ in ids: R[:, i_] = rx(sg * need * (.5 if i_ == ix['B_Neck'] else 1)) @ R[:, i_]
            print('death settle', _, 'legs' if sg < 0 else 'head', 'deg', round(math.degrees(need.max()), 1), 'last', round(math.degrees(need[-1]), 1))
    Rk = R.copy(); put('Death', R, root); lo_ = np.maximum(0, .002 - skin(CL['Death|R'], CL['Death|p'])[..., 2].min(1)); lo_ = gf(maximum_filter1d(lo_, 5), 1.2, mode='nearest') * ss(.1, .4, t) * (1 - ss(1.0, 1.35, t)); put('Death', Rk, root + np.outer(lo_, (0, 0, 1))); m = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], m, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], m, 0)
    for c in ('Standing', 'Attack', 'Hit', 'Fidget'):      # does a planted foot slide?
        s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); INFO[c]['foot slide mm, lift mm'] = [round(float(np.linalg.norm(s[:, (V[SOLE][:, 0] * k > 0)].mean(1)[:, :2] - s[0, (V[SOLE][:, 0] * k > 0)].mean(0)[:2], axis=1).max() * 1000), 1) for k in (1, -1)] + [round(float(s[..., 2].min(1).max() * 1000), 1)]
