"""Step 2d: her clips on our skeleton. Bodies from the library (names in work/donors.txt); arms, hands, bow, string and arrow are
solved here: the bow sits in the left fist, the string runs through the right fingers, the arrow lies on string and bow hand. Writes work/clips.npz
(30 fps, world matrices per joint, arrow scale). Run with claude_shared/gltf_venv."""
import json, sys
from scipy.interpolate import CubicSpline
from motion import *
from warp import warp, ARM
from arrow import solve as arrow_way
CL, INFO = {}, {}; HL, HR, BO = ix['B_L_Hand'], ix['B_R_Hand'], ix['Bow']; bow_in_hand = BR[HL].T @ BR[BO]; bow_off = BR[HL].T @ (Bp[BO] - Bp[HL])
# --- fingers: the left fist round the grip as grip.py solved it; the right hand hooks the string
HIP, HIPF = warp(np.array([-.243, .020, 1.062])), np.array([.10, -.66, -.74])     # wrist on her right hip in the rest pose, and where the fingers point
GP = json.loads((P / 'scripts/grip.json').read_text()); GRIP = np.array(GP['hinge']); THUMB['L'] = np.array(GP['base'])
print('left fist (degrees)\n', GRIP.round(0).astype(int).tolist())
HOOK = np.array([[18, 12, 20], [22, 62, 30], [20, 66, 30], [24, 64, 30], [46, 60, 30]], float); EASE = np.array([[0, 0, 0], [2, 6, 4], [5, 10, 6], [9, 14, 8], [13, 18, 8]], float); OPEN = np.array([[-6, 0, -4], [-4, -4, 0], [-2, -6, 0], [0, -6, 0], [2, -4, 0]], float)
def hook_point():                                          # where the string lies in the hooked fingers, in the hand's axes; between first and middle finger
    q = BR[None].copy(); fingers(q, 'R', HOOK[None]); p = fk(q, Bp[0][None])[0]; o = []
    for f in (1, 2): k = ix[f'B_R_Finger{f}2']; o.append(p[k] + unit(q[0, k][:, 2] + q[0, par[k]][:, 2]) * .0098)
    return BR[HR].T @ (np.mean(o, 0) - Bp[HR])
VIA0, VIA1 = (.219, (-.269, -.129, .053)), (.477, (-.155, -.093, .161))      # the hand's way: time, place from the right shoulder in the chest's axes (her right, front, up); found by tune.py
SP = hook_point(); print('string in the right hand', SP.round(4))
def bowR(aim, up, cant=0.0):
    """Bow axes (n,3,3) from the shooting direction, up and cant (radians, top towards her right)."""
    y = -unit(aim); z = unit(up - (up * y).sum(-1, keepdims=True) * y); x = np.cross(y, z); M = np.stack([x, y, z], -1); return M @ Ro.from_rotvec(np.outer(np.broadcast_to(cant, len(M)), Y)).as_matrix()
def carryR(n, pitch=18, yaw=0, lean=-6):
    a, b, c = (np.radians(np.broadcast_to(x, n)) for x in (pitch, yaw, lean)); z = np.stack([np.sin(b) * np.cos(a), -np.cos(b) * np.cos(a), np.sin(a)], 1); up = np.stack([np.sin(c), np.zeros(n), np.cos(c)], 1); y = unit(up - (up * z).sum(1)[:, None] * z); return np.stack([np.cross(y, z), y, z], -1) @ rv([0, 0, .10])
def left_to(R, p, B, grip, pole):
    """Left arm so that the bow has axes B and its origin at grip."""
    H = B @ bow_in_hand.T; wr = grip - np.einsum('nij,j->ni', H, bow_off); over = two(R, p, 'L', 'arm', wr, pole); R[:, HL] = H; return over
def bow_ride(R): R[:, BO] = R[:, HL] @ bow_in_hand; [R.__setitem__((slice(None), ix[k]), R[:, BO]) for k in ('BowTop', 'BowBottom', 'BowNock')]
def soles(R, root): return skin(R, fk(R, root), SOLE)
def floor(R, root, mode='feet', sig=1.0):
    z = soles(R, root)[..., 2].min(1); root = root.copy()
    if mode == 'feet': root[:, 2] -= gaussian_filter1d(z, sig, mode='nearest') if sig else z
    elif mode == 'loop': root[:, 2] -= gaussian_filter1d(z[:-1], sig, mode='wrap')[np.r_[0:len(z) - 1, 0]]
    elif mode == 'low': root[:, 2] -= np.percentile(z, 5)
    return root
