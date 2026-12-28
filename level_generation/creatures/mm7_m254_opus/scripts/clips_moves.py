KN = lambda t, a: dict(L=keys(t, a, 1.5), R=keys(t, a, 1.5))
def heel(R, s, t, ks):                                     # own roll of a foot: heel up (degrees); plant.py turns it about the ball
    a = keys(t, ks, 1.); f = ix[f'B_{s}_Foot']; q = FEET.rx(s, np.radians(a)); R[:, f] = q @ BR[f]; R[:, ix[f'B_{s}_Toe0']] = np.repeat(BR[ix[f'B_{s}_Toe0']][None], len(t), 0)
def arms(R, root, t, ks, sig=.6):
    """ks: (time, wrist (out, ahead, up), elbow towards (out, ahead, up), palm towards (inwards, ahead, up), hand bent back). Both arms alike; his right one is late by LATE seconds, so they do not move like one piece."""
    ks0 = ks
    for s, k, late in (('L', 1, LATE), ('R', -1, 0.)):
        ks = [tuple(ST_[s][x] if isinstance(x, str) else x for x in q_) for q_ in ks0]      # 'P', 'E', 'N', 'T': this arm's own stand
        q = [np.array([a * k, -b, c]) if False else (a * k, -b, c) for _, (a, b, c), *_ in ks]; T_ = [x[0] for x in ks]; at = lambda i, sg: keys(np.clip(t - late, 0, t[-1]), [(x[0], tuple(np.array(x[i], float) * [sg, -1, 1])) for x in ks], sig)
        W_ = at(1, k); W_[0] = HP0[s] * M_; W_ = W_ + (HP0[s] * M_ - at(1, k)[0]) * (1 - ss(0, .25, t))[:, None] + (HP0[s] * M_ - at(1, k)[-1]) * ss(t[-1] - .4, t[-1], t)[:, None]; W_[0] = HP0[s] * M_
        hand_to(R, root, s, W_, unit(at(2, k))); palm(R, s, unit(at(3, -k)), tip=keys(t, [(x[0], x[4]) for x in ks], sig))
def shoulders(R, t, up, fwd):                              # own collar bones instead of the donor's shrug: lifted (degrees) only while the arms are overhead, forward with the reach
    u, f = keys(t, up, 1.), keys(t, fwd, 1.); C = fr(R, CH)
    for s, k in (('L', 1), ('R', -1)): i = ix[f'B_{s}_Clavicle']; R[:, i] = C @ rv(np.outer(np.radians(-u) * k, Y)) @ rv(np.outer(np.radians(-f) * k, Z)) @ BR[i]
