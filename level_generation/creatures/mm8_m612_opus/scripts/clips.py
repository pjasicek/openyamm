"""Step 8: all clips -> work/clips.npz (30 fps; <clip>|R, |p, |s). clips.py [names]: only these, the others are read back.
Trunk and arms of the blows come from the donors (work/donor_clips.json) on our joints; feet, hands, head, tail and beard are ours."""
import sys
from stand import *
CLIP = json.loads((P / 'work/donor_clips.json').read_text())['clips']; OUT = P / 'work/clips.npz'; only = sys.argv[1:]; CL = {}; want = lambda n: not only or n in only
SKF = {q: np.flatnonzero((r.W[:, [ix[f'B_{q}_Foot'], ix[f'B_{q}_Toe0']]].sum(1) > .9) & (r.V[:, 2] < .16)) for q in 'LR'}
def put(name, R, root, t, tail_=None, goat=None): CL[name + '|R'], CL[name + '|p'], CL[name + '|s'] = R, r.fk(R, root), np.asarray(t, float)
def lagget(D, clip, warp, lag, T):
    """donor clip with each part of the body taken a little earlier or later (seconds): hips first, hand last"""
    n = round(T * 30) + 1; big = [(0, warp[0][1])] + [(a + .2, b) for a, b in warp] + [(T + .4, warp[-1][1])]; out = None
    for names, l in lag:
        f = PC(*np.array(sorted({round(a, 4): b for a, b in big}.items())).T); tn = np.linspace(0, T, n); src = f(tn + .2 + l); R, root, _ = D.at(clip, src)
        if out is None: out, ro = R.copy(), root
        else: j = [ix[x] for x in names]; out[:, j] = R[:, j]
    return out, ro, np.linspace(0, T, n)
def at(s, clip, src):
    n = len(src); keep = src; t = (s.c[clip][2] if hasattr(s, 'c') else s.d[clip + '|t']); g = s.get(clip, dur=t[-1]); fr = np.clip(src, 0, t[-1]) * 30; tt = np.arange(len(g[0])); R = np.stack([Slerp(tt, Ro.from_matrix(g[0][:, j]))(np.clip(fr, 0, tt[-1])).as_matrix() for j in range(len(NM))], 1); return R, np.stack([np.interp(fr, tt, g[1][:, c]) for c in range(3)], 1), src
Donor.at = at
def feet(R, root, t, L, Rr, stand=None):
    """L, Rr: dict(ball keys, yaw, pitch, knee, clear) for both feet; the sole keeps its height over the floor"""
    for q, d in (('L', L), ('R', Rr)):
        b = keys(t, d['ball'], d.get('sm', 0)); R = foot(R, root, q, b, keys(t, d['yaw']), keys(t, d['pitch']), keys(t, d['toe']) if 'toe' in d else None, keys(t, d.get('knee', [(0, 2)])))
    return R
S0, SR = pose(np.zeros(1)); S0 = S0[0]; SR = SR[0]; FT = ST['foot']; hf = lambda q: [(0, FT[q]['ball'])]
def finish(name, R, root, t, loop, D=None, dl=None, beard=0., **k):
    D = SD if D is None else D
    if not loop: D = unit(np.broadcast_to(D, (len(t), 10, 3)) + (TS0 - SD)[None] * (1 - ss(0, .5, t))[:, None, None])   # leaves the wave of the stand softly, else the tail whips
    R = r.twists(R); R, d = tail(R, root, loop, D, start=None if loop else TS0, **k); R, g = goatee(R, root, loop, start=None if loop else GS0, calm=beard); return R
def ends(R, root, n0=4, n1=8, last=True):
    """the first and last pictures run into the standing picture, whole body; returns both"""
    n = len(R); w = np.maximum(0, 1 - np.arange(n) / n0) ** 2; w2 = np.clip((np.arange(n) - (n - 1 - n1)) / n1, 0, 1) if last else np.zeros(n); w = np.maximum(w, w2 * w2 * (3 - 2 * w2)); w[0] = 1.; return np.stack([mix(R[:, j], SF[j], w) for j in range(len(NM))], 1), root + (SRT - root) * w[:, None]