def hair(R, root, loop, push=None):
    """The side locks lag behind the head like short pendulums (at most 9 degrees); push (n): the right ones give way to the string hand."""
    p = fk(R, root); n = len(R); rep = 3 if loop else 1; order = list(range(n - 1)) * rep + [n - 1] if loop else list(range(n))
    for s, k in (('L', 1), ('R', -1)):
        i = ix[f'Hair_{s}']; H = R[:, ix['B_Head']] @ BR[ix['B_Head']].T; tip = np.array([0, 0, -.12]); a = p[:, i]; x = a[order[0]] + H[order[0]] @ tip; xo = x.copy(); out = np.zeros((n, 3))
        for f in order:
            for _ in range(4): v = (x - xo) * .86; xo = x.copy(); goal = a[f] + H[f] @ tip; x = x + v + (goal - x) * .10 + np.array([0, 0, -9.8]) * (1 / 120) ** 2 * .3; d = x - a[f]; x = a[f] + d / np.linalg.norm(d) * .12
            out[f] = H[f].T @ (x - a[f]) / .12
        ax = np.cross(tip / .12, out); ang = np.arcsin(np.clip(np.linalg.norm(ax, axis=1), 0, .99)); q = unit(ax + 1e-9) * (.16 * np.tanh(ang / .16))[:, None]; q[:, 1] = np.minimum(q[:, 1] * k, .02) * k if False else np.where(q[:, 1] * k < -.02, q[:, 1], np.where(q[:, 1] * k > .0, q[:, 1] * .3, q[:, 1])); q = gaussian_filter1d(q[:-1], 1, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(q, 1, axis=0, mode='nearest')
        if push is not None and s == 'R': q = q + np.asarray(push)
        R[:, i] = H @ rv(q) @ BR[i]
def blend(R, root, w):
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
def put(name, R, root, loop=False, nock=None, arrow=None, push=None, bow=None):
    """nock: string point (n,3) or None (string at rest). arrow: (R (n,3,3), p (n,3), scale (n))."""
    bow_ride(R); ro = rolls(R); hair(R, root, loop, push); p = fk(R, root); n = len(R)
    if bow is not None:
        for k_ in ('Bow', 'BowTop', 'BowBottom', 'BowNock'): R[:, ix[k_]] = bow[0]; p[:, ix[k_]] = bow[1] + (np.einsum('nij,j->ni', bow[0], loc[ix[k_]]) if k_ != 'Bow' else 0)
    if nock is not None: k = ~np.isnan(nock[:, 0]); p[k, ix['BowNock']] = nock[k]
    sc = np.zeros(n); A, q = R[:, BO] @ (BR[BO].T @ BR[ix['Arrow']]), p[:, BO] + np.einsum('nij,j->ni', R[:, BO], [.0155, -.1, NZ])
    if arrow is not None: A, q, sc = arrow
    for k in ('Arrow', 'Socket_Arrow_Release'): R[:, ix[k]] = A; p[:, ix[k]] = q
    if loop: R[-1], p[-1] = R[0], p[0]
    CL[name + '|R'], CL[name + '|p'], CL[name + '|s'] = R, p, sc; s = skin(R, p, ~isp('String')); z = s[..., 2]; js = ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; ang = [int(np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).as_rotvec(), axis=1)).max()) for x in ('B_R_Hand', 'B_L_Hand', 'Bow')]
    INFO[name] = {'s': round((n - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis chest head RH LH': st.max(0).round().astype(int).tolist(), 'max turn deg/frame RH LH bow': ang, 'wrist bend R L': (int(bend(R, 'R').max()), int(bend(R, 'L').max())), 'rolls (upper lo hi, hand lo hi)': ro}
def hang_right(R, src, k=1.0):                             # her right arm as the mirror of the donor's hanging left one
    M = np.diag([-1., 1, 1]); T = R if src is None else src
    for x in ('UpperArm', 'Forearm', 'Hand'):
        l, r = ix[f'B_L_{x}'], ix[f'B_R_{x}']; D = T[:, l] @ BR[l].T; R[:, r] = rv([0, OUT, 0]) @ M @ D @ M @ BR[r]
OUT = math.radians(9)
def carry(R, root, swing=0.0, wrist0=None, **kw):
    """Bow arm in stand and gaits: the bow level at her left side, the hand's path = the mean of the donor's plus a share of its swing."""
    p = fk(R, root); n = len(R); w = p[:, HL].copy(); h = p[:, ix['B_L_UpperArm']]; rel = w - h; m = rel[:-1].mean(0); rel = m * [1, 1, 1] + (rel - m) * swing; rel[:, 0] = np.maximum(rel[:, 0], 0) * .35 + .115; rel[:, 1] += -.02; L = .447 * ARM; rel[:, 2] = -np.sqrt(np.maximum(L ** 2 - rel[:, 0] ** 2 - rel[:, 1] ** 2, .16)); B = carryR(n, **kw); H = B @ bow_in_hand.T; two(R, p, 'L', 'arm', h + rel, np.tile([.35, .9, 0], (n, 1))); R[:, HL] = H; fingers(R, 'L', GRIP[None]); return R
# --- standing
def stand():
    c = load('k_stand'); T = 2.0; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * c['t'][-1]); hang_right(R, None); p = fk(R, root); br = np.sin(2 * math.pi * t / T)
    q = rv(np.outer(-.010 * br, X)); turn(R, 'B_Spine1', q); turn(R, 'B_Neck', rv(np.outer(.008 * br, X))); fingers(R, 'R', EASE[None]); carry(R, root); root = floor(R, root, 'feet', 0); return R, root
R, root = stand(); root[-1] = root[0]; R[-1] = R[0]; bow_ride(R); put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); FT = {s: CL['Standing|p'][0, ix[f'B_{s}_Foot']].copy() for s in 'LR'}; FR = {s: S0[ix[f'B_{s}_Foot']].copy() for s in 'LR'}
print('stand: feet', {s: FT[s].round(3).tolist() for s in 'LR'}, 'grip', CL['Standing|p'][0, BO].round(3))
def even_feet(R, root, low=.022):
    """Both feet do the same half a cycle apart (each averaged with the other's mirror), and the ball of the planted foot runs back at one speed: no foot slides while the game moves her."""
    n = len(R) - 1; h = n // 2; M = np.diag([-1., 1, 1]); z = root[:n, 2]; root[:n, 2] = .5 * z + .5 * np.roll(z, -h); root[n] = root[0]; p = fk(R, root); bn = {s: (ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']) for s in 'LR'}; k_ = {}; q = {}
    for s in 'LR':
        a, b = bn[s]; o = 'R' if s == 'L' else 'L'; c, d = bn[o]; mir = lambda i, j: M @ np.roll(R[:n, j] @ BR[j].T, -h, 0) @ M @ BR[i]; q[s] = [slerpR(R[:n, i], mir(i, j), np.full(n, .5)) for i, j in ((a, c), (b, d))]
        w = np.roll(p[:n, d], -h, 0) * [-1, 1, 1]; k_[s] = .5 * p[:n, b] + .5 * (w + [2 * root[:n, 0].mean(), 0, 0])
    v_ = []; win = {}
    for s in 'LR': z = k_[s][:, 2]; c = z < z.min() + low; i0 = next(i for i in range(n) if c[i] and not c[i - 1]); m = next(j for j in range(1, n) if not c[(i0 + j) % n]); win[s] = (i0, m); y = k_[s][(i0 + np.arange(m)) % n, 1]; v_.append(np.polyfit(np.arange(m), y, 1)[0])
    v = float(np.mean(v_))
    for s in 'LR':
        i0, m = win[s]; j = (i0 + np.arange(n)) % n; y = k_[s][j, 1]; u = np.arange(n); line = y[:m].mean() + v * (u - (m - 1) / 2); res = np.where(u < m, line - y, 0.); g0, g1 = res[0], res[m - 1]; w0, w1 = ss(4, 0, u - m + 1), ss(4, 0, n - u); res = np.where(u >= m, g1 * w1 * 0 + g1 * w0 + g0 * w1, res); k_[s][j, 1] = y + res
    for s in 'LR':
        a, b = bn[s]; off = BR[a].T @ (Bp[b] - Bp[a]); ank = k_[s] - q[s][0] @ off; ank = np.concatenate([ank, ank[:1]]); f = np.concatenate([q[s][0], q[s][0][:1]]); t = np.concatenate([q[s][1], q[s][1][:1]]); kn = p[:, ix[f'B_{s}_Calf']] - .5 * (p[:, ix[f'B_{s}_Thigh']] + p[:, a]); two(R, p, s, 'leg', ank, unit(kn + np.array([0, -.05, 0]))); R[:, a] = f; R[:, b] = t
    print('even feet: planted frames', {s: win[s] for s in win}, 'speed m/s', round(v * 30, 2)); return R, root
def gait(name, src, T=None, swing=.35, fl='loop', legs_=1.0, arms=1.0, pitch=18, lean=0.0, even=False):
    c = load(src); T = T or c['t'][-1]; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * c['t'][-1]); d = root[-1] - root[0]; root = root - np.outer(t / T, d * [1, 1, 0]); e = root[:-1].mean(0); root[:, :2] -= e[:2] - s0[:2]
    if legs_ != 1:                                         # a shorter stride: the legs swing less about their mean
        for x in ('B_L_Thigh', 'B_R_Thigh', 'B_L_Calf', 'B_R_Calf', 'B_L_Foot', 'B_R_Foot', 'B_L_Toe0', 'B_R_Toe0'): i = ix[x]; m_ = Ro.from_matrix(R[:-1, i]).mean().as_matrix(); R[:, i] = slerpR(np.repeat(m_[None], n, 0), R[:, i], np.full(n, legs_))
        root[:, 2] = root[:, 2].mean() + (root[:, 2] - root[:, 2].mean()) * legs_
    if lean: turn(R, 'B_Spine', np.repeat(rv(X * lean)[None], n, 0)); turn(R, 'B_Neck', np.repeat(rv(-X * lean * .8)[None], n, 0))
    for x in ('UpperArm', 'Forearm', 'Hand'): i = ix[f'B_R_{x}']; m_ = Ro.from_matrix(R[:-1, i]).mean().as_matrix(); R[:, i] = rv([0, OUT * .8, 0]) @ slerpR(np.repeat(m_[None], n, 0), R[:, i], np.full(n, arms))
    fingers(R, 'R', EASE[None]); carry(R, root, swing, pitch=pitch); root = floor(R, root, fl)
    if even: R, root = even_feet(R, root); root = floor(R, root, fl)
    R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
