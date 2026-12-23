# The clip list; runs inside clips.py.
def want(n): return not only or n in only
def apart(x, side='LR', lift=(0, .9, .1)):
    """Hands stay on their own side of the body (metres from the middle), and are lifted by lift[0] around lift[1] s."""
    def f(R, root, t):
        for s in side:
            k = 1 if s == 'L' else -1; p = r.fk(R, root); H = p[:, ix[f'B_{s}_Hand']]; c = p[:, ix['B_Spine1'], 0]; q = (H[:, 0] - c) * k; e = .08; q2 = np.where(q < x + e, x + e * np.exp(np.clip((q - x - e) / e, -9, 0)), q); T = H.copy(); T[:, 0] = c + k * q2; T[:, 2] += lift[0] * np.exp(-((t - lift[1]) / lift[2]) ** 2); R = limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', T, elbow_pole(R, root, s))
        return R
    return f
def calm_arm(R, s, k):
    for n in ARMS[s]: R[:, ix[n]] = mix(R[:, ix[n]], R0s[ix[n]], k)
    return R
def path(R, root, t, s, ks, pole):
    """The wrist on an authored curve through (time, x, y, z), given in the standing figure's metres and carried by the chest."""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    k = np.array(ks, float); T0 = CubicSpline(k[:, 0], k[:, 1:], bc_type='clamped')(t); i = ix['B_Spine1']; p = r.fk(R, root); Q = R[:, i] @ R0s[i].T; Q = mix(Q, np.eye(3), .5); return limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', p[:, i] + np.einsum('nab,nb->na', Q, T0 - STAND['B_Spine1']), keys(t, pole, 1.5))
STAND = {n: CL['Standing|p'][0, ix[n]] for n in ('B_Spine1', 'B_R_Hand', 'B_L_Hand')}
def rake(R, root, t):
    R = calm_arm(R, 'L', .72); h = STAND['B_R_Hand']
    return path(R, root, t, 'R', [(0, *h), (.17, -.45, -.33, 1.22), (.33, -.51, -.33, 1.52), (.45, -.46, -.31, 1.66), (.55, -.31, -.43, 1.62), (.633, -.10, -.53, 1.42), (.72, .09, -.52, 1.16), (.84, .11, -.47, 1.05), (1.02, -.20, -.46, 1.07), (1.2, *h)], [(0, (-1, .42, -.1)), (.40, (-1, .0, -.55)), (.633, (-1, .1, -.4)), (.85, (-1, .3, -.2)), (1.2, (-1, .42, -.1))])
if want('Attack'):                                         # right-hand claw rake: trunk of the donor, the wrist on one arc from beside the head down in front
    act('Attack', *DON['Attack'], [(0, 0), (.36, .20), (.50, .30), (.633, .433), (.80, .56), (1.2, .9)], .35, head=.85, back=.02, arm=rake,
        hands={'R': dict(dors=[(0, DORS['R']), (.36, (-.6, .6, .5)), (.633, (-.35, .1, 1)), (.8, (-.5, -.5, .8)), (1.2, DORS['R'])], beta=[(0, 0), (.36, 28), (.56, 20), (.66, -8), (.85, -12), (1.1, 0)], curl=[(0, 6), (.36, -18), (.60, -12), (.72, 26), (.95, 20), (1.2, 6)]), 'L': dict(beta=8, curl=-6)})
def cup(R, root, t):
    """Shoot: both claws close round the spark low in front of the belly, the left below with its palm up, the right above it; then the left alone is flung out, palm up."""
    l, h = STAND['B_L_Hand'], STAND['B_R_Hand']
    R = path(R, root, t, 'R', [(0, *h), (.20, -.27, -.37, 1.24), (.36, -.13, -.42, 1.325), (.47, -.14, -.40, 1.33), (.60, -.30, -.30, 1.25), (.80, -.41, -.22, 1.13), (1.25, *h)], [(0, (-1, .42, -.1)), (.36, (-1, .1, .05)), (.60, (-1, .3, -.1)), (1.25, (-1, .42, -.1))])
    return path(R, root, t, 'L', [(0, *l), (.18, .27, -.37, 1.07), (.34, .14, -.42, 1.075), (.46, .11, -.39, 1.09), (.55, .17, -.50, 1.16), (.633, .28, -.66, 1.31), (.72, .38, -.65, 1.45), (.86, .46, -.50, 1.45), (1.04, .43, -.32, 1.22), (1.25, *l)], [(0, (1, .42, -.1)), (.34, (.9, .15, -.75)), (.633, (.9, .1, -.75)), (.86, (1, .1, -.6)), (1.25, (1, .42, -.1))])