# ---------------------------------------------------------------- standing
Rs, rs, ts, dT, dG = standing(); SF = Rs[0]; TS0, GS0 = dT[0], dG[0]; SRT = rs[0]
if want('Standing') or not OUT.exists(): put('Standing', Rs, rs, ts)
ARM = lambda q: [ix[f'B_{q}_{x}'] for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]; TRK = [ix[x] for x in TR]
def based(R, root, w, hands=True):
    """donor picture faded in and out of our standing picture with weight w (n)"""
    o = np.repeat(SF[None], len(R), 0).copy()
    for j in TRK + ARM('L') + ARM('R'): o[:, j] = mix(o[:, j], R[:, j], w)
    return o, SRT + (root - r.Bp[0]) * np.asarray(w)[:, None]
def turn(R, names, lean=0., yaw=0., tilt=0.):
    n = len(R); Q = rz(np.radians(np.broadcast_to(yaw, n))) @ rx(np.radians(np.broadcast_to(lean, n))) @ ry(np.radians(np.broadcast_to(tilt, n)))
    for x in names: R[:, ix[x]] = Q @ R[:, ix[x]]
    return R
def head(R, t, neck, hd):
    """neck and head by keys (lean, turn, tilt) in the world: the face stays on the victim"""
    for j, K in (('B_Neck', neck), ('B_Head', hd)): a, b, c = keys(t, K).T; R[:, ix[j]] = rz(np.radians(b)) @ rx(np.radians(a)) @ ry(np.radians(c)) @ BR[ix[j]]
    return R
def reach(R, root, q, dT_, ref=None, pole=None):
    """moves the wrist by dT_ (n,3) and keeps the elbow's side"""
    p = r.fk(R, root); T = p[:, ix[f'B_{q}_Hand']] + dT_; po = r.pole(R, root, q, 'arm'); po = unit(po) + (0 if pole is None else pole); return r.solve(R, root, q, 'arm', T, po, .985)
def hands(R, q, t, fingers, palm, curl, spread=((0, 5),), cone_=42):
    f = cone(R, q, keys(t, fingers), cone_); R = r.hand(R, q, f, keys(t, palm)); C = keys(t, [(a, (b if np.ndim(b) else np.zeros((5, 3))).reshape(-1)) for a, b in curl]).reshape(-1, 5, 3); return r.curl(R, q, C, keys(t, list(spread)))
hs = {q: (A(*ST['hand'][q]['fingers']), A(*ST['hand'][q]['palm']), CLAW * ST['hand'][q]['curl'], ST['hand'][q]['spread']) for q in 'LR'}
N0, H0 = [ST['neck'][0], ST['neck'][1], 0], [ST['head'][0], ST['head'][1], 0]
CLR = np.flatnonzero(np.isin(r.part, [i for i, x in enumerate(r.PN) if x.startswith('Claw') and x[-1] == 'R' and x[4] in '234']))
def speed(R, root, a, b, K, v):
    """the whole body from frame a to b in a new time, so that the claws of the right hand run at the speeds v (m/s, as a shape) at the frames K; the path stays"""
    T_ = r.skin(R, r.fk(R, root), CLR).mean(1); s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T_, axis=0), axis=1))]; w = PC(K, v)(np.arange(a, b + 1)); s1 = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 60)]; k = (s0[b] - s0[a]) / s1[-1]; g = np.arange(len(R)) * 1.; g[a:b + 1] = np.interp(s0[a] + s1 * k, s0, np.arange(len(R))); g[a + 1:b] = gaussian_filter1d(g, .5, mode='nearest')[a + 1:b]; print('retimed: peak', round(float(w.max() * k), 1), 'm/s', g[a:b + 1].round(1).tolist()); return retime(R, root, g)