gait('Walking', 'k_walk'); gait('Running', 'p_run', T=.733, fl='low', swing=.30, legs_=.68, arms=.72, lean=.05, even=True)
def string_gap(R, root):
    """mm between the string at rest and the axis of the left forearm, per frame (needs about 42)"""
    p = fk(R, root); o = []
    for f in range(len(R)):
        a_, b_ = [p[f, BO] + R[f, BO] @ np.array([0, .187, z]) for z in (-.545, .545)]; c_, d_ = p[f, ix['B_L_Forearm']], p[f, HL]; u, v = np.linspace(0, 1, 120), np.linspace(0, .95, 40); o.append(np.linalg.norm((a_ + np.outer(u, b_ - a_))[:, None] - (c_ + np.outer(v, d_ - c_))[None], axis=-1).min() * 1000)
    return np.array(o)
# --- the shot
TILT = math.radians(28)                                  # the string hand leans, knuckles outwards, as archers do; it saves the forearm that much roll
OPENING = math.radians(21)                               # chest turned from the donor's side-on stance towards the target, so that the string clears the left sleeve
TR, TQ, TN, TE = 1.0, 11 / 30, 20 / 30, 5 / 3                      # release, hand at the quiver, arrow on the string, end
def attack(T=TE, tr=TR):
    a, b = load('m_draw'), load('m_rec'); n = round(T * 30) + 1; t = np.arange(n) / 30; ta = a['t'][-1]
    src = keys(t, [(0, 0), (.29, .38), (.42, .47), (TN, .62), (TR - .12, 1.0), (tr, ta + .17), (TR + .14, ta + .27), (TR + .36, ta + .45), (T, ta + .70)], 1.0); Ra, ra = sample(a, src); Rb, rb = sample(b, src - ta); k = src > ta; Ra[k] = Rb[k]; ra[k] = rb[k]; R, root = Ra, ra
    w = 1 - ss(0, .30, t) * (1 - ss(TR + .22, T, t)); R, root = blend(R, root, w)
    # feet: the right one steps back, then the left one forward; back again after the shot. The hips follow.
    yaw = lambda s, d: rv(Z * math.radians(d)) @ FR[s]; ST = {'R': (FT['R'] + [.02, .17, 0], -62), 'L': (FT['L'] + [-.035, -.13, 0], -28)}; WIN = {'R': ((.04, .30), (TR + .32, TR + .58)), 'L': ((.28, .53), (TR + .15, TR + .39))}; foot, frot = {}, {}
    for s in 'LR':
        (a0, a1), (b0, b1) = WIN[s]; u = ss(a0, a1, t) - ss(b0, b1, t); lift = sum(np.sin(math.pi * np.clip((t - x) / (y - x), 0, 1)) ** 2 for x, y in WIN[s]) * .055; foot[s] = FT[s] + np.outer(u, ST[s][0] - FT[s]) + np.outer(lift, Z); q = rv(np.outer(np.radians(ST[s][1]) * u, Z)) @ FR[s]; tilt = rv(np.outer(-lift * 3.0, X)); frot[s] = q @ np.eye(3); foot[s + 'l'] = lift
    mid = .5 * (foot['L'] + foot['R']); act = ss(.0, .45, t) - ss(TR + .2, TR + .6, t); root[:, :2] = s0[:2] + (gaussian_filter1d(mid, 1.5, axis=0, mode='nearest') - mid[0])[:, :2] + np.outer(act * ss(TN - .05, TR - .10, t), [0, .025]); root[:, 2] = s0[2] - act * .028
    turn(R, 'B_Pelvis', rv(np.outer(OPENING * act, Z)))
    # the pelvis and chest of the donor point at the target within a constant: turn so that the shoulders line up with the shot
    p = fk(R, root); f = round(tr * 30); sh = p[f, ix['B_L_UpperArm']] - p[f, ix['B_R_UpperArm']]; print('shoulder line at the release, degrees from the shot', round(math.degrees(math.atan2(sh[0], -sh[1])), 1), 'chest up', R[f, ix['B_Spine1']][:, 0].round(2))
    return t, R, root, foot, frot, act