if want('Shoot'):                                          # the spark is gathered in the cupped claws at the belly and flung with the left, palm up (trunk of the donor; the sprite's attack frames d to f)
    act('Shoot', *DON['Shoot'], [(0, 0), (.40, .27), (.56, .40), (.667, .50), (.82, .56), (1.25, .9)], .45, head=.85, back=.02, arm=cup,
        hands={'L': dict(dors=[(0, DORS['L']), (.12, (1, -.5, -.05)), (.34, (.55, -.1, -.85)), (.50, (.5, .0, -.9)), (.633, (.35, .3, -.95)), (.80, (.5, .4, -.9)), (.97, (1, -.2, -.1)), (1.15, DORS['L'])], beta=[(0, 0), (.34, -8), (.50, -14), (.60, 6), (.70, 22), (.90, 8), (1.2, 0)], curl=[(0, 6), (.34, 22), (.52, 26), (.60, 6), (.667, -28), (.88, -20), (1.2, 6)], spread=[(.5, 0), (.667, 9), (.95, 0)]),
               'R': dict(dors=[(0, DORS['R']), (.30, (-.1, -.25, 1)), (.50, (-.1, -.25, 1)), (.85, DORS['R'])], beta=[(0, 0), (.34, 10), (.60, 4), (1, 0)], curl=[(0, 6), (.34, 20), (.52, 22), (.70, 4), (1.2, 6)])})
if want('Cast'):                                           # the moon held overhead between two facing palms, then pushed out with both palms forward
    act('Cast', *DON['Cast'], [(0, 0), (.22, .155), (.48, .27), (.64, .42), (.80, .57), (.90, .67), (1.10, .80), (1.7, 1.6)], [(0, .5), (.62, .55), (.90, .60), (1.2, .5)], head=.85, sink=.10, back=-.15, arm=apart(.245, 'LR', (.035, .28, .10)),
        hands={s: dict(dors=[(0, (k * .6, -.7, .45)), (.18, (k * .85, -.35, .3)), (.38, (k * 1, .15, .15)), (.62, (k * 1, .30, .15)), (.74, (k * .6, .5, .6)), (.86, (k * .2, .55, 1)), (1.15, (k * .2, .4, 1))], beta=[(0, 5), (.62, 25), (.86, 38), (1.05, 38), (1.35, 8)], curl=[(0, 0), (.40, 20), (.70, 24), (.80, 6), (.88, -28), (1.15, -20), (1.6, 0)], spread=[(.7, 0), (.9, 8), (1.2, 0)]) for s, k in (('L', 1), ('R', -1))})
if want('Hit'): act('Hit', *DON['Hit'], [(0, 0), (.10, .13), (.24, .27), (.70, 1.0)], .45, sink=.6, head=.45, back=.02, hands={s: dict(beta=10, curl=-10) for s in 'LR'}, a=.09, b=.3)
if want('Fidget'): act('Fidget', *DON['Fidget'], None, .5, sink=0, head=.25, back=.02, arm=apart(.15, 'LR'), hands={}, a=.35, b=.5)
# ---- gaits
def elbow_pole_leg(p, s): S, E, H = (p[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); d = unit(H - S); q = E - S; return q - d * (q * d).sum(1)[:, None] + np.array([0, -.04, 0])
def gait(name, donor, clip, close, dur, calm, arms, fl, stride_k=1.0, lift=1.):
    R, root, t = don(donor).get(clip, close=close, dur=dur); R = torso(R, TRUNK, R0s, calm); R = torso(R, ('B_Neck', 'B_Head'), R0s, .7); c = root[:-1].mean(0); root[:, :2] = (root[:, :2] - c[:2]) * .7 + r0s[:2]; R = arms(R, root, t); R[-1], root[-1] = R[0], root[0]; p = r.fk(R, root)
    n1 = len(t) - 1; M = np.diag([-1., 1, 1]); hp = p[:, ix['B_Pelvis']].copy(); hp[:, 2] = 0; half = lambda A: np.stack([np.interp(np.arange(n1) + n1 / 2, np.arange(3 * n1), np.tile(c, 3)) for c in A[:-1].reshape(n1, -1).T], 1).reshape(A[:-1].shape)      # left and right step alike: each foot is the mean of itself and the other half a cycle later, mirrored
    tr = {s: p[:, ix[f'B_{s}_Foot']] - hp for s in 'LR'}; new = {}; rot = {}
    for s, o in (('L', 'R'), ('R', 'L')):
        q = (tr[s][:-1] + half(tr[o]) @ M) / 2; new[s] = np.r_[q, q[:1]] + hp
        for x in ('Foot', 'Toe0'): i, j = ix[f'B_{s}_{x}'], ix[f'B_{o}_{x}']; D_ = M @ half(R[:, j] @ BR[j].T) @ M; q = mix(R[:-1, i], Ro.from_matrix(D_).as_matrix() @ BR[i], .5); rot[i] = np.concatenate([q, q[:1]])
    for i in rot: R[:, i] = rot[i]
    for s in 'LR': p[:, ix[f'B_{s}_Foot']] = new[s]
    for s in 'LR':                                         # the long robe shortens the step
        f, h = p[:, ix[f'B_{s}_Foot']], p[:, ix[f'B_{s}_Thigh']]; T = f.copy(); T[:, 1] = h[:, 1].mean() + (f[:, 1] - h[:, 1].mean()) * stride_k; T[:, 2] = f[:, 2].min() + (f[:, 2] - f[:, 2].min()) * lift; R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T, elbow_pole_leg(p, s), .998)
    z = low(R, root); root[:, 2] -= gaussian_filter1d(z, 1.2, mode='wrap') if fl == 'loop' else np.percentile(z, 5)
    if fl == 'low': z = gaussian_filter1d(low(R, root), 1, mode='wrap'); root[:, 2] -= .5 * np.maximum(z, 0)
    z = low(R, root); root[:, 2] += np.maximum(0, gaussian_filter1d(np.maximum(-z, 0), 1.2, mode='wrap') * 1.4); R[-1], root[-1] = R[0], root[0]; R = rods(uptwist(R)); put(name, R, root, t, True)