HANG = OPENH * .3 + CLAW * .7; RAKE = A([4, 14, 18], [-8, 22, 24], [-8, 22, 24], [-6, 22, 24], [-4, 22, 24])
def elbow_even(R, root, q, a, b):
    """the same path of the wrist; between frames a and b the elbow swings so that neither forearm nor upper arm rolls fast: least fourth power of the roll over three frames"""
    from scipy.optimize import least_squares
    p = r.fk(R, root); f, h, o = (ix[f'B_{q}_{x}'] for x in ('Forearm', 'Hand', 'UpperArm')); T = p[:, h]; e = unit(r.pole(R, root, q, 'arm')); u = unit(T - p[:, o]); n = len(R); K = np.arange(a, b + 1, 2.); fr = np.arange(n)
    def arm(x): off = PC(np.r_[a - 3, K, b + 3], np.r_[0, x, 0])(np.clip(fr, a - 3, b + 3))[:, None]; return r.solve(R.copy(), root, q, 'arm', T, e * np.cos(off) + np.cross(u, e) * np.sin(off), .985)
    def roll(R1):
        pp = r.fk(R1, root); v = []
        for j, c in ((f, h), (o, f)): ax = unit(pp[:, c] - pp[:, j]); s = (Ro.from_matrix(np.einsum('nij,nkj->nik', R1[1:, j], R1[:-1, j])).as_rotvec() * ax[:-1]).sum(1); v.append(np.convolve(s, np.ones(3), 'valid'))
        return v
    g = least_squares(lambda x: np.r_[(np.degrees(np.concatenate(roll(arm(x)))) / 25) ** 2, x * .05, np.diff(x, 2) * .3], np.zeros(len(K)), max_nfev=40); R1 = arm(g.x); print('elbow', q, 'roll over 0.1 s: forearm, upper arm', [round(float(np.degrees(np.abs(v)).max()), 1) for v in roll(R1)], 'swing', round(float(np.degrees(np.abs(g.x)).max()), 1)); return R1
def ease_arm(R, q, s, a, b):
    """the turns of upper arm, forearm, hand and fingers against their parents are spread over their neighbours between frames a and b (P5)"""
    n = len(R); k = np.arange(n); w = ss(a - 3, a, k) * ss(b + 4, b, k); J_ = [ix[f'B_{q}_{x}'] for x in ['UpperArm', 'Forearm', 'Hand'] + FR]; loc = {j: np.einsum('nji,njk->nik', R[:, r.par[j]], R[:, j]) for j in J_}
    for j in J_: R[:, j] = R[:, r.par[j]] @ mix(loc[j], smoothR(loc[j], s), w)
    return R
def close_late(R, q, a, b, lag):
    """the fingers go from their curl at frame a to that of frame b one after the other, index first (P6)"""
    n = len(R); k = np.arange(n)
    for f in range(1, 6):
        t0 = a + lag * {1: 1.0, 2: 0., 3: .6, 4: 1.3, 5: 2.}[f]; x = ss(t0, t0 + 5.2, k); w = ss(b + 5, b, k) * (k > a - 1)
        for i in (1, 2, 3): j = ix[f'B_{q}_Finger{f}{i}']; L = np.einsum('nji,njk->nik', R[:, r.par[j]], R[:, j]); A_ = np.repeat(L[a][None], n, 0); B_ = np.repeat(L[b][None], n, 0); R[:, j] = R[:, r.par[j]] @ np.where((k <= a)[:, None, None], L, mix(L, mix(A_, B_, x), w))
    return R