t, R, root, foot, frot, act = attack(); n = len(t); fr = round(TR * 30)
def legs(R, root):
    p = fk(R, root)
    for s, k in (('L', 1), ('R', -1)): toe = -frot[s][:, :, 0] * 0 + np.einsum('nij,j->ni', frot[s] @ BR[ix[f'B_{s}_Foot']].T, Bp[ix[f'B_{s}_Toe0']] - Bp[ix[f'B_{s}_Foot']]); hipf = np.einsum('nij,j->ni', R[:, 0] @ BR[0].T, -Y); two(R, p, s, 'leg', foot[s], unit(unit(toe * [1, 1, 0]) + .5 * hipf)); R[:, ix[f'B_{s}_Foot']] = frot[s]; R[:, ix[f'B_{s}_Toe0']] = frot[s] @ BR[ix[f'B_{s}_Foot']].T @ BR[ix[f'B_{s}_Toe0']]
legs(R, root)
def shot(t, R, root, tq=TQ, tn=TN, D=.545):
    """Solves both arms: the bow from carry to aim, the arrow out of the quiver, nock, draw to the jaw, release."""
    n = len(t); up, fwd = np.tile(Z, (n, 1)), np.tile(-Y, (n, 1)); hd = ix['B_Head']
    # she looks at the target from the nocking on
    w = ss(.12, TN, t) * (1 - ss(TR + .2, TE - .08, t)); f = np.einsum('nij,j->ni', R[:, hd] @ BR[hd].T, -Y); q = np.array([Ro.from_matrix(minrot(a, b)).as_rotvec() for a, b in zip(f, np.tile([0, -1, .02], (n, 1)))]) * w[:, None]; turn(R, 'B_Neck', rv(q * .4)); turn(R, 'B_Head', rv(q * .6))
    u = np.einsum('nij,j->ni', R[:, hd] @ BR[hd].T, X); roll = np.arcsin(np.clip(u[:, 2], -1, 1)); turn(R, 'B_Head', rv(np.outer((roll + math.radians(4)) * w * .9, -Y)) if False else rv(np.outer(roll * w * .9, Y)))
    p = fk(R, root); dL, dR = p[:, HL].copy(), p[:, HR].copy(); el = lambda s, h: p[:, ix[f'B_{s}_Forearm']] - .5 * (p[:, ix[f'B_{s}_UpperArm']] + h); pL, pR = el('L', dL), el('R', dR)
    dL += np.outer(np.sin(math.pi * np.clip((t - TR - .02) / (TE - TR - .06), 0, 1)) ** 1.0, [.07, -.05, .05]); dL += np.outer(np.sin(math.pi * np.clip((t - .05) / (tn - .10), 0, 1)), [.03, -.03, 0])
    # bow: its axes go from the carry over a canted, lowered bow at the nocking to the upright aim
    pit, cant = keys(t, [(0, -20), (tn, -24), (tn + .16, -3), (TR - .12, 0), (TE, 0)]), keys(t, [(0, 40), (tn - .06, 27), (tn + .08, 8), (TR - .10, 6), (TE, 6)]); aim = np.stack([np.zeros(n), -np.cos(np.radians(pit)), np.sin(np.radians(pit))], 1); B1 = bowR(aim, up, -np.radians(cant)); wB = ss(.12, tn - .04, t) * (1 - ss(TR + .06, TR + .44, t)); B = slerpR(carryR(n), B1, wB)
    pL = steady(dL - p[:, ix['B_L_UpperArm']], pL)
    for it in range(4):                                    # the bow gives way where the wrist would bend more than 26 degrees
        q_ = R.copy(); left_to(q_, p, B, dL + np.einsum('nij,j->ni', B @ bow_in_hand.T, bow_off), pL); Hs = q_[:, ix['B_L_Forearm']] @ BR[ix['B_L_Forearm']].T @ BR[HL]; an = np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', Hs, q_[:, HL])).as_rotvec(), axis=1)); wd = bend(q_, 'L'); k_ = gaussian_filter1d(np.minimum(1, 26 / np.maximum(wd, 1)), 1.5, mode='nearest'); k_ = np.where((t > TR - .16) & (t < TR + .1), 1, k_); B = slerpR(Hs, q_[:, HL], k_) @ bow_in_hand
    B = B @ Ro.from_rotvec(np.outer(TW * np.sin(math.pi * np.clip((t - TR - .15) / (TE - TR - .17), 0, 1)) ** .7, Z)).as_matrix()
    aim = -B[:, :, 1]; H = B @ bow_in_hand.T; G = dL + np.einsum('nij,j->ni', H, bow_off); anc = p[:, hd] + np.einsum('nij,j->ni', R[:, hd] @ BR[hd].T, ANCHOR - Bp[hd]); GF = anc - np.einsum('nij,j->ni', B, [0, D, NZ]); wF = (ss(tn - .04, TR - .14, t) * (1 - ss(TR + .10, TR + .36, t)))[:, None]; G = G * (1 - wF) + GF * wF
    wg = (ss(TR + .02, TR + .16, t))[:, None]; G = G * (1 - wg) + gaussian_filter1d(G, 3.0, axis=0, mode='nearest') * wg      # the bow sinks in one line
    ends = (1 - ss(0, .16, t) * (1 - ss(TE - .2, TE, t)))[:, None]; G = G * (1 - ends) + CL['Standing|p'][0, BO] * ends; over = left_to(R, p, B, G, pL); print('left arm short by mm at the draw', int(over[fr] * 1000)); fingers(R, 'L', GRIP[None])
    ek = keys(t, [(0, (-.3, .9, 0)), (.17, (-.75, -.1, -.3)), (tq, (-.35, -.75, .5)), (.46, (-.85, -.35, .0)), (tn, (-.9, .1, -.1))]); we = ss(tn - .1, tn + .06, t)[:, None]; pR = unit(np.einsum('nij,nj->ni', R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T, unit(ek))) * (1 - we) + unit(pR) * we
    # string: at rest y .187, drawn D
    y = .187 + (D - .187) * ss(tn + .06, TR - .07, t) * (t <= TR + 1e-6); S = G + np.einsum('nij,nj->ni', B, np.c_[np.zeros(n), y, np.full(n, NZ)]); on = (t >= tn - 1e-6) & (t <= TR + 1e-6)
    # right hand: straight behind the forearm, on the string in line with the arrow
    def straight(): return R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ BR[HR]
    wS = ss(tq + .06, tn - .01, t) * (1 - ss(TR, TR + .30, t)); Q = ix['B_Spine1']; quiv = p[:, Q] + np.einsum('nij,j->ni', R[:, Q] @ BR[Q].T, SHAFT - Bp[Q]); wq = np.where(t < tq, ss(.02, tq, t), 1 - ss(tq + .02, tn - .04, t)); tgt = dR.copy(); Hr = R[:, HR].copy()
    for it in range(8):
        R0_ = R.copy(); two(R, p, 'R', 'arm', tgt, steady(tgt - p[:, ix['B_R_UpperArm']], pR)); fo = -R[:, ix['B_R_Forearm']][:, :, 0]; Fh = unit(fo * .62 + unit(aim) * .38); A_ = unit(B[:, :, 2] - (B[:, :, 2] * Fh).sum(1)[:, None] * Fh); A_ = A_ * math.cos(TILT) + np.cross(Fh, A_) * -math.sin(TILT); HS = np.stack([-Fh, A_, np.cross(-Fh, A_)], -1); Hr = slerpR(straight(), HS, wS); c = np.einsum('nij,j->ni', Hr, SP); dq = quiv - c - dR; kq = int(round(tq * 30)); kr = fr
        dS = S - c; late = np.where(t > TR, 1.0, 0.0); kn = int(round(tn * 30)); sh_ = p[:, ix['B_R_UpperArm']]; ch = R[:, Q] @ BR[Q].T; via = lambda x, v: sh_[int(round(x * 30))] + ch[int(round(x * 30))] @ np.array(v)
        ks = [(0, CL['Standing|p'][0, HR]), (VIA0[0], via(*VIA0)), (tq, (quiv - c)[kq]), (tq + 2 / 30, (quiv - c + LIFT * np.einsum('nij,j->ni', R[:, Q] @ BR[Q].T, QAX))[kq + 2]), (VIA1[0], via(*VIA1)), (tn, dS[kn])]; sp = CubicSpline([k[0] for k in ks], np.array([k[1] for k in ks]), bc_type=((1, np.zeros(3)), (1, (dS[kn + 1] - dS[kn - 1]) * 15)))(np.clip(t, 0, tn))
        e_ = CL['Standing|p'][0, HR]; out = CubicSpline([TR, TR + .11, TR + .30, TE - .20, TE], np.array([dS[fr], dS[fr] + REC[0], dS[fr] + REC[1], e_ + REC[2], e_]), bc_type=((1, np.array([-.7, .9, 0.])), (1, np.zeros(3))))(np.clip(t, TR, TE)); new = np.where((t <= tn)[:, None], sp, np.where((t <= TR + 1e-6)[:, None], dS, out)); e1 = (ss(TE - .2, TE, t))[:, None]; new = new * (1 - e1) + CL['Standing|p'][0, HR] * e1; tgt = .5 * tgt + .5 * new if it < 6 else new
    R[:, HR] = slerpR(Hr, np.repeat(S0[HR][None], n, 0), ends[:, 0]); cu = keys(t, [(0, EASE.ravel()), (.2, OPEN.ravel()), (tq + .02, HOOK.ravel()), (TR, HOOK.ravel()), (TR + .075, OPEN.ravel()), (TR + .3, EASE.ravel()), (TE, EASE.ravel())]).reshape(n, 5, 3); fingers(R, 'R', cu)
    p2 = fk(R, root); hs = p2[:, HR] + np.einsum('nij,j->ni', R[:, HR], SP); print('string to fingers mm while drawn', (np.linalg.norm(hs - S, axis=1)[on] * 1000).round(1).tolist(), '\nright hand to the quiver arrow mm', round(float(np.linalg.norm(hs - quiv, axis=1)[kq] * 1000), 1))
    # arrow: nock in the hand; its direction by the smoothest way that stays clear of her, from the quiver's axis to the bow
    Bh = R[:, HL] @ bow_in_hand; Gh = p2[:, HL] + np.einsum('nij,j->ni', R[:, HL], bow_off); rest = Gh + np.einsum('nij,j->ni', Bh, [.0186, 0, NZ + .001]); dn = unit(rest - S); k0, k1 = kq + 1, int(round(tn * 30)); fs = np.arange(k0, k1 + 1); qd = np.einsum('nij,j->ni', R[:, Q] @ BR[Q].T, -QAX); grow = keys(t, [(0, .50), (k0 / 30, .50), (k0 / 30 + .10, .72), (tn - .04, 1.0), (TE, 1.0)])
    path = arrow_way(R, p2, np.where((t >= tn - 1e-6)[:, None], S, hs), Bh, Gh, dn, qd, k0, k1, grow)
    dr = dn.copy(); dr[fs] = path; vis = (t >= k0 / 30 - 1e-6) & (t <= TR + 1e-6); nk = np.where((t >= tn - 1e-6)[:, None], S, hs); nk[t > TR] = S[fr]; dr[t > TR] = dn[fr]; dr[t < k0 / 30] = qd[k0]; nk[t < k0 / 30] = hs[k0]
    e = B[:, :, 2]; yy = unit(e - (e * dr).sum(1)[:, None] * dr); flat = np.linalg.norm(np.cross(e, dr), axis=1) < .2; AR = np.stack([np.cross(yy, dr), yy, dr], -1); sc = np.where(vis, grow, 0.0); org = nk + dr * (.386 * np.maximum(grow, .01))[:, None]
    nock = np.where(on[:, None], S, np.nan); push = np.outer(ss(tn - .02, TR - .15, t) * (1 - ss(TR + .16, TR + .40, t)), PUSH) + np.outer(ss(.02, .22, t) * (1 - ss(TR + .12, TR + .45, t)), PUSH2); return R, root, nock, (AR, org, sc), push