def swing(amp, dz, fwd, bend):
    def f(R, root, t):
        p = r.fk(R, root); w = {}
        for s, o in (('L', 'R'), ('R', 'L')): w[s] = p[:, ix[f'B_{o}_Foot'], 1] - p[:, ix['B_Pelvis'], 1]      # the arm goes with the other leg
        c = p[:, ix['B_Spine1']]; c0 = Bp[ix['B_Spine1']]
        for s, k in (('L', 1), ('R', -1)):
            q = w[s] - w[s].mean(); q = gaussian_filter1d(q[:-1], 1.5, mode='wrap')[np.r_[0:len(q) - 1, 0]]; q = q / np.abs(q).max(); T = c - c0 + np.stack([k * (.36 - .03 * -q), fwd + amp * q, dz + bend * np.maximum(-q, 0)], 1); R = limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', T, np.broadcast_to([k * .9, .5, -.1], T.shape)); R = hand(R, s, DORS[s], **REST[s])
        return R
    return f
if want('Walk'): gait('Walk', *DON['Walk'], .033, 1.0, .5, swing(.075, 1.055, -.225, .03), 'loop', 1.0, .8)
if want('Run'): gait('Run', *DON['Run'], .033, .567, .35, swing(.13, 1.13, -.25, .08), 'low', .70, .5)
if want('Death'):
    R, root, t = don(DON['Death'][0]).get(DON['Death'][1], dur=1.6); root = root - root[0] + r0s
    for s in 'LR': R = not_behind(R, root, s, .03)
    b_ = np.exp(-((t - .12) / .09) ** 2)[:, None]; R = shift_hand(R, root, 'R', b_ * np.array([-.06, -.03, .02]), elbow_pole(R, root, 'R') + b_ * np.array([-.12, 0, 0]))
    R, root, w = ends(R, root, t, .16, out=False); lie = ss(.35, 1.05, t)
    F = {s: R[:, ix[f'B_{s}_Foot']].copy() for s in 'LR'}
    for s, k in (('L', 1), ('R', -1)): d_ = unit(DORS[s] * (1 - lie[:, None]) + np.array([k * .5, .2, 1]) * lie[:, None]); R = hand(R, s, d_, beta=8, curl=6 + 22 * lie, thumb=10 * lie)
    R, root, _ = ends(R, root, t, .08, out=False)
    R = rods(uptwist(R)); X_ = r.skin(R, r.fk(R, root), HARD)[..., 2].min(1); root[:, 2] -= np.where(t < .3, np.minimum(X_, 0), gaussian_filter1d(X_, 1.0)); X_ = r.skin(R, r.fk(R, root), HARD)[..., 2].min(1); root[:, 2] += np.maximum(0, .002 - X_); put('Death', R, root, t, limp=ss(.45, .8, t), end=False)
    z = r.skin(CL['Death|R'], CL['Death|p'])[..., 2].min(1); up = np.maximum(0, .001 - z); up = np.maximum(gaussian_filter1d(up, 1.5, mode='nearest'), up); up[t > 1.2] = np.maximum(up[t > 1.2], up[-1]); up = np.maximum(gaussian_filter1d(up, 1., mode='nearest'), np.maximum(0, .001 - z)) * ss(0, .1, t); CL['Death|p'] = CL['Death|p'] + up[:, None, None] * np.array([0, 0, 1.]); print('Death lifted by the cloth under him, mm', (up * 1000).round().astype(int).tolist())
    CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], 31, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], 31, 0)