# ---------------------------------------------------------------- attack
if want('Attack'):
    T = 53 / 30; HIT = 22 / 30; D = donor(r, 'L'); f = 1 / 30
    warp = [(0, 0), (.22, 1.25 * f), (.36, 2.8 * f), (.49, 4.0 * f), (.56, 4.9 * f), (.61, 6.4 * f), (.67, 8.7 * f), (HIT, 10.5 * f), (.80, 12.2 * f), (.90, 13.6 * f), (1.06, 15.6 * f), (1.32, 18.3 * f), (T, 21 * f)]
    low_ = ['B_Pelvis']; mid = ['B_Spine', 'B_Spine1']; top = ['B_Spine2', 'B_L_Clavicle', 'B_R_Clavicle']; arm_ = [f'B_{q}_{x}' for q in 'LR' for x in ('UpperArm',)]; fore = [f'B_{q}_{x}' for q in 'LR' for x in ('Forearm', 'Hand')]
    R, root, t = lagget(D, CLIP['attack'], warp, [(NM, .0), (low_, .070), (mid, .058), (top[:1] + ['B_R_Clavicle'], .050), (['B_L_Clavicle'], .0), (['B_R_UpperArm'], 0.), (['B_R_Forearm', 'B_R_Hand'], -.012), (['B_L_UpperArm'], -.060), (['B_L_Forearm', 'B_L_Hand'], -.072)], T); w = ss(0, .30, t) * (1 - ss(.94, T - .03, t)); R, root = based(R, root, w)
    tw = keys(t, [(0, 0), (.40, -8), (.46, -8), (.64, 6), (.76, 8), (.90, 10), (1.2, 4), (T, 0)]); R = turn(R, ('B_Pelvis',), yaw=tw); R = turn(R, ('B_Spine',), yaw=tw * .7); R = turn(R, ('B_Spine1', 'B_Spine2'), yaw=tw * .5, lean=keys(t, [(0, 0), (.45, -4), (.70, 5), (.85, 6), (1.2, 2), (T, 0)]))
    root = root + keys(t, [(0, (0, 0, 0)), (.42, (-.012, .040, -.012)), (.62, (.01, -.042, -.030)), (.76, (.018, -.090, -.064)), (.95, (.014, -.072, -.064)), (1.35, (.004, -.014, -.016)), (T, (0, 0, 0))])
    R = head(R, t, [(0, N0), (.42, (24, -6, 0)), (.70, (28, 6, 0)), (.90, (29, 6, 0)), (1.3, (31, 4, 0)), (T, N0)], [(0, H0), (.42, (1, -3, 2)), (.72, (-1, 0, -7)), (.92, (0, 1, -7)), (1.3, (4, 0, 0)), (T, H0)])
    R = feet(R, root, t, dict(ball=hf('L'), yaw=[(0, FT['L']['yaw'])], pitch=[(0, 0)], knee=[(0, FT['L']['knee'])]), dict(ball=hf('R'), yaw=[(0, FT['R']['yaw']), (.42, FT['R']['yaw'] + 4), (.75, FT['R']['yaw'] - 8), (1.1, FT['R']['yaw'] - 6), (T, FT['R']['yaw'])], pitch=[(0, FT['R']['pitch']), (.42, 47), (.76, 56), (.95, 55), (T, FT['R']['pitch'])], knee=[(0, -6)]))
    R = reach(R, root, 'R', keys(t, [(0, (0, 0, 0)), (.30, (-.02, .05, .0)), (.46, (-.06, .12, .02)), (.60, (-.03, .04, .0)), (HIT, (.05, -.12, .10)), (.80, (.11, -.07, .08)), (.90, (.20, .02, .01)), (1.03, (.21, .09, 0)), (1.22, (.10, .07, 0)), (T, (0, 0, 0))]), pole=A(-.25, .10, -.1) * w[:, None]); R = reach(R, root, 'L', keys(t, [(0, (0, 0, 0)), (.35, (-.05, -.02, .03)), (.75, (.04, .02, .03)), (1.1, (0, 0, .02)), (T, (0, 0, 0))]))
    R = calm(R, root, 'R', 3.6); R = calm(R, root, 'L', 1.6)
    f_, p_, c_, s_ = hs['R']; R = hands(R, 'R', t, [(0, f_), (.25, (-.45, -.65, .2)), (.46, (-.18, -.45, .85)), (.60, (-.1, -.6, .8)), (HIT, (.06, -.62, .80)), (.86, (.45, -.72, -.35)), (1.0, (.5, -.5, -.6)), (1.25, (.35, -.75, -.45)), (T, f_)], [(0, p_), (.25, (.35, -.70, -.45)), (.46, (.15, -.95, -.30)), (.60, (.12, -.85, -.55)), (HIT, (.12, -.78, -.62)), (.86, (.35, .20, -.9)), (1.0, (.45, .40, -.75)), (1.25, (.6, .2, -.7)), (T, p_)], [(0, c_), (.42, RAKE), (.62, OPENH * .6 + RAKE * .4), (HIT, OPENH * .5 + RAKE * .5), (.86, CLAW * 1.5), (1.2, CLAW * 1.2), (T, c_)], [(0, s_), (.42, 8), (HIT, 11), (.86, 7), (T, s_)])
    f_, p_, c_, s_ = hs['L']; R = hands(R, 'L', t, [(0, f_), (.34, (-.75, -.62, .12)), (.46, (-.70, -.66, .15)), (.84, (.75, .25, -.45)), (.95, (.55, .45, -.65)), (1.3, (.5, -.3, -.5)), (T, f_)], [(0, p_), (.34, (-.45, .55, -.65)), (.46, (-.4, .6, -.65)), (.84, (.1, -.6, -.75)), (.95, (-.2, -.6, -.7)), (1.3, (-.6, -.4, -.6)), (T, p_)], [(0, c_), (.40, CLAW * .7), (HIT, HANG), (1.2, CLAW), (T, c_)], [(0, s_), (HIT, 9), (T, s_)])
    R, root = speed(R, root, 14, 32, [14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 28, 30, 32], [1.2, 2.3, 3.5, 5.0, 6.6, 8.2, 9.3, 9.2, 8.2, 6.7, 5.1, 3.8, 2.3, 1.6, 1.5])
    R = ease_arm(R, 'L', 2.3, 15, 28); R = close_late(R, 'R', 23, 31, 1.)
    for q in 'LR': R = roll_limit(R, q)
    R = jaw(R, keys(t, [(0, 0), (.40, 3), (.62, 14), (.80, 16), (1.0, 8), (1.4, 0), (T, 0)])); K = np.repeat(SD[None], len(t), 0).copy(); sw = keys(t, [(0, 0), (.42, .28), (.80, -.20), (1.15, -.08), (1.5, .06), (T, 0)]); s_ = np.linspace(0, 1, 10) ** .7; K[:, :, 0] += sw[:, None] * s_; R = finish('Attack', R, root, t, False, unit(K)); R, root = ends(R, root); put('Attack', R, root, t)