LIFT = .11                                               # the arrow comes this far straight out of the quiver before the hand swings forward
REC = np.array([[-.140, .075, .008], [-.30, .08, -.12], [-.05, -.05, .05]])        # the string hand after the release: back past the jaw, out, down
TW = 0.35                                                # the bow turns this much (radians) about its limbs while it sinks after the shot, so that the string clears the forearm
ANCHOR = warp(np.array([-.026, -.152, 1.455])); SHAFT = np.array([g['v'][isp('Nock_3')].mean(0)])[0]; q_ = g['v'][isp('Shaft_3')]; QAX = unit(q_[q_[:, 2] > q_[:, 2].mean()].mean(0) - q_[q_[:, 2] < q_[:, 2].mean()].mean(0)); PUSH = np.array([.28, 0, 0]); PUSH2 = np.array([.25, .45, 0])
R, root, nock, arrow, push = shot(t, R, root); put('Attack', R, root, nock=nock, arrow=arrow, push=push)
CL['Cast|R'], CL['Cast|p'], CL['Cast|s'] = CL['Attack|R'], CL['Attack|p'], CL['Attack|s']
def planted(R, root):                                      # feet stay where they stand; the legs follow the hips
    n = len(R); p = fk(R, root)
    for s in 'LR':
        kn = p[:, ix[f'B_{s}_Calf']] - .5 * (p[:, ix[f'B_{s}_Thigh']] + p[:, ix[f'B_{s}_Foot']]); two(R, p, s, 'leg', np.repeat(FT[s][None], n, 0), unit(kn * 3 + np.array([0, -.06, 0]))); R[:, ix[f'B_{s}_Foot']] = FR[s]; R[:, ix[f'B_{s}_Toe0']] = S0[ix[f'B_{s}_Toe0']]