LATE = .005
P_, E_, N_, TIP = 'P', 'E', 'N', 'T'; ST_ = {s: dict(P=tuple(HP0[s] * [k, 1, 1]), E=tuple(np.array(EP[s]) * [k, -1, 1]), N=NS[s], T=TS[s]) for s, k in (('L', 1), ('R', -1))}      # the stand: wrist, elbow, palm, tip
if wanted('Attack'):
    # crouch with the arms forward, both arms up, then the whole man is a bow: hips ahead, trunk and head thrown back, arms stretched; the hips fall away under him, chest, arms and fists come down one after the other through the victim's chest and on to the knees; the weight sinks on, springs back a little and he rises
    R, root, t = once('G_h1', [(0, 0), (.20, .12), (.36, .22), (.52, .36), (.66, .42), (.80, .56), (.95, .70), (1.30, .86), (1.8, 1.10)]); n = len(t)
    root = s0 + keys(t, [(0, (0, 0, 0)), (.18, (0, -.012, -.055)), (.34, (0, -.014, -.020)), (.47, (0, .026, .008)), (.56, (0, .062, -.006)), (.62, (0, .070, -.052)), (.70, (0, .052, -.122)), (.80, (0, .008, -.182)), (.90, (0, -.030, -.216)), (.98, (0, -.042, -.234)), (1.06, (0, -.040, -.210)), (1.16, (0, -.036, -.166)), (1.36, (0, -.020, -.074)), (1.60, (0, 0, -.010)), (1.8, (0, 0, 0))], .8) * M_
    trunk(R, t, [(0, -5), (.36, -3), (.60, -2), (.80, 0), (1.1, -1), (1.8, -5)], [(0, -1), (.36, -2), (.52, -3), (.80, 1), (1.1, 1), (1.8, -1)], [(0, LEAN), (.17, 13), (.31, 4), (.45, -18), (.55, -29), (.61, -30), (.68, -8), (.755, 30), (.84, 47), (.98, 53), (1.07, 49), (1.18, 41), (1.38, 21), (1.62, 5), (1.8, LEAN)], .30, .7); square(R); aim(R, 'B_Spine2', keys(t, [(0, -1), (.36, -2), (.52, -3), (.80, 1), (1.1, 1), (1.8, -1)], .7)); square(R, 1.)      # squaring a chest that bends deep turns it: once more straight ahead
    face(R, 1., keys(t, [(0, -.04), (.18, -.04), (.46, .40), (.59, .46), (.70, .04), (.82, -.10), (1.0, -.16), (1.4, -.10), (1.8, -.04)], 1.), kn=.45); upright(R)
    shoulders(R, t, [(0, 0), (.20, 1), (.34, 6), (.46, 11), (.60, 12), (.70, 11), (.80, 11), (1.05, 12), (1.30, 5), (1.6, 0), (1.8, 0)], [(0, 0), (.17, 5), (.36, 3), (.50, 0), (.64, 2), (.78, 2), (.90, -5), (1.10, -7), (1.4, -2), (1.8, 0)])
    # up with bent, wide elbows, the forearms upright beside the crown; then the arms close over the head while the knees already sink, and only then they fall
    arms(R, root, t, [(0, P_, E_, N_, TIP), (.17, (.28, .43, .97), (.6, -.6, -.6), (.6, .1, -.8), -8), (.32, (.33, .47, 1.30), (.8, -.1, -.6), (.5, .4, -.8), 4), (.45, (.375, .17, 1.64), (.86, .25, -.45), (.9, .4, 0), 6), (.55, (.365, .06, 1.665), (.9, .20, -.40), (.95, .3, 0), 6), (.625, (.325, .06, 1.62), (.95, .10, -.30), (1., .1, .1), 2), (.69, (.245, .305, 1.525), (.95, .15, -.28), (.95, 0, -.3), 0), (.745, (.168, .638, 1.352), (.86, .24, -.46), (.95, 0, -.3), 0), (.80, (.106, .860, 1.070), (.75, .15, -.64), (.97, 0, -.2), 0), (.855, (.112, .962, .740), (.86, -.08, -.50), (.97, -.15, -.1), -2), (.93, (.195, .56, .52), (.9, -.4, -.17), (.9, -.35, 0), -2), (1.00, (.27, .43, .46), (.9, -.45, -.1), (.9, -.35, 0), -4), (1.07, (.285, .39, .53), (.9, -.5, -.1), (.9, -.3, 0), -6), (1.18, (.30, .36, .64), (.8, -.6, -.2), (.9, -.15, -.1), -8), (1.38, (.34, .30, .80), (.7, -.7, -.2), (.9, 0, -.2), -10), (1.62, (.41, .19, .94), E_, N_, TIP), (1.8, P_, E_, N_, TIP)])
    heel(R, 'R', t, [(0, 0), (.58, 0), (.80, 12), (.98, 20), (1.08, 17), (1.4, 5), (1.6, 0), (1.8, 0)]); heel(R, 'L', t, [(0, 0), (1.8, 0)])
    R, root = ends(R, root, t, .10, .14); KO = lambda a: keys(t, [(0, 0), (.18, .35), (.45, 0), (.62, .2), (.80, 1), (1.05, 1.1), (1.4, .4), (1.7, 0), (1.8, 0)], 1.5) * a
    put('Attack', R, root, STAY(n), left=curl(t, [(0, 0), (.16, .15), (.36, .7), (.48, 1), (1.12, 1), (1.45, .35), (1.8, 0)]), knee=dict(L=KO(6), R=KO(15)))