# ---------------------------------------------------------------- cast: both palms thrown forward
if want('Cast'):
    T = 53 / 30; REL = 24 / 30; D = donor(r, 'H'); f = 1 / 30
    warp = [(0, 1 * f), (.18, 3 * f), (.40, 6 * f), (.60, 8.6 * f), (.68, 10.0 * f), (.745, 11.2 * f), (REL, 12 * f), (.90, 14.5 * f), (1.0, 22.5 * f), (1.18, 25.6 * f), (1.45, 28.6 * f), (T, 31 * f)]
    R, root, t = lagget(D, CLIP['cast'], warp, [(NM, 0.), (['B_Pelvis'], .05), (['B_Spine', 'B_Spine1'], .03), (['B_Spine2'], .02), ([f'B_{q}_{x}' for q in 'LR' for x in ('Forearm', 'Hand')], -.012)], T); w = ss(0, .32, t) * (1 - ss(.80, T - .12, t)); A0 = R.copy(); R, root = based(R, root, w)
    lean = keys(t, [(0, 0), (.30, 1), (.58, 3), (.74, 11), (.84, 14), (1.02, 10), (1.35, 3), (T, 0)]); yw = keys(t, [(0, 0), (.4, -3), (.8, 2), (T, 0)]); ch = keys(t, [(0, 0), (.30, -5), (.58, -9), (.76, 10), (.86, 13), (1.02, 8), (1.35, 1), (T, 0)]); B = trunk(t, {'B_Pelvis': (ST['pelvis'][0] + lean, ST['pelvis'][1] + yw, 0), 'B_Spine': (6.5 + lean * .8 + ch * .3, 5 + yw, 0), 'B_Spine1': (11 + lean * .7 + ch * .6, 6 + yw, 0), 'B_Spine2': (ST['chest'][0] + lean * .5 + ch, ST['chest'][1] + yw, 0), 'B_Neck': (0, 0, 0), 'B_Head': (0, 0, 0)})
    p1 = r.fk(R, root); sh = {q: p1[:, ix[f'B_{q}_Hand']] - p1[:, ix[f'B_{q}_UpperArm']] for q in 'LR'}; ps = {q: r.pole(R, root, q, 'arm') for q in 'LR'}; R[:, TRK] = B[:, TRK]
    for q in 'LR': c = ix[f'B_{q}_Clavicle']; R[:, c] = R[:, ix['B_Spine2']] @ BR[ix['B_Spine2']].T @ BR[c]; R = clav(R, q, keys(t, [(0, ST['clav'][q][0]), (.5, 5), (.8, 1), (T, ST['clav'][q][0])]), keys(t, [(0, ST['clav'][q][1]), (.5, -10), (.8, 16), (1.05, 15), (T, ST['clav'][q][1])]))
    root = SRT + keys(t, [(0, (0, 0, 0)), (.30, (0, .015, -.020)), (.56, (0, .035, -.050)), (.76, (0, -.080, -.034)), (.86, (0, -.110, -.052)), (1.04, (0, -.070, -.052)), (1.38, (0, -.006, -.008)), (T, (0, 0, 0))]); p1 = r.fk(R, root); PS = {q: SF[ix[f'B_{q}_UpperArm']] for q in 'LR'}; p0 = r.fk(SF[None], SRT[None])[0]
    for q, s in SIDE:
        st0 = p0[ix[f'B_{q}_Hand']]; up = keys(t, [(0, 0), (.55, .12), (.70, .13), (REL, .10), (1.02, .07), (1.35, .02), (T, 0)]); T_ = p1[:, ix[f'B_{q}_UpperArm']] + sh[q]; T_[:, 2] += up * w; T_[:, 1] += keys(t, [(0, 0), (.55, .06), (.74, .02), (REL, .05), (T, 0)]); T_ = T_ * w[:, None] + st0 * (1 - w)[:, None]; T_[:, 1] += keys(t, [(0, 0), (.60, 0), (REL, -.045 if q == 'R' else .035), (1.02, -.03 if q == 'R' else .03), (T, 0)]) * w; R = r.solve(R, root, q, 'arm', T_, unit(ps[q]) + w[:, None] * (A(.35 * s, .1, -.35) + keys(t, [(0, (0, 0, -.6)), (.50, (0, -.2, -1.1)), (.66, (0, -.1, -.7)), (REL, (0, 0, -.7)), (1.05, (0, 0, -.5)), (T, (0, 0, 0))])), .985); R = calm(R, root, q, 6.0)
    R = head(R, t, [(0, N0), (.55, (20, 0, 0)), (.80, (40, 0, 0)), (1.05, (40, 0, 0)), (T, N0)], [(0, H0), (.55, (-2, 0, 0)), (.80, (9, 0, 0)), (1.05, (9, 0, 0)), (T, H0)])
    R = feet(R, root, t, dict(ball=hf('L'), yaw=[(0, FT['L']['yaw'])], pitch=[(0, 0)], knee=[(0, FT['L']['knee'])]), dict(ball=hf('R'), yaw=[(0, FT['R']['yaw'])], pitch=[(0, FT['R']['pitch']), (.5, 46), (.80, 55), (1.05, 54), (T, FT['R']['pitch'])], knee=[(0, -6)]))
    for q, s in SIDE: f_, p_, c_, s_ = hs[q]; R = hands(R, q, t, [(0, f_), (.40, (.62 * s, -.40, .45)), (.62, (.35 * s, -.55, .75)), (REL, (.12 * s, -.14, 1.0)), (1.05, (.14 * s, -.25, .95)), (1.35, (.15 * s, -.95, .25)), (T, f_)], [(0, p_), (.40, (-.35 * s, -.85, -.2)), (.62, (-.10 * s, -.95, -.35)), (REL, (-.02 * s, -1., -.14)), (1.05, (-.03 * s, -.97, -.25)), (1.35, (-.4 * s, -.1, -.9)), (T, p_)], [(0, c_), (.45, CLAW * 1.2), (.62, RAKE), (REL, OPENH), (.96, OPENH * .7 + CLAW * .2), (1.35, CLAW * .8), (T, c_)], [(0, s_), (.6, 7), (REL, 14), (1.0, 12), (T, s_)], cone_=46)
    R, root = speed(R, root, 16, 34, [16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 31, 34], [1.6, 2.2, 3.2, 4.6, 6.0, 7.1, 7.8, 7.7, 6.6, 4.6, 3.0, 2.2, 1.9, 2.1, 2.5])
    for q in 'LR': R = elbow_even(R, root, q, 6, 38)
    for q in 'LR': R = roll_limit(R, q)
    R = jaw(R, keys(t, [(0, 0), (.45, 3), (.70, 12), (.86, 16), (1.1, 8), (1.4, 0), (T, 0)])); K = np.repeat(SD[None], len(t), 0).copy(); s_ = np.linspace(0, 1, 10); K[:, :, 2] += keys(t, [(0, 0), (.5, .10), (.85, .42), (1.2, .22), (T, 0)])[:, None] * s_; K[:, :, 0] += keys(t, [(0, 0), (.5, -.2), (.9, .25), (1.3, -.1), (T, 0)])[:, None] * s_; R = finish('Cast', R, root, t, False, unit(K), beard=2.6); R, root = ends(R, root); put('Cast', R, root, t)