def added(src, T, gain, warp=None):
    """The donor's movement from its first frame, laid over our standing pose. gain: share per joint group."""
    c = load(src); n = round(T * 30) + 1; t = np.linspace(0, T, n); q, rt = sample(c, keys(t, warp, .5) if warp else t / T * c['t'][-1]); out = np.zeros_like(q); e = 1 - ss(T - .22, T, t)
    for i, nm in enumerate(NM):
        k = next((v for a_, v in gain.items() if a_ in nm), 0); D = Ro.from_matrix(np.einsum('nij,kj->nik', q[:, i], q[0, i])).as_rotvec() * (k * e)[:, None]; out[:, i] = rv(D) @ S0[i]
    for s in 'LR':
        for x in ('UpperArmTwist', 'ForearmTwist', 'Hand'): i = ix[f'B_{s}_{x}']; out[:, i] = out[:, par[i]] @ S0[par[i]].T @ S0[i] if x != 'Hand' else out[:, ix[f'B_{s}_Forearm']] @ S0[ix[f'B_{s}_Forearm']].T @ S0[i]
        follow(out, f'B_{s}_Hand')
    return out, s0 + (rt - rt[0]) * (e * gain.get('root', 0))[:, None], t
def bow_arm(R, root, B, G):
    p = fk(R, root); el = p[:, ix['B_L_Forearm']] - .5 * (p[:, ix['B_L_UpperArm']] + p[:, HL]); left_to(R, p, B, G, steady(p[:, HL] - p[:, ix['B_L_UpperArm']], el, .8)); fingers(R, 'L', GRIP[None])