if wanted('Hit'):
    # a short shock: hips and chest are knocked back, the arms fly up a little, one stagger of weight, no folding
    T = .8; n = 25; t = np.linspace(0, T, n); R = np.repeat(S0[None], n, 0); root = s0 + keys(t, [(0, (0, 0, 0)), (.10, (.012, -.050, -.020)), (.22, (.020, -.075, -.050)), (.42, (.010, -.035, -.035)), (.66, (0, 0, -.004)), (T, (0, 0, 0))], .5) * M_
    trunk(R, t, [(0, -5), (.12, -9), (.5, -6), (T, -5)], [(0, -1), (.08, -8), (.20, -13), (.45, -5), (T, -1)], [(0, LEAN), (.09, -7), (.20, -13), (.36, -3), (.55, 5), (T, LEAN)], .35, .5); face(R, 1., keys(t, [(0, -.04), (.08, -.02), (.20, .20), (.40, .04), (T, -.04)], .5), kn=.5); a = keys(t, [(0, 0), (.16, 7), (.45, 1), (T, 0)], .5); ROLL(R, 'B_Head', a)
    arms(R, root, t, [(0, P_, E_, N_, TIP), (.10, (.43, .26, 1.05), (.7, -.6, -.4), (.8, .4, -.2), 0), (.22, (.47, .28, 1.20), (.7, -.4, -.6), (.6, .8, 0), 12), (.40, (.44, .24, 1.06), (.6, -.6, -.5), (.8, .4, -.2), -4), (.62, (.405, .20, .97), E_, N_, TIP), (T, P_, E_, N_, TIP)], .5)
    R, root = ends(R, root, t, .11, .14); put('Hit', R, root, STAY(n), left=curl(t, [(0, 0), (.18, -.9), (.45, .1), (T, 0)]), knee=KN(t, [(0, 0), (T, 0)]))
if wanted('Fidget'):
    # he spreads his arms, clenches both fists till the chest swells, and sinks back
    T = 2.7; n = 82; t = np.linspace(0, T, n); R = np.repeat(S0[None], n, 0); root = s0 + keys(t, [(0, (0, 0, 0)), (.35, (0, 0, -.018)), (.95, (0, .010, .020)), (1.55, (0, .010, .020)), (2.2, (0, 0, -.006)), (T, (0, 0, 0))], 2.) * M_
    trunk(R, t, [(0, -5), (.9, -2), (1.6, -2), (T, -5)], [(0, -1), (.9, 1), (1.6, 1), (T, -1)], [(0, LEAN), (.35, 6), (.95, -6), (1.30, -8), (1.60, -7), (2.2, 4), (T, LEAN)], .3, 2.); face(R, 1., keys(t, [(0, -.04), (.35, -.10), (1.1, .05), (1.6, .03), (2.3, -.05), (T, -.04)], 2.), kn=.5); upright(R)
    arms(R, root, t, [(0, P_, E_, N_, TIP), (.35, (.36, .28, .94), (.6, -.7, -.4), (.8, .2, -.5), -10), (.80, (.60, .14, 1.05), (.4, -.8, -.4), (.5, .8, -.1), -6), (1.12, (.56, .20, 1.13), (.55, -.7, -.45), (.75, .3, .5), -8), (1.55, (.54, .20, 1.14), (.55, -.7, -.45), (.75, .3, .5), -8), (2.05, (.44, .20, .98), E_, (.85, .2, -.2), -8), (2.45, P_, E_, N_, TIP), (T, P_, E_, N_, TIP)], 2.)
    R, root = ends(R, root, t, .14, .20); put('Fidget', R, root, STAY(n), left=curl(t, [(0, 0), (.35, .10), (.78, -.8), (1.16, 1), (1.60, 1), (2.1, .15), (T, 0)]), knee=KN(t, [(0, 0), (T, 0)]))

# --- gaits
def sway(x, k):
    f = np.fft.rfft(x[:-1], axis=0); f[k + 1:] = 0; y = np.fft.irfft(f, len(x) - 1, axis=0); return np.concatenate([y, y[:1]])
MIRR = np.array([ix[x.replace('_L_', '_@_').replace('_R_', '_L_').replace('_@_', '_R_')] if x.replace('_L_', '_@_').replace('_R_', '_L_').replace('_@_', '_R_') in ix else ix[x] for x in NM]); SX = np.diag([-1., 1, 1])
def even(at, ph):
    """Both legs walk alike: each moment is the mean of itself and of the mirrored moment half a cycle later. at(phase) -> R, root."""
    R, root = at(ph); R2, r2 = at((ph + .5) % 1.); D = SX @ (R2 @ BR.transpose(0, 2, 1))[:, MIRR] @ SX @ BR; return np.stack([slerpR(R[:, i], D[:, i], np.full(len(ph), .5)) for i in range(NJ)], 1), (root + r2 * [-1, 1, 1]) / 2