# ---- numbers
for c in ('Walk', 'Run'):
    if c + '|R' not in CL: continue
    s = r.skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []; th = .012 if c == 'Walk' else .035; i0 = np.nonzero(SOLE)[0]
    for sd in ('L', 'R'):
        i = np.nonzero(PT[i0] == 'Shoe.' + sd)[0]; z = s[:, i, 2]; lo = z.min(1); k = (lo[:-1] < th) & (lo[1:] < th); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((float(k.mean().round(2)), float(np.median(vy[k]).round(3)) if k.any() else None))
    INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * (len(s) - 1) / 30, 3)
for c in CL:
    c = c.split('|')[0]
    if c in INFO and c in ('Standing', 'Attack', 'Shoot', 'Cast', 'Hit', 'Fidget') and 'slide' not in INFO[c]:
        s = r.skin(CL[c + '|R'], CL[c + '|p'], SOLE); INFO[c]['slide'] = 'feet move at most %.1f mm' % (1000 * np.linalg.norm(s - s[:1], axis=2).max())
def nudge(name, *ks):
    """Last touch after the cloth: an ankle moves a little around one moment so that the shin clears the skirt; ks = (side, time, width, offset)."""
    R, p = CL[name + '|R'].copy(), CL[name + '|p']; t = np.arange(len(R)) / 30.; root = p[:, 0].copy(); keep = {i: R[:, i].copy() for s in 'LR' for i in (ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0'])}
    for s, at, wd, d in ks:
        q = p if s is None else r.fk(R, root); H = q[:, ix[f'B_{s}_Foot']] + np.exp(-((t - at) / wd) ** 2)[:, None] * np.array(d); S, E, F = (q[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); R0 = R.copy(); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', H, E + np.exp(-((t - at) / wd) ** 2)[:, None] * np.array(d) - S, .999); w = np.exp(-((t - at) / (1.7 * wd)) ** 4); w[w < .02] = 0
        for n in (f'B_{s}_Thigh', f'B_{s}_Calf'): R[:, ix[n]] = mix(R0[:, ix[n]], R[:, ix[n]], w)
    for i in keep: R[:, i] = keep[i]
    q = r.fk(R, root); leg = [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Thigh', 'Calf', 'Foot', 'Toe0')]; p = p.copy(); print(name, 'nudged, mm', round(1000 * np.abs(q[:, leg] - p[:, leg]).max(), 1)); p[:, leg] = q[:, leg]; CL[name + '|R'], CL[name + '|p'] = R, p
if want('Death'): nudge('Death', ('R', .69, .07, (0, 0, .028)), ('L', .75, .07, (.022, 0, -.008)))
if want('Run'): nudge('Run', ('R', .267, .05, (-.018, 0, 0)))
def firm(name, joints, k):
    """Joints that hung too far away from what they lie on: share k (n) of the modelled pose on their parent."""
    R, p = CL[name + '|R'].copy(), CL[name + '|p'].copy()
    for j in joints: i = ix[j]; q = r.par[i]; Q = R[:, q] @ BR[q].T @ BR[i]; R[:, i] = np.stack([mix(R[f:f + 1, i], Q[f], np.array([k[f]]))[0] for f in range(len(R))])
    for j in joints: i = ix[j]; q = r.par[i]; p[:, i] = p[:, q] + np.einsum('nab,b->na', CL[name + '|R'][:, q] @ BR[q].T if NM[q] not in joints else R[:, q] @ BR[q].T, Bp[i] - Bp[q])
    CL[name + '|R'], CL[name + '|p'] = R, p
if want('Death'):                                          # lying: the hair stays on the skull and the pendant on the collar
    firm('Death', ('Hair1', 'Hair2'), .75 * ss(.30, .75, np.arange(len(CL['Death|R'])) / 30.)); firm('Death', ('Pendant',), .9 * ss(.30, .75, np.arange(len(CL['Death|R'])) / 30.))
    for q in 'Rp': CL['Dead|' + q] = np.repeat(CL['Death|' + q][-1:], 31, 0)