HL_ = 0.30
# hit: thrown back by the blow, the bow arm swings out, the feet hold
R, root, t = added('k_wince2', .6, {'Spine': .75, 'Neck': .7, 'Head': .7, 'Clavicle': .6, 'UpperArm': .42, 'Forearm': .4, 'Pelvis': .5, 'root': .55}, [(0, 0), (.10, .17), (.20, .34), (.32, .52), (.6, 1.0)]); planted(R, root); [R.__setitem__((slice(None), ix[f'B_R_{x}']), rv(np.outer(.30 * np.sin(math.pi * np.clip(t / .36, 0, 1)), Y)) @ R[:, ix[f'B_R_{x}']]) for x in ('UpperArm', 'Forearm', 'Hand')]; follow(R, 'B_R_Hand'); p = fk(R, root); k = np.sin(math.pi * np.clip(t / .6, 0, 1)) ** 1.0 * ss(0, .12, t) * (1 - ss(.42, .6, t)); H = p[:, HL]; B = carryR(len(t), pitch=18 + 12 * k, yaw=6 * k, lean=-6) @ Ro.from_rotvec(np.outer(HL_ * np.minimum(1, k * 1.6), Z)).as_matrix(); G = H + np.einsum('nij,j->ni', B @ bow_in_hand.T, bow_off); G = CL['Standing|p'][0, BO] + (G - G[0]) * .8; bow_arm(R, root, B, G); put('Hit', R, root)
# fidget: hand on the hip, a look round
c = load('k_fidget1'); T = 3.0; n = 91; t = np.linspace(0, T, n); R, root = sample(c, t); w = np.maximum(1 - ss(0, .35, t), ss(T - .4, T, t)); hang_right(R, None); R, root = blend(R, root, w); root = floor(R, root, 'feet', 1.0); carry(R, root)
p = fk(R, root); hw = ss(.15, .70, t) * (1 - ss(2.25, 2.85, t)); Q = R[:, 0] @ BR[0].T; hip = p[:, 0] + np.einsum('nij,j->ni', Q, HIP - Bp[0]); arc = np.outer(np.sin(math.pi * hw) * .035, [-1, -.3, 0]); tgt = p[:, HR] * (1 - hw)[:, None] + hip * hw[:, None] + arc; two(R, p, 'R', 'arm', tgt, unit(np.array([-.35, .9, 0]) * (1 - hw)[:, None] + np.array([-.85, .50, .05]) * hw[:, None])); st = R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ BR[HR]; F = unit(HIPF); N = np.array([1., -.1, .1]); N = unit(N - (N @ F) * F); A = np.cross(F, N); HH = Q @ np.stack([-F, A, np.cross(-F, A)], -1); st = slerpR(st, np.repeat(S0[HR][None], n, 0), w); R[:, HR] = slerpR(st, HH, hw); fingers(R, 'R', (EASE[None] * (1 - hw)[:, None, None] + np.array([[0, 0, 0], [-6, -14, -8], [-6, -14, -8], [-5, -13, -8], [-4, -12, -8]])[None] * hw[:, None, None])); put('Fidget', R, root, True)
# death: down on the knees, then on her face
def undouble(c):
    """The source clip holds three doubled frames in full movement, which show as a stutter: each pair becomes one key at its middle time."""
    R_, pr = c['raw'][:2]; d = np.linalg.norm(np.diff(pr, axis=0), axis=2).max(1); i = [k for k in range(1, len(d) - 1) if d[k] < .1 * min(d[k - 1], d[k + 1])]; keep = np.setdiff1d(np.arange(len(pr)), np.array(i, int) + 1); t = c['t'].copy(); t[i] = (c['t'][i] + c['t'][np.array(i) + 1]) / 2; print('doubled donor frames', i)
    return {**c, 'R': {k: v[keep] for k, v in c['R'].items()}, 'root': c['root'][keep], 't': t[keep], 'raw': (R_[keep], pr[keep], *c['raw'][2:])}