# ---------------------------------------------------------------- gaits
BX = {'L': .115, 'R': -.115}
def foot_pts(q):
    v = r.V[SKF[q]]; f, tt = ix[f'B_{q}_Foot'], ix[f'B_{q}_Toe0']; return v
def gait(T, stride, st, G):
    """one cycle. st: share of the stance; every foot: heel first, flat, then over the ball; the contact point goes back at the speed of the walk. G: the figures of the gait"""
    n = round(T * 30) + 1; t = np.linspace(0, T, n); u = t / T; w = lambda amp, ph=0., k=1: amp * np.cos(2 * math.pi * (k * u - ph)); V = stride / T
    # left foot lands at u = 0, right at .5
    root = np.stack([w(G['sway'], .27), 0 * t + G['y'], G['z'] - w(G['bob'], G['bobph'], 2)], 1); R = trunk(t, {'B_Pelvis': (G['lean'][0] + w(G.get('nodp', 1.), .1, 2), w(-G['hip'], .0), w(-G['roll'], .20)), 'B_Spine': (G['lean'][0] * .7 + G['lean'][1] * .3, w(-G['hip'] * .4, .02) + w(G['chest'] * .25, .04), w(-G['roll'] * .4, .2)), 'B_Spine1': (G['lean'][0] * .35 + G['lean'][1] * .65, w(G['chest'] * .6, .05), w(G['roll'] * .1, .2)), 'B_Spine2': (G['lean'][1] + w(1.0, .15, 2), w(G['chest'], .06), w(G['roll'] * .35, .22)), 'B_Neck': (G['lean'][2] + w(1.0, .2, 2), w(G['chest'] * .35, .08), 0 * t), 'B_Head': (G['lean'][3] + w(.6, .28, 2), 0 * t, 0 * t)})
    for q, s, ph in (('L', 1, 0.), ('R', -1, .5)):
        x = np.mod(u - ph, 1.); B, Fj = BALL[q], Bp[ix[f'B_{q}_Foot']]; v = r.V[SKF[q]]; tw = r.W[SKF[q]][:, ix[f'B_{q}_Toe0']]; yaw = G['yaw']
        pit = keys(x, G['pitch'], per=None); toe = keys(x, G['toe']); clear = keys(x, G['clear']); yb = keys(x, G['yb'])
        ys = np.clip(x, 0, st) * T * V; b = np.zeros((n, 3)); lat = A(math.cos(math.radians(8 * s)), math.sin(math.radians(8 * s)), 0); hv = v[v[:, 1] > B[1] + .13]; heel = hv[hv[:, 2].argmin()]; hv = heel - B
        for i in range(n):
            Qf, Qt = rot_axis(lat, math.radians(pit[i])), rot_axis(lat, math.radians(toe[i])); g = np.where(tw[:, None] > .5, (v - B) @ Qt.T, (v - B) @ Qf.T); b[i, 2] = clear[i] - (g[:, 2].min() + B[2]); front = G['front']
            if x[i] <= st: b[i, 1] = front + ys[i] + ((hv - Qf @ hv)[1] if pit[i] < 0 else 0)
            else: b[i, 1] = yb[i]
        b[:, 0] = BX[q] * G['wide'] + s * keys(x, G['xs']); G.setdefault('dbg', {})[q] = b.copy(); R = foot(R, root, q, b, yaw, pit, toe, G['knee'])
    for q, s, ph in (('L', 1, .5), ('R', -1, 0.)):
        x = np.mod(u - ph - G['armph'], 1.); R = clav(R, q, ST['clav'][q][0] + 0 * t, 6 + 8 * np.cos(2 * math.pi * x)); c = .5 + .5 * np.cos(2 * math.pi * x); hi, lo_ = A(*G['hi']), A(*G['lo']); H = lo_ + (hi - lo_) * c[:, None]; H[:, 0] += G['bow'] * np.sin(math.pi * c); T_ = root * [0, 0, 1] + [0, G['y'], 0] + H * [s, 1, 1]; R = arm(R, root, q, T_, G['pole']); fd = A(*G['flo']) + (A(*G['fhi']) - A(*G['flo'])) * c[:, None]; pd = A(*G['plo']) + (A(*G['phi']) - A(*G['plo'])) * c[:, None]; sg = A(s, 1, 1); R = r.hand(R, q, cone(R, q, fd * sg, 34), pd * sg); lagc = .5 + .5 * np.cos(2 * math.pi * (x - .10)); C = CLAW[None] * (1.25 - .35 * lagc)[:, None, None]; R = r.curl(R, q, C, 4 + 4 * lagc)
    R = jaw(R, G['jaw'] + w(1.5, .1, 2)); R = r.twists(R); D = np.repeat(A(*G['tail'])[None] if np.ndim(G['tail']) == 2 else SD[None], n, 0).copy(); a = np.linspace(0, 1, 10)
    for i in range(10): D[:, i, 0] += w(G['tsw'] * a[i] ** .8, .10 + .055 * i); D[:, i, 2] += w(.12 * a[i], .1 + .04 * i, 2)
    R, _ = tail(R, root, True, unit(D), stiff=np.linspace(.20, .05, 10), damp=.90, yaw=.6); R, _ = goatee(R, root, True); R[-1] = R[0]; root[-1] = root[0]; return R, root, t