def bounce(n, plan, k):
    """The pelvis of a runner: free flight between the contacts (highest in its middle), sinking into each landing; k: share of the true height."""
    m = n - 1; hits = sorted((c[0] % m, c[1] - c[0]) for s in 'LR' for c in plan[s]); z = np.zeros(m); c = hits[0][1] + .6; f = m / 2 - c; v = 9.81 * f / 60
    for a, _ in hits:
        for i in range(m): u = (i - a + .3) % m; z[i] += -v * c / 30 / math.pi * math.sin(math.pi * u / c) if u < c else v * (u - c) / 30 - 4.905 * ((u - c) / 30) ** 2 if u < m / 2 else 0
    z = gaussian_filter1d(z, .6, mode='wrap'); z = (z - z.mean()) * k; return np.r_[z, z[0]]
def gait(name, src, T, plan, mid, amp, legs=1., lean=0., narrow=0., q=0., pole=(.55, -.80, -.30), trunkk=.7, lag=.06, tip=-8., lv=-.05, hop=0., back=0., cap=34., kick=(), drop=None):
    """The donor's legs and trunk; the arms are bent and carried in front as on the sprite, each against its own leg: mid and amp (out, ahead, up) of the wrist."""
    if not wanted(name): return
    o_ = json.loads(ARGS.get('try', '{}')).get(name, {}); T, plan, hop, back, cap, kick, legs, lean, drop = (o_.get(k, v) for k, v in dict(T=T, plan=plan, hop=hop, back=back, cap=cap, kick=kick, legs=legs, lean=lean, drop=drop).items())      # try=: variants for a search
    c = load(src); ts = c['t'][-1]; n = round(T * 30) + 1; t = np.linspace(0, T, n)
    def at(ph):                                            # the donor's cycle with its ends joined
        R, root = sample(c, np.r_[ph, 0, 1] * ts); w = ss(.80, 1., ph); e = Ro.from_matrix(R[-1] @ R[-2].transpose(0, 2, 1)).as_rotvec(); d = root[-1] - root[-2]; R, root = R[:-2], root[:-2] - np.outer(w, d)
        for i in range(NJ): R[:, i] = rv(-np.outer(w, e[i])) @ R[:, i]
        return R, root
    R, root = even(at, np.r_[np.arange(n - 1) / (n - 1), 0.]); calm.HOP = bounce(n, plan, hop) if hop else None; calm.CALM[name]['drop'] = calm.CALM[name]['drop'] if drop is None else drop; root[:, :2] -= root[:-1].mean(0)[:2]
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'):
        for s in 'LR': i = ix[f'B_{s}_{x}']; M = Ro.from_matrix(R[:-1, i]).mean(); R[:, i] = (Ro.from_rotvec(smooth_t((Ro.from_matrix(R[:, i]) * M.inv()).as_rotvec(), .9, True) * legs) * M).as_matrix()
    for s, k in (('L', -1), ('R', 1)):
        for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): i = ix[f'B_{s}_{x}']; R[:, i] = rv(Y * math.radians(-k * narrow * (1 if x in ('Thigh', 'Calf') else .25))) @ R[:, i]
    for x in ('B_Spine', 'B_Spine1', 'B_Spine2'): i = ix[x]; M = Ro.from_matrix(R[:-1, i]).mean(); R[:, i] = (Ro.from_rotvec(sway((Ro.from_matrix(R[:, i]) * M.inv()).as_rotvec(), 2) * trunkk) * M).as_matrix()
    a, l = yaw_lean(R, CH); turn(R, 'B_Spine', rv(np.outer(np.full(n, math.radians(lean) - l[:-1].mean()), X))); follow_hand(R); face(R, 1., lv); upright(R)
    z = skin(R, fk(R, root), isp('Foot'))[..., 2].min(1); root[:, 2] -= np.percentile(z, 15); p = fk(R, root); d = p[:, ix['B_L_Foot'], 1] - p[:, ix['B_R_Foot'], 1]; h = np.fft.rfft(d[:-1])[1]; ph = 2 * math.pi * np.arange(n) / (n - 1) + np.angle(-h)      # cos = 1: left foot ahead
    for s, k, sg in (('L', 1, -1), ('R', -1, 1)):
        u = sg * np.cos(ph - 2 * math.pi * lag); W_ = np.array(mid) + np.outer(u, amp); W_ = W_ + np.c_[root[:, 0] * k * .8, -root[:, 1] * 0, root[:, 2] - root[:-1, 2].mean()]; hand_to(R, root, s, W_ * [k, -1, 1], unit(np.array(pole) * [k, -1, 1])); palm(R, s, unit(np.stack([-.9 * k * np.ones(n), -.25 * np.ones(n) + .15 * u, -.25 - .1 * u], 1)), tip=tip + 4 * np.cos(ph - 2 * math.pi * lag - .9) * sg)
    FEET.back = back; FEET.cap = math.radians(cap); FEET.kick = kick; put(name, R, root, plan, True, left=curl(t, [(0, q)])); FEET.back = 0.; FEET.cap = calm.HOP = None; FEET.kick = ()