def death(T=1.3):
    c = undouble(load('y_die')); n = round(T * 30) + 1; t = np.linspace(0, T, n); tq = keys(t, [(0, 0), (.30, .20), (.62, .45), (.74, .54), (T, 1.03)], .8); R, root = sample(c, tq); Rr, pr, R0r, p0r, nm, S = c['raw']
    raw = {k: np.stack([np.interp(tq, c['t'], pr[:, S[k], a_]) for a_ in range(3)], 1) for k in ('B_Pelvis', 'B_L_Calf', 'B_R_Calf')}; DP = R[:, 0] @ BR[0].T
    for s, k in (('L', 1), ('R', -1)):
        hp = raw['B_Pelvis'] + np.einsum('nij,j->ni', DP, (np.array([k * .10, 0, -.045]))); d = unit(raw[f'B_{s}_Calf'] - hp); h = R[:, ix[f'B_{s}_Calf']][:, :, 1]; x = -d; y = unit(h - (h * x).sum(1)[:, None] * x); R[:, ix[f'B_{s}_Thigh']] = np.stack([x, y, np.cross(x, y)], -1)
    fingers(R, 'R', EASE[None]); fingers(R, 'L', GRIP[None]); w = 1 - ss(0, .28, t)
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], n, 0), w)
    root = root * (1 - w[:, None]) + s0 * w[:, None]; root[:, :2] += (s0 - root[0])[:2]; body_ = ~isp('String') & (W[:, [ix[f'B_L_Finger{a_}{b}'] for a_ in range(5) for b in ('', 1, 2)]].sum(1) < .3)
    z = skin(R, fk(R, root), body_)[..., 2].min(1); up = gaussian_filter1d(z, 1.2, mode='nearest'); root[:, 2] -= up; z = skin(R, fk(R, root), body_)[..., 2].min(1); root[:, 2] += gaussian_filter1d(np.maximum(0, .002 - z), .8); z = skin(R, fk(R, root), body_)[..., 2].min(1); root[:, 2] += np.maximum(0, .001 - z)
    # her hand opens as she falls; the bow drops beside her and lies flat
    R[:, HL] = R[:, ix['B_L_Forearm']] @ BR[ix['B_L_Forearm']].T @ BR[HL]; p = fk(R, root); q = CL['Standing|R'][0]; H0 = carryR(n) @ bow_in_hand.T; wh = 1 - ss(.02, .26, t); R[:, HL] = slerpR(R[:, HL], H0, wh); cu = keys(t, [(0, GRIP.ravel()), (.42, GRIP.ravel()), (.56, OPEN.ravel()), (T, EASE.ravel())]).reshape(n, 5, 3); fingers(R, 'L', cu, hold=1 - ss(.42, .56, t)); p = fk(R, root)
    B = R[:, HL] @ bow_in_hand; G = p[:, HL] + np.einsum('nij,j->ni', R[:, HL], bow_off); k = 14; z_ = unit(np.array(LAYDIR)); y_ = np.cross(Z, z_); y_ = y_ * (1 if y_ @ B[k][:, 1] > 0 else -1); Bf = np.stack([np.cross(y_, z_), y_, z_], -1); u = np.clip((t - t[k]) / .38, 0, 1); f_ = t > t[k]; v0 = (G[k] - G[k - 1]) * 30 * .5; Gf = np.array(LAY)
    B[f_] = slerpR(np.repeat(B[k][None], n, 0), np.repeat(Bf[None], n, 0), ss(0, 1, u))[f_]; path = G[k] + (Gf - G[k]) * np.stack([u * (1.6 - .6 * u), u * (1.6 - .6 * u), u ** 2], 1); G[f_] = path[f_]; bw = np.load(P / 'work/bow.npz')['v']; lo = (np.einsum('nij,vj->nvi', B, bw)[..., 2]).min(1) + G[:, 2]; G[:, 2] += np.where(f_, np.maximum(0, .003 - lo), 0)
    print('death: grip leaves the hand at', G[k].round(2), 'lies at', G[-1].round(2), 'hand', p[-1, HL].round(2), 'head', p[-1, ix['B_Head']].round(2), 'pelvis', p[-1, 0].round(2)); put('Death', R, root, bow=(B, G))
LAY, LAYDIR = [.50, -.85, .013], [0, -1, 0]                # found by drop.py
death(); n = 31
for a_ in '|R', '|p', '|s': CL['Dead' + a_] = np.repeat(CL['Death' + a_][-1:], n, 0)
# stride: speed of the planted sole; sliding of planted feet
for c in ('Walking', 'Running'):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []; h = .012 if c != 'Running' else .035
    for sd in (1, -1): i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); k = (lo[:-1] < h) & (lo[1:] < h); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((round(float(k.mean()), 2), round(float(np.median(vy[k])), 3)))
    INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o])) * (len(s) - 1) / 30, 3)
for c in ('Attack', 'Hit', 'Fidget'):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')): i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; q = s[:, i]; low = q[..., 2].min(1) < .004; m = q.mean(1)[:, :2]; o[n_] = (round(float(low.mean()), 2), int(np.linalg.norm(np.diff(m, axis=0), axis=1)[low[1:] & low[:-1]].sum() * 1000))
    INFO[c]['foot down share, slide mm'] = o
np.savez_compressed(P / 'work/clips.npz', **CL); [print(k, v) for k, v in INFO.items()]