W1 = dict(sway=.004, y=.0, z=.812, bob=.018, bobph=.06, lean=(7, 15, 32, 7), hip=9, chest=8.5, roll=1.8, yaw=3, knee=3, front=-.400, wide=1.0, xs=[(0, .0), (.55, .0), (.75, .03), (1, .0)], armph=.02, jaw=2, tsw=.22, bow=.03, pole=(.55, .60, -.70),
    pitch=[(0, -28), (.05, -16), (.11, 0), (.27, 0), (.39, 26), (.52, 64), (.60, 84), (.69, 95), (.78, 76), (.88, 22), (.95, -20), (1, -28)], toe=[(0, -22), (.05, -12), (.11, 0), (.50, 0), (.56, 22), (.66, 70), (.78, 48), (.90, -6), (1, -22)], clear=[(0, 0), (.52, 0), (.60, .075), (.69, .140), (.78, .075), (.87, .070), (.95, .040), (1, 0)], yb=[(.50, .52), (.56, .60), (.64, .62), (.72, .46), (.80, .12), (.88, -.24), (.95, -.42), (1, -.445)],
    hi=(.34, -.50, .27), lo=(.46, -.13, -.06), fhi=(-.12, -.92, .22), flo=(.10, -.80, -.55), phi=(-.90, -.15, -.25), plo=(-.80, .10, -.55), tail=((0, .62, -.78), (0, .34, -.94), (0, .22, -.97), (0, .24, -.97), (.02, .40, -.91), (.04, .80, -.60), (.05, .96, .25), (.04, .45, .89), (.03, .08, 1.), (.02, .02, 1.)))