gait('Walk2', 't_walk', 34 / 30, dict(L=[(26, 43, None)], R=[(9, 26, None)]), (.345, .235, .985), (-.055, .165, .115), legs=1.24, lean=6., narrow=1.7, back=.03)
gait('Running', 'cs_run', .8, dict(L=[(4, 10, None)], R=[(16, 22, None)]), (.325, .26, 1.09), (-.055, .20, .13), legs=.95, lean=13., q=1., narrow=-1.2, tip=-2., lag=.04, hop=.65, back=.175, kick=(20, 3, -9, -13), drop=.035)
gait('Sprint', 'cs_run', 20 / 30, dict(L=[(4, 8, None)], R=[(14, 18, None)]), (.32, .25, 1.115), (-.055, .23, .15), legs=1.08, lean=18., q=1., narrow=-1.6, tip=0., lag=.03, hop=.7, back=.155, kick=(18, -3, -12), drop=.03)
if wanted('Death'):
    # a statue tips over: a shock, then he turns about his rear heel like a falling pillar, arms flung out, lands on his back in one piece and lies still
    T = 1.9; n = 58; t = np.linspace(0, T, n); R = np.repeat(S0[None], n, 0); th = np.zeros(n); a, v_, dt = 0., 0., 1 / 3000; tt = 0.; k_ = 0
    while k_ < n:
        while k_ < n and tt >= t[k_] - 1e-9: th[k_] = a; k_ += 1
        v_ += ((7.4 * ss(.03, .14, tt) * (1 - ss(.16, .26, tt))) + 8.2 * math.sin(a) * (tt > .1)) * dt if a < math.pi / 2 else 0; a = min(a + v_ * dt, math.pi / 2); tt += dt
    hit = int(np.argmax(th >= math.pi / 2 - 1e-6)); tl = t[hit]; th = np.minimum(gaussian_filter1d(th, .5, mode='nearest'), math.pi / 2); print('Death lands at', round(tl, 2))
    root = s0 + keys(t, [(0, (0, 0, 0)), (.16, (.01, -.03, -.025)), (.42, (.01, .015, .012)), (tl, (0, .02, .02)), (T, (0, .02, .02))], 1.) * M_; root[:, 0] = s0[0] * (1 - ss(.2, tl, t))
    trunk(R, t, [(0, -5), (.2, -8), (tl, 0), (T, 0)], [(0, -1), (.16, -10), (.5, -4), (tl, 0), (T, 0)], [(0, LEAN), (.12, -6), (.30, -12), (.60, -2), (tl, 2), (T, 0)], .3, .8); face(R, 1 - ss(.1, .4, t), keys(t, [(0, -.04), (.12, .12), (T, .12)]))
    nod = keys(t, [(0, 0), (.15, 0), (.55, 10), (tl, 14), (tl + .12, 12), (T, 12)], 1.); st = ss(.12, .45, t); f0 = fr(R, CH)
    for nm, k in (('B_Neck', .5), ('B_Head', 1.)): i = ix[nm]; own = f0 @ rv(np.outer(np.radians(nod) * k, X)) @ BR[i]; R[:, i] = slerpR(R[:, i], own, st)
    ks = [(0, P_, E_, N_, TIP), (.13, (.45, .30, 1.10), (.6, -.6, -.5), (.7, .6, 0), 0), (.34, (.60, .24, 1.36), (.5, -.6, -.6), (.3, .9, 0), 14), (.62, (.70, .13, 1.42), (.3, -.7, -.6), (.1, 1, 0), 8), (tl, (.715, .00, 1.33), (.1, -.7, -.7), (0, 1, 0), 0), (tl + .14, (.70, -.11, 1.27), (.1, -.7, -.7), (.15, 1, 0), 4), (T, (.70, -.11, 1.27), (.1, -.7, -.7), (.15, 1, 0), 4)]
    ks0 = ks
    for s, k in (('L', 1), ('R', -1)):
        ks = [tuple(ST_[s][x] if isinstance(x, str) else x for x in q_) for q_ in ks0]; at = lambda i, sg: keys(t, [(x[0], tuple(np.array(x[i], float) * [sg, -1, 1])) for x in ks], .8); W_ = at(1, k); W_ += np.outer(1 - ss(0, .2, t), HP0[s] * M_ - W_[0]); hand_to(R, root, s, W_, unit(at(2, k))); palm(R, s, unit(at(3, -k)), tip=keys(t, [(x[0], x[4]) for x in ks], .8))
    w0 = 1 - ss(0, .08, t); R = np.stack([slerpR(R[:, i], np.repeat(S0[i][None], n, 0), w0) for i in range(NJ)], 1); root = root * (1 - w0[:, None]) + s0 * w0[:, None]
    # the legs stay as they stood; the turn about the rear heel carries them
    hl = lambda s: (CL['Standing|p'][0, ix[f'B_{s}_Foot']] + rz3(STAND[s][2]) @ (FEET.hl[s] - Bp[ix[f'B_{s}_Foot']])) * [1, 1, 0]
    rz3 = lambda a: rv(Z * a); fq = {s: rz3(STAND[s][2]) for s in 'LR'}; an = {s: CL['Standing|p'][0, ix[f'B_{s}_Foot']] for s in 'LR'}; H_ = hl('R') * [0, 1, 0]
    for s in 'LR': A = np.repeat(an[s][None], n, 0); q = np.repeat(fq[s][None], n, 0); R, over = FEET.ik(R, root, s, A, q, q); print('Death leg short', s, round(1000 * over.max()))
    Q = rv(np.outer(-th, X)); R = np.einsum('nij,nkjl->nkil', Q, R); root = H_ + ein(Q, root - H_); TR = np.isin(W.argmax(1), [ix[x] for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2')]) & isp('Trunk', 'Pelvis', 'Belt', 'Collar'); lo = lambda m: skin(R, fk(R, root), m)[..., 2].min(1)
    for _ in range(3): z = lo(TR); fl = ss(tl - .10, tl, t); root[:, 2] -= gaussian_filter1d(np.where(t >= tl, z - .002, np.minimum(z - .002, 0)), .6, mode='nearest')
    p = fk(R, root); u = ss(.45, tl + .34, t); sink = ss(tl - .06, tl + .30, t)
    for s, k in (('L', 1), ('R', -1)):                     # legs: they fall apart, knees a little bent, heels on the floor
        f = ix[f'B_{s}_Foot']; hip = p[-1, ix[f'B_{s}_Thigh']]; end = np.array([hip[0] + k * .15, hip[1] - .675, .078]); qe = rz3(k * math.radians(16)) @ rv(X * math.radians(-72)) @ rz3(k * math.radians(12)); A = p[:, f] + 0; w = u if s == 'L' else ss(tl - .12, tl + .36, t); A = mix(A, np.repeat(end[None], n, 0), w); q = slerpR(fr(R, f), np.repeat(qe[None], n, 0), w)
        kd = unit(mix(np.tile([0, -1., 0], (n, 1)) @ np.eye(3), np.tile([k * .55, 0, 1.], (n, 1)), ss(.3, tl, t))); R0 = R.copy(); R, over = FEET.ik(R, root, s, A, q, q)
    def lift(m, joint, w, reach=.2):                       # whatever would sink into the floor is turned up at its own joint
        i = ix[joint]; js = [i] + KIDS[i]
        for _ in range(14):
            p = fk(R, root); v = skin(R, p, m); j = v[..., 2].argmin(1); l = v[np.arange(n), j]; sh = np.maximum(0, .003 - l[:, 2]) * w
            if sh.max() < .0008: break
            d = l - p[:, i]; a = gaussian_filter1d(np.maximum(sh, np.r_[sh[1:], 0]), .8) / np.maximum(np.linalg.norm(d[:, :2], axis=1), reach); q = rv(unit(np.cross(d, Z)) * a[:, None] * 1.1); R[:, js] = np.einsum('nij,nkjl->nkil', q, R[:, js])
        return round(1000 * float(sh.max()), 1)
    J_ = lambda *q: np.isin(W.argmax(1), [ix[x] for x in q]); c = curl(t, [(0, 0), (.2, -.6), (.7, .1), (T, .25)])
    rolls(R); halves(R); hang.beard(R, root, False); o_ = np.ones(n)
    print('Death lifts mm', [(lift(J_(f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0', f'B_{s}_Knee'), f'B_{s}_Thigh', (t > .4) * 1.), lift(J_(*[f'B_{s}_{x}' for x in ('Elbow', 'Forearm', 'ForearmTwist')]), f'B_{s}_UpperArm', o_), lift(J_(*[NM[j] for j in [ix[f'B_{s}_Hand']] + KIDS[ix[f'B_{s}_Hand']]]), f'B_{s}_Hand', o_, .10)) for s in 'LR'], lift(J_('B_Head', 'B_Cloth_L', 'B_Cloth_R', 'B_Cloth_B'), 'B_Neck', o_))
    m_ = ~isp('ApronBack', 'ApronFront')
    def down(m, joint, w, reach=.2):                       # what hangs over the floor at the end comes down to it, turned at its own joint
        i = ix[joint]; js = [i] + KIDS[i]
        for _ in range(12):
            p = fk(R, root); v = skin(R, p, m); j = v[..., 2].argmin(1); l = v[np.arange(n), j]; sh = np.maximum(0, l[:, 2] + .004) * w
            if sh.max() < .0008: break
            d = l - p[:, i]; q = rv(unit(np.cross(d, -Z)) * np.minimum(sh / np.maximum(np.linalg.norm(d[:, :2], axis=1), reach), .06)[:, None]); R[:, js] = np.einsum('nij,nkjl->nkil', q, R[:, js])
        return round(1000 * float(sh.max()), 1)
    late = ss(tl - .02, tl + .16, t); print('Death down mm', [(down(J_(f'B_{s}_Foot', f'B_{s}_Calf', f'B_{s}_Toe0'), f'B_{s}_Thigh', late), down(J_(*[f'B_{s}_{x}' for x in ('Elbow', 'Forearm', 'ForearmTwist', 'Hand')]), f'B_{s}_UpperArm', late)) for s in 'LR'])
    for _ in range(3): z = lo(m_); fl = (np.arange(n) <= hit) * 1.; z = np.where(z > 0, z * fl, z); root[:, 2] -= gaussian_filter1d(z, .5, mode='nearest')      # he never floats: until the back lands, the heel he turns about bears him
    z = lo(m_); root[:, 2] += np.maximum(gaussian_filter1d(np.maximum(-z, 0), 1.2, mode='nearest'), -z * (z < 0)); z = lo(m_); print('Death floor mm', (z * 1000).round(1).tolist())
    k = hit + 11; R[k:] = R[k]; root[k:] = root[k]         # and lies still
    hang.LIE = hit; put('Death', R, root, None, left=c); hang.LIE = None
    if not ARGS.get('bare'): import corpse_collar; CL['Dead|R'], CL['Dead|p'] = CL['Death|R'][-1:].copy(), CL['Death|p'][-1:].copy(); corpse_collar.settle(CL, hit, 'nofit' in ARGS)
    z = skin(CL['Death|R'], CL['Death|p'], ~isp('ApronBack'))[..., 2].min(1); print('Death panel lowest mm', (skin(CL['Death|R'], CL['Death|p'], isp('ApronBack'))[24:, :, 2].min(1) * 1000).round().astype(int).tolist()); CL['Death|p'][..., 2] += gaussian_filter1d(hang.widen(np.maximum(-z - .002, 0), 5, False), 1.2, mode='nearest')[:, None]; m = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], m, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], m, 0)