W2 = dict(W1, sway=.010, z=.822, bob=.013, lean=(4, 14, 32, 7), hip=7, chest=7, front=-.330, pitch=[(0, -22), (.06, -12), (.13, 0), (.32, 0), (.46, 24), (.60, 54), (.67, 66), (.74, 60), (.84, 28), (.93, -14), (1, -22)], toe=[(0, -16), (.06, -8), (.13, 0), (.58, 0), (.66, 24), (.74, 34), (.85, 6), (1, -16)], clear=[(0, 0), (.60, 0), (.67, .055), (.76, .055), (.85, .045), (.94, .030), (1, 0)], yb=[(.58, .48), (.64, .51), (.70, .44), (.78, .20), (.87, -.14), (.95, -.34), (1, -.375)], hi=(.38, -.44, .20), lo=(.46, -.17, -.02), tsw=.18)
RU = dict(W1, sway=.002, y=.0, z=.800, bob=.021, lean=(12, 22, 38, 8), hip=10, chest=9, front=-.400, hi=(.32, -.50, .33), lo=(.44, -.06, -.02), tsw=.34)
for nm, T, stride, st, G in (('Walking', .8, 1.832, .52, W1), ('Walk2', 28.5 / 30, 1.3858, .60, W2), ('Running', 22 / 30, 1.832, .50, RU)):
    if want(nm): put(nm, *gait(T if nm != 'Walk2' else 28 / 30, stride, st, G))
