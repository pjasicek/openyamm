"""Step 2d: his clips on our skeleton. Bodies from the library (keys resolved in work/donors.txt); arms, hands, bow, string and arrow are solved here:
the bow sits in the fist, the string runs through the drawing fingers, the arrow lies on string and bow hand.
Everything here is written in the MIRROR (motion.py): L is the bow arm (his right), R the drawing arm (his left), +x the bow side. put() turns it back.
Writes work/clips.npz (30 fps, world matrices per joint, arrow scale). Run with claude_shared/gltf_venv."""
import json, sys
from scipy.interpolate import CubicSpline
from motion import *
from arrow import solve as arrow_way
CL, OUT_, INFO = {}, {}, {}; HL, HR, BO, S1, HD = (ix[x] for x in ('B_L_Hand', 'B_R_Hand', 'Bow', 'B_Spine1', 'B_Head')); bow_in_hand = BR[HL].T @ BR[BO]; bow_off = BR[HL].T @ (Bp[BO] - Bp[HL])
GP = json.loads((P / 'scripts/grip.json').read_text()); GRIP = np.array(GP['hinge']); THUMB['L'] = np.array(GP['base'])
HOOK = np.array([[18, 12, 20], [22, 62, 30], [20, 66, 30], [24, 64, 30], [46, 60, 30]], float); EASE = np.array([[4, 6, 8], [8, 14, 8], [12, 18, 10], [16, 22, 12], [20, 26, 14]], float); OPEN = np.array([[-6, 0, -4], [-4, -4, 0], [-2, -6, 0], [0, -6, 0], [2, -4, 0]], float)
UL, FL = np.linalg.norm(loc[ix['B_L_Forearm']]), np.linalg.norm(loc[HL]); ARM = (UL + FL) / .447; fr_ = lambda R, j: R[:, j] @ BR[j].T; ein = lambda R, v: np.einsum('nij,nj->ni' if np.ndim(v) > 1 else 'nij,j->ni', R, v)
def hook_point():                                          # where the string lies in the hooked fingers, in the hand's axes; between first and middle finger
    q = BR[None].copy(); fingers(q, 'R', HOOK[None]); p = fk(q, Bp[0][None])[0]; o = []
    for f in (1, 2): k = ix[f'B_R_Finger{f}2']; o.append(p[k] + unit(q[0, k][:, 2] + q[0, par[k]][:, 2]) * .0098)
    return BR[HR].T @ (np.mean(o, 0) - Bp[HR])
SP = hook_point()
def bowR(aim, up, cant=0.0):
    """Bow axes (n,3,3) from the shooting direction, up and cant (radians)."""
    y = -unit(aim); z = unit(up - (up * y).sum(-1, keepdims=True) * y); x = np.cross(y, z); M = np.stack([x, y, z], -1); return M @ Ro.from_rotvec(np.outer(np.broadcast_to(cant, len(M)), Y)).as_matrix()
PITCH, YAW, LEAN, ROLL = 32, -16, -6, .42                  # the sprite's carry: level at the hip, front tip up and inwards, string on top
def carryR(n, pitch=PITCH, yaw=YAW, lean=LEAN):
    a, b, c = (np.radians(np.broadcast_to(x, n)) for x in (pitch, yaw, lean)); z = np.stack([np.sin(b) * np.cos(a), -np.cos(b) * np.cos(a), np.sin(a)], 1); up = np.stack([np.sin(c), np.zeros(n), np.cos(c)], 1); y = unit(up - (up * z).sum(1)[:, None] * z); return np.stack([np.cross(y, z), y, z], -1) @ rv([0, 0, ROLL])
def left_to(R, p, B, grip, pole):
    H = B @ bow_in_hand.T; wr = grip - ein(H, bow_off); over = two(R, p, 'L', 'arm', wr, pole); R[:, HL] = H; return over
def soles(R, root): return skin(R, fk(R, root), SOLE)
def floor(R, root, mode='feet', sig=1.0):
    z = soles(R, root)[..., 2].min(1); root = root.copy()
    if mode == 'feet': root[:, 2] -= gaussian_filter1d(z, sig, mode='nearest') if sig else z
    elif mode == 'loop': root[:, 2] -= gaussian_filter1d(z[:-1], sig, mode='wrap')[np.r_[0:len(z) - 1, 0]]
    elif mode == 'low': root[:, 2] -= np.percentile(z, 5)
    return root
def blend(R, root, w):
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
PAUL, SLIDE, LIFT = .42, .044, .26
behind = lambda a: ss(-.90, -.55, a[:, 1])                 # 1 when the upper arm (chest axes) reaches backwards
back = lambda a: ss(-.45, -.05, a[:, 1])                   # the same, only for arms that really leave the front
def plate_out(R, k=1.):                                          # and slides outwards as the arm comes up, so that its inner corner stays clear of the coif: metres (n,3) for each side
    o = {}
    for s in 'LR': c, u = ix[f'B_{s}_Clavicle'], ix[f'B_{s}_UpperArm']; q = np.einsum('nji,nj->ni', fr_(R, c), -R[:, u][:, :, 0]); a = np.degrees(np.arccos(np.clip(q @ -BR[u][:, 0], -1, 1))); o[s] = ein(fr_(R, S1), X * (1 if s == 'L' else -1)) * (SLIDE * k * ss(20, 48, a) * (.23 + .77 * behind(q)))[:, None]
    return o
def shoulder_on(R, root, s, k):                            # the shoulder comes forward by k radians (n) of the collar bone; the hand stays where it is
    h_ = ix[f'B_{s}_Hand']; keep = {i: R[:, i].copy() for i in [h_] + KIDS[h_]}; p = fk(R, root); h = p[:, h_].copy(); el = p[:, ix[f'B_{s}_Forearm']] - .5 * (p[:, ix[f'B_{s}_UpperArm']] + h); turn(R, f'B_{s}_Clavicle', rv(ein(fr_(R, S1), Z) * (k * (1 if s == 'R' else -1))[:, None])); two(R, fk(R, root), s, 'arm', h, el)
    for i, q in keep.items(): R[:, i] = q
bump = lambda t, a, b, c, d: ss(a, b, t) * (1 - ss(c, d, t))
def plates(R):                                             # each shoulder plate rides on the collar bone and takes a share of the arm's lift, none of its roll
    for s in 'LR':
        c, u = ix[f'B_{s}_Clavicle'], ix[f'B_{s}_UpperArm']; qc = fr_(R, c); d0 = -BR[u][:, 0]; a = np.einsum('nji,nj->ni', qc, -R[:, u][:, :, 0]); sw_ = np.array([Ro.from_matrix(minrot(d0, x)).as_rotvec() for x in a]); R[:, ix[f'B_{s}_Pauldron']] = qc @ rv(sw_ * np.stack([np.full(len(a), PAUL), np.full(len(a), PAUL), PAUL - .32 * back(a)], 1) * (1 + LIFT / PAUL * np.maximum((1 - back(a)) * ss(-.99, -.85, a[:, 1]), 2.2 * ss(-.65, -.15, a[:, 2]) * ss(-.88, -.62, a[:, 1]) * ss(.45, .7, np.abs(a[:, 0])) * (1 if s == 'R' else 0)) * ss(.45, 1.15, np.linalg.norm(sw_, axis=1)))[:, None]) @ BR[ix[f'B_{s}_Pauldron']]
def put(name, R, root, loop=False, nock=None, arrow=None, quiver=None, plate=None):
    """nock: string point (n,3) or nan (string at rest). arrow: (R (n,3,3), p (n,3), scale (n)). quiver: its world rotation and place (n,3,3), (n,3)."""
    R[:, BO] = R[:, HL] @ bow_in_hand; [R.__setitem__((slice(None), ix[k]), R[:, BO]) for k in ('BowTop', 'BowBottom', 'BowNock')]; ro = rolls(R); plates(R); qv = ix['B_Quiver']; R[:, qv] = R[:, S1] @ BR[S1].T @ BR[qv] if quiver is None else quiver[0]; p = fk(R, root); n = len(R); po = plate_out(R, quiver is None); po['R'] = po['R'] + (0 if plate is None else ein(fr_(R, S1), plate))
    for s in 'LR': p[:, ix[f'B_{s}_Pauldron']] += po[s]
    if quiver is not None: p[:, qv] = quiver[1]
    if nock is not None: k = ~np.isnan(nock[:, 0]); p[k, ix['BowNock']] = nock[k]
    sc = np.zeros(n); A, q = R[:, BO] @ (BR[BO].T @ BR[ix['Arrow']]), p[:, BO] + ein(R[:, BO], np.array([.0155, -.1, NZ]))
    if arrow is not None: A, q, sc = arrow
    for k in ('Arrow', 'Socket_Arrow_Release'): R[:, ix[k]] = A; p[:, ix[k]] = q
    if loop: R[-1], p[-1] = R[0], p[0]
    CL[name + '|R'], CL[name + '|p'], CL[name + '|s'] = R, p, sc; a, b = real(R, p); OUT_[name + '|R'], OUT_[name + '|p'], OUT_[name + '|s'] = a, b, sc
    z = skin(R, p, ~isp('String'))[..., 2]; js = ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; ang = [int(np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).as_rotvec(), axis=1)).max()) for x in ('B_R_Hand', 'B_L_Hand', 'Bow')]
    INFO[name] = {'s': round((n - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis chest head draw bow': st.max(0).round().astype(int).tolist(), 'max turn deg/frame draw bow Bow': ang, 'wrist bend draw bow': (int(bend(R, 'R').max()), int(bend(R, 'L').max())), 'rolls': ro}
def hang(R, w=1.0, out=0.0, bent=0.0, amp=1.0):
    """The free arm hangs a little out from the skirt, elbow soft: its mean pose is ours, the donor gives the swing."""
    n = len(R); d = {'UpperArm': unit([-.36 - out, .10, -.92]), 'Forearm': unit([-.16 - out + .12 * bent, -.42 - .75 * bent, -.89 + .55 * bent])}; qs = fr_(R, S1); base = Ro.from_matrix(qs[:-1] if n > 2 else qs).mean().as_matrix()
    for x in ('UpperArm', 'Forearm'):
        i = ix[f'B_R_{x}']; a = R[:, i]; m_ = Ro.from_matrix(a[:-1] if n > 2 else a).mean().as_matrix(); aim = base @ minrot(-BR[i][:, 0], base.T @ d[x]) @ BR[i]; D = a @ m_.T; D = rv(Ro.from_matrix(D).as_rotvec() * amp); R[:, i] = slerpR(a, D @ aim, np.full(n, w))
    R[:, HR] = R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ rv([0, 0, 0]) @ BR[HR]
OUT_X, FWD = .185, .075                                    # grip hand from its shoulder: outwards, forwards
def carry(R, root, swing=0.0, **kw):
    """Bow arm in stand and gaits: the hand's path = our place at the hip plus a share of the donor's swing."""
    p = fk(R, root); n = len(R); rel = p[:, HL] - p[:, ix['B_L_UpperArm']]; m = rel[:-1].mean(0); d = (rel - m) * swing * [.5, 1, 1]; rel = np.array([OUT_X, -FWD, 0]) + d; L = (UL + FL) * .955; rel[:, 2] = -np.sqrt(np.maximum(L ** 2 - rel[:, 0] ** 2 - rel[:, 1] ** 2, .12)); B = carryR(n, **kw); H = B @ bow_in_hand.T; two(R, p, 'L', 'arm', p[:, ix['B_L_UpperArm']] + rel, np.tile([.55, .85, 0], (n, 1))); R[:, HL] = H; fingers(R, 'L', GRIP[None]); return R
def legs_to(R, root, foot, frot, tw=.5):
    p = fk(R, root)
    for s in 'LR': toe = ein(frot[s] @ BR[ix[f'B_{s}_Foot']].T, Bp[ix[f'B_{s}_Toe0']] - Bp[ix[f'B_{s}_Foot']]); hipf = ein(fr_(R, 0), -Y); two(R, p, s, 'leg', foot[s], unit(unit(toe * [1, 1, 0]) + tw * hipf)); R[:, ix[f'B_{s}_Foot']] = frot[s]; R[:, ix[f'B_{s}_Toe0']] = frot[s] @ BR[ix[f'B_{s}_Foot']].T @ BR[ix[f'B_{s}_Toe0']]
# --- standing: the donor's body, weight lower, knees bent, feet a stride apart as in the sprite
DROP = .036
def stand():
    c = load('w_stand', True); T = 2.4; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * c['t'][-1]); R[:] = np.repeat(Ro.from_matrix(R[:-1].transpose(1, 0, 2, 3).reshape(-1, 3, 3)).as_matrix().reshape(NJ, n - 1, 3, 3)[:, :1].transpose(1, 0, 2, 3), n, 0); root = np.repeat(root[:1], n, 0); root[:, :2] = 0
    br = np.sin(2 * math.pi * t / T); turn(R, 'B_Pelvis', np.repeat(rv(X * math.radians(3))[None], n, 0)); turn(R, 'B_Spine1', rv(np.outer(-.012 * br, X))); turn(R, 'B_Neck', rv(np.outer(.010 * br, X))); root = floor(R, root, 'feet', 0); p = fk(R, root); foot, frot = {}, {}
    f = ein(fr_(R, HD), -Y); turn(R, 'B_Neck', np.array([minrot(a, unit(a * [.15, 1, 0] + [0, 0, -.03])) for a in f]))      # he looks ahead, level
    for s, (x, y, a) in {'L': (.150, .070, 18), 'R': (-.150, -.080, -14)}.items():
        foot[s] = np.tile([x, y, Bp[ix[f'B_{s}_Foot'], 2]], (n, 1)); frot[s] = np.repeat((rv(Z * math.radians(a) - 0 * Z) @ rv(Z * -math.atan2(*(Bp[ix[f'B_{s}_Toe0']] - Bp[ix[f'B_{s}_Foot']])[:2] * [1, -1])) @ BR[ix[f'B_{s}_Foot']])[None], n, 0)
    root[:, 2] = 0; h = Bp[0, 2] - DROP - .004 * (.5 - .5 * np.cos(2 * math.pi * t / T)); root[:, 2] = h; root[:, 0] += .006 * np.sin(2 * math.pi * t / T); legs_to(R, root, foot, frot); hang(R); fingers(R, 'R', EASE[None] + 3 * br[:, None, None]); carry(R, root); return R, root
R, root = stand(); root[-1] = root[0]; R[-1] = R[0]; put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); FT = {s: CL['Standing|p'][0, ix[f'B_{s}_Foot']].copy() for s in 'LR'}; FR = {s: S0[ix[f'B_{s}_Foot']].copy() for s in 'LR'}
print('stand: feet', {s: FT[s].round(3).tolist() for s in 'LR'}, 'grip', CL['Standing|p'][0, BO].round(3), 'free hand', CL['Standing|p'][0, HR].round(3))
# --- gaits
def even_feet(R, root, low=.022):
    """Both feet do the same half a cycle apart (each averaged with the other's mirror), and the ball of the planted foot runs back at one speed: no foot slides while the game moves him."""
    n = len(R) - 1; h = n // 2; z = root[:n, 2]; root[:n, 2] = .5 * z + .5 * np.roll(z, -h); root[n] = root[0]; p = fk(R, root); bn = {s: (ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']) for s in 'LR'}; k_ = {}; q = {}
    for s in 'LR':
        a, b = bn[s]; o = 'R' if s == 'L' else 'L'; c, d = bn[o]; mir = lambda i, j: MM @ np.roll(R[:n, j] @ BR[j].T, -h, 0) @ MM @ BR[i]; q[s] = [slerpR(R[:n, i], mir(i, j), np.full(n, .5)) for i, j in ((a, c), (b, d))]; w = np.roll(p[:n, d], -h, 0) * [-1, 1, 1]; k_[s] = .5 * p[:n, b] + .5 * (w + [2 * root[:n, 0].mean(), 0, 0])
    v_ = []; win = {}
    for s in 'LR': z = k_[s][:, 2]; c = z < z.min() + low; i0 = next(i for i in range(n) if c[i] and not c[i - 1]); m = next(j for j in range(1, n) if not c[(i0 + j) % n]); win[s] = (i0, m); y = k_[s][(i0 + np.arange(m)) % n, 1]; v_.append(np.polyfit(np.arange(m), y, 1)[0])
    v = float(np.mean(v_))
    for s in 'LR': i0, m = win[s]; j = (i0 + np.arange(n)) % n; y = k_[s][j, 1]; u = np.arange(n); line = y[:m].mean() + v * (u - (m - 1) / 2); res = np.where(u < m, line - y, 0.); g0, g1 = res[0], res[m - 1]; res = np.where(u >= m, g1 * ss(4, 0, u - m + 1) + g0 * ss(4, 0, n - u), res); k_[s][j, 1] = y + res
    for s in 'LR':
        a, b = bn[s]; off = BR[a].T @ (Bp[b] - Bp[a]); ank = k_[s] - q[s][0] @ off; ank = np.concatenate([ank, ank[:1]]); f = np.concatenate([q[s][0], q[s][0][:1]]); t = np.concatenate([q[s][1], q[s][1][:1]]); kn = p[:, ix[f'B_{s}_Calf']] - .5 * (p[:, ix[f'B_{s}_Thigh']] + p[:, a]); two(R, p, s, 'leg', ank, unit(kn + np.array([0, -.05, 0]))); R[:, a] = f; R[:, b] = t
    print('even feet: planted frames', win, 'speed m/s', round(v * 30, 2)); return R, root
def calm(R, k_roll=.5, k_yaw=.4):
    """Neck and head take back most of the trunk's roll and swing: the head stays level and looks ahead."""
    f = fr_(R, HD); m = Ro.from_matrix(f[:-1]).mean(); e = (Ro.from_matrix(f) * m.inv()).as_rotvec(); lv = m.as_matrix() @ -Y; turn(R, 'B_Neck', rv(-e * .40)); turn(R, 'B_Head', rv(-e * .45)); f = ein(fr_(R, HD), -Y); a = f.mean(0); q = minrot(a, unit([0, -1, -.04])); turn(R, 'B_Neck', np.repeat(rv(Ro.from_matrix(q).as_rotvec() * .5)[None], len(R), 0)); f = ein(fr_(R, HD), -Y).mean(0); turn(R, 'B_Head', np.repeat(minrot(f, unit([0, -1, -.04]))[None], len(R), 0))
def gait(name, src, T=None, bent=0.0, quiet=0.0, swing=.35, fl='loop', legs_=1.0, arms=1.0, lean=0.0, even=False, mir=True, drop=0.0, **kw):
    c = load(src, mir); T = T or c['t'][-1]; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * c['t'][-1]); d = root[-1] - root[0]; root = root - np.outer(t / T, d * [1, 1, 0]); e = root[:-1].mean(0); root[:, :2] -= e[:2] - s0[:2]
    if legs_ != 1:                                         # a shorter stride: the legs swing less about their mean
        for x in ('B_L_Thigh', 'B_R_Thigh', 'B_L_Calf', 'B_R_Calf', 'B_L_Foot', 'B_R_Foot', 'B_L_Toe0', 'B_R_Toe0'): i = ix[x]; m_ = Ro.from_matrix(R[:-1, i]).mean().as_matrix(); R[:, i] = slerpR(np.repeat(m_[None], n, 0), R[:, i], np.full(n, legs_))
        root[:, 2] = root[:, 2].mean() + (root[:, 2] - root[:, 2].mean()) * legs_
    if lean: turn(R, 'B_Spine', np.repeat(rv(X * lean)[None], n, 0))
    if quiet:                                              # the trunk sways less to the sides
        p = fk(R, root); a = np.arctan2(p[:, HD, 0] - p[:, 0, 0], p[:, HD, 2] - p[:, 0, 2]); turn(R, 'B_Spine', rv(np.outer(-quiet * a, Y)))
    calm(R); hang(R, 1, .03, bent, amp=arms); fingers(R, 'R', EASE[None]); carry(R, root, swing, **kw); root = floor(R, root, fl)
    if even: R, root = even_feet(R, root); root = floor(R, root, fl)
    R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
# GAITS
FORW, AWAY = .14, .44                                      # the drawing shoulder at .63 s of the attack; the free arm away from the quiver in the fall
gait('Walking', 'w_walk', swing=.35, pitch=24, arms=.8, even=True); gait('Running', 'w_run', T=.7, fl='low', swing=.28, legs_=.68, arms=.7, bent=.8, quiet=.5, even=True, pitch=20)
# --- the shot: the drawing foot steps back out of the stand, the body turns side on, hand to the quiver, arrow on the string, draw, release, and back
TILT = math.radians(18.4)                                  # the string hand leans, knuckles outwards, as archers do; it saves the forearm that much roll
OPENING = math.radians(20.4)                               # chest turned from the donor's side-on stance towards the target, so that the string clears the sleeve
TR, TQ, TN, TE = .80, 9 / 30, 16 / 30, 1.5                # release, hand at the quiver, arrow on the string, end
BACK, PIV, WINR = (-.125, .235), -8, ((.02, .27), (TR + .24, TR + .52))      # where the drawing foot goes, how the bow foot turns, when it steps
def attack(T=TE, tr=TR):
    a, b = load('m_draw'), load('m_rec'); n = round(T * 30) + 1; t = np.arange(n) / 30; ta = a['t'][-1]
    src = keys(t, [(0, 0), (.24, .38), (.34, .47), (TN, .62), (tr - .10, 1.0), (tr, ta + .17), (tr + .14, ta + .27), (tr + .34, ta + .45), (T, ta + .70)], 1.0); Ra, ra = sample(a, src); Rb, rb = sample(b, src - ta); k = src > ta; Ra[k] = Rb[k]; ra[k] = rb[k]; R, root = Ra, ra
    w = 1 - ss(0, .28, t) * (1 - ss(tr + .18, T - .02, t)); R, root = blend(R, root, w); foot, frot = {}, {}
    (a0, a1), (b0, b1) = WINR; u = ss(a0, a1, t) - ss(b0, b1, t); lift = sum(np.sin(math.pi * np.clip((t - x) / (y - x), 0, 1)) ** 2 for x, y in WINR) * .06; ST = np.array([*BACK, FT['R'][2]]); foot['R'] = FT['R'] + np.outer(u, ST - FT['R']) + np.outer(lift, Z); frot['R'] = rv(np.outer(-lift * 3.0, X)) @ rv(np.outer(math.radians(-48) * u, Z)) @ FR['R']
    foot['L'] = np.repeat(FT['L'][None], n, 0); frot['L'] = np.repeat(FR['L'][None], n, 0); v = ss(.10, .36, t) - ss(tr + .20, tr + .46, t); q = rv(np.outer(math.radians(PIV) * v, Z)); ball = np.array([*CL['Standing|p'][0, ix['B_L_Toe0']][:2], 0]); foot['L'] = ball + ein(q, foot['L'] - ball); frot['L'] = q @ frot['L']       # he turns on the ball of the bow foot
    mid = .54 * foot['L'] + .46 * foot['R']; act = ss(.0, .40, t) - ss(tr + .18, tr + .54, t); root[:, :2] = s0[:2] + (gaussian_filter1d(mid, 2.0, axis=0, mode='nearest') - mid[0])[:, :2] + np.outer(act * ss(TN - .05, tr - .06, t), [0, .02]); root[:, 2] = s0[2] + act * .008
    turn(R, 'B_Pelvis', rv(np.outer(OPENING * act, Z))); p = fk(R, root); f = round(tr * 30); sh = p[f, ix['B_L_UpperArm']] - p[f, ix['B_R_UpperArm']]; print('shoulder line at the release, degrees from the shot', round(math.degrees(math.atan2(sh[0], -sh[1])), 1), 'chest up', R[f, S1][:, 0].round(2), 'over the feet', (p[f, 0, :2] - mid[f, :2]).round(3))
    return t, R, root, foot, frot, act
def shot(t, R, root, tq=TQ, tn=TN, D=None):
    """Solves both arms: the bow from carry to aim, the arrow out of the quiver, nock, draw to the jaw, release."""
    D = D or DRAW; n = len(t); up = np.tile(Z, (n, 1)); fr = round(TR * 30); kq = round(tq * 30); kn = round(tn * 30)
    w = ss(.10, tn, t) * (1 - ss(TR + .2, TE - .08, t)); f = ein(fr_(R, HD), -Y); q = np.array([Ro.from_matrix(minrot(a, b)).as_rotvec() for a, b in zip(f, np.tile([0, -1, .0], (n, 1)))]) * w[:, None]; turn(R, 'B_Neck', rv(q * .4)); turn(R, 'B_Head', rv(q * .6))      # he looks at the target from the nocking on
    u = ein(fr_(R, HD), X); roll = np.arcsin(np.clip(u[:, 2], -1, 1)); turn(R, 'B_Head', rv(np.outer(roll * w * .9, Y)))
    p = fk(R, root); dL, dR = p[:, HL].copy(), p[:, HR].copy(); el = lambda s, h: p[:, ix[f'B_{s}_Forearm']] - .5 * (p[:, ix[f'B_{s}_UpperArm']] + h); pL, pR = el('L', dL), el('R', dR)
    dL += np.outer(np.sin(math.pi * np.clip((t - TR - .02) / (TE - TR - .06), 0, 1)), [.07, -.05, .05]); dL += np.outer(np.sin(math.pi * np.clip((t - .05) / (tn - .10), 0, 1)), [.03, -.03, 0])
    # bow: its axes go from the carry over a canted, lowered bow at the nocking to the upright aim
    pit, cant = keys(t, [(0, -20), (tn, -22), (tn + .12, -3), (TR - .08, 0), (TE, 0)]), keys(t, [(0, 40), (tn - .06, 27), (tn + .07, 8), (TR - .07, 6), (TE, 6)]); aim = np.stack([np.zeros(n), -np.cos(np.radians(pit)), np.sin(np.radians(pit))], 1); B1 = bowR(aim, up, -np.radians(cant)); wB = ss(.10, tn - .04, t) * (1 - ss(TR + .06, TR + .44, t)); B = slerpR(carryR(n), B1, wB)
    pL = steady(dL - p[:, ix['B_L_UpperArm']], pL)
    for it in range(4):                                    # the bow gives way where the wrist would bend more than 26 degrees
        q_ = R.copy(); left_to(q_, p, B, dL + ein(B @ bow_in_hand.T, bow_off), pL); Hs = q_[:, ix['B_L_Forearm']] @ BR[ix['B_L_Forearm']].T @ BR[HL]; wd = bend(q_, 'L'); k_ = gaussian_filter1d(np.minimum(1, 26 / np.maximum(wd, 1)), 1.5, mode='nearest'); k_ = np.where((t > TR - .13) & (t < TR + .1), 1, k_); B = slerpR(Hs, q_[:, HL], k_) @ bow_in_hand
    B = B @ Ro.from_rotvec(np.outer(TW * np.sin(math.pi * np.clip((t - TR - .12) / (TE - TR - .14), 0, 1)) ** .7, Z)).as_matrix()
    aim = -B[:, :, 1]; H = B @ bow_in_hand.T; G = dL + ein(H, bow_off); anc = p[:, HD] + ein(fr_(R, HD), ANCHOR - Bp[HD]); GF = anc - ein(B, np.array([0, D, NZ])); wF = (ss(tn - .04, TR - .10, t) * (1 - ss(TR + .10, TR + .36, t)))[:, None]; G = G * (1 - wF) + GF * wF
    wg = (ss(TR + .02, TR + .16, t))[:, None]; G = G * (1 - wg) + gaussian_filter1d(G, 3.0, axis=0, mode='nearest') * wg      # the bow sinks in one line
    ends = (1 - ss(0, .16, t) * (1 - ss(TE - .2, TE, t)))[:, None]; G = G * (1 - ends) + CL['Standing|p'][0, BO] * ends; over = left_to(R, p, B, G, pL); print('bow arm short by mm at the draw', int(over[fr] * 1000)); fingers(R, 'L', GRIP[None])
    ek = keys(t, [(0, (-.3, .9, 0)), (.14, (-.75, -.1, -.3)), (tq, (-.35, -.75, .5)), (tq + .09, (-.85, -.35, .0)), (tn, (-.9, .1, -.1))]); we = ss(tn - .1, tn + .06, t)[:, None]; pR = unit(ein(fr_(R, S1), unit(ek))) * (1 - we) + unit(pR) * we
    y = BRC + (D - BRC) * ss(tn + .05, TR - .05, t) * (t <= TR + 1e-6); S = G + ein(B, np.c_[np.zeros(n), y, np.full(n, NZ)]); on = (t >= tn - 1e-6) & (t <= TR + 1e-6)      # string: at rest y BRC, drawn D
    straight = lambda: R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ BR[HR]
    wS = ss(tq + .05, tn - .01, t) * (1 - ss(TR, TR + .30, t)); QM = fr_(R, S1); quiv = p[:, S1] + ein(QM, SHAFT - Bp[S1]); tgt = dR.copy()
    for it in range(16):                                   # drawing hand: straight behind the forearm, on the string in line with the arrow
        two(R, p, 'R', 'arm', tgt, steady(tgt - p[:, ix['B_R_UpperArm']], pR)); fo = -R[:, ix['B_R_Forearm']][:, :, 0]; Fh = unit(fo * .62 + unit(aim) * .38); A_ = unit(B[:, :, 2] - (B[:, :, 2] * Fh).sum(1)[:, None] * Fh); A_ = A_ * math.cos(TILT) + np.cross(Fh, A_) * -math.sin(TILT); HS = np.stack([-Fh, A_, np.cross(-Fh, A_)], -1); Hr = slerpR(straight(), HS, wS); c = ein(Hr, SP)
        dS = S - c; sh_ = p[:, ix['B_R_UpperArm']]; via = lambda x, v: sh_[round(x * 30)] + QM[round(x * 30)] @ (np.array(v) * ARM)
        ks = [(0, CL['Standing|p'][0, HR]), (VIA0[0], via(*VIA0)), (tq, (quiv - c)[kq]), (tq + 2 / 30, (quiv - c + LIFT * ein(QM, QAX))[kq + 2]), (VIA1[0], via(*VIA1)), (tn, dS[kn])]; sp = CubicSpline([k[0] for k in ks], np.array([k[1] for k in ks]), bc_type=((1, np.zeros(3)), (1, (dS[kn + 1] - dS[kn - 1]) * 15)))(np.clip(t, 0, tn))
        e_ = CL['Standing|p'][0, HR]; out = CubicSpline([TR, TR + .11, TR + .30, TE - .20, TE], np.array([dS[fr], dS[fr] + REC[0], dS[fr] + REC[1], e_ + REC[2], e_]), bc_type=((1, np.array([-.7, .9, 0.])), (1, np.zeros(3))))(np.clip(t, TR, TE)); new = np.where((t <= tn)[:, None], sp, np.where((t <= TR + 1e-6)[:, None], dS, out)); e1 = (ss(TE - .2, TE, t))[:, None]; new = new * (1 - e1) + e_ * e1; tgt = .5 * tgt + .5 * new if it < 11 else new
    R[:, HR] = slerpR(Hr, np.repeat(S0[HR][None], n, 0), ends[:, 0]); cu = keys(t, [(0, EASE.ravel()), (.17, OPEN.ravel()), (tq + .02, HOOK.ravel()), (TR, HOOK.ravel()), (TR + .075, OPEN.ravel()), (TR + .3, EASE.ravel()), (TE, EASE.ravel())]).reshape(n, 5, 3); fingers(R, 'R', cu)
    p2 = fk(R, root); hs = p2[:, HR] + ein(R[:, HR], SP); print('string to fingers mm while drawn', (np.linalg.norm(hs - S, axis=1)[on] * 1000).round(1).tolist(), '| hand to the quiver arrow mm', round(float(np.linalg.norm(hs - quiv, axis=1)[kq] * 1000), 1), '| elbow over shoulder at the draw', round(float(p2[fr, ix['B_R_Forearm'], 2] - p2[fr, ix['B_R_UpperArm'], 2]), 3))
    # arrow: nock in the hand; its direction by the smoothest way that stays clear of him, from the quiver's axis to the bow
    Bh = R[:, HL] @ bow_in_hand; Gh = p2[:, HL] + ein(R[:, HL], bow_off); rest = Gh + ein(Bh, np.array([ARX, 0, NZ + .001])); dn = unit(rest - S); k0, k1 = kq + 1, kn; fs = np.arange(k0, k1 + 1); qd = ein(QM, -QAX); grow = keys(t, [(0, .50), (k0 / 30, .50), (k0 / 30 + .08, .72), (tn - .04, 1.0), (TE, 1.0)])
    path = arrow_way(R, p2, np.where((t >= tn - 1e-6)[:, None], S, hs), Bh, Gh, dn, qd, k0, k1, grow)
    dr = dn.copy(); dr[fs] = path; vis = (t >= k0 / 30 - 1e-6) & (t <= TR + 1e-6); nk = np.where((t >= tn - 1e-6)[:, None], S, hs); nk[t > TR] = S[fr]; dr[t > TR] = dn[fr]; dr[t < k0 / 30] = qd[k0]; nk[t < k0 / 30] = hs[k0]
    e = B[:, :, 2]; yy = unit(e - (e * dr).sum(1)[:, None] * dr); AR = np.stack([np.cross(yy, dr), yy, dr], -1); sc = np.where(vis, grow, 0.0); org = nk + dr * (.386 * np.maximum(grow, .01))[:, None]
    return R, root, np.where(on[:, None], S, np.nan), (AR, org, sc)
VIA0, VIA1 = (.18, (-.269, -.129, .053)), (.42, (-.155, -.093, .161))      # the hand's way: time, place from the drawing shoulder in the chest's axes (outwards, front, up)
ARX = .0178                                              # the arrow lies on this side of the bow
DRAW = .551                                              # string to grip at the full draw
LIFT = .11                                               # the arrow comes this far straight out of the quiver before the hand swings forward
REC = np.array([[-.150, .080, .006], [-.30, .08, -.12], [-.05, -.05, .05]])        # the string hand after the release: back past the jaw, out, down
TW = 0.35                                                # the bow turns this much (radians) about its limbs while it sinks after the shot, so that the string clears the forearm
ANCHOR = np.array([-.060, -.152, 1.394]); q_ = V[isp('Arrows')]; QAX = unit(np.array([-.150, .146, 1.445]) - np.array([.110, .113, .945])); q_ = q_[q_ @ QAX > (q_ @ QAX).max() - .012]; q_ = q_[np.linalg.norm(q_ - q_[(q_ @ QAX).argmax()], axis=1) < .014]; SHAFT = q_.mean(0); print('arrow he takes', SHAFT.round(3))
t, R, root, foot, frot, act = attack(); legs_to(R, root, foot, frot); R, root, nock, arrow = shot(t, R, root); shoulder_on(R, root, 'R', FORW * bump(t, .48, .62, .65, .78)); put('Attack', R, root, nock=nock, arrow=arrow, plate=np.outer(bump(t, .19, .275, .32, .40), [0, -.010, .016]))
def planted(R, root):                                      # feet stay where they stand; the legs follow the hips
    n = len(R); legs_to(R, root, {s: np.repeat(FT[s][None], n, 0) for s in 'LR'}, {s: np.repeat(FR[s][None], n, 0) for s in 'LR'})
def added(src, T, gain, warp=None, mir=True):
    """The donor's movement from its first frame, laid over our standing pose. gain: share per joint group."""
    c = load(src, mir); n = round(T * 30) + 1; t = np.linspace(0, T, n); q, rt = sample(c, keys(t, warp, .5) if warp else t / T * c['t'][-1]); out = np.zeros_like(q); e = 1 - ss(T - .22, T, t)
    for i, nm in enumerate(NM): k = next((v for a_, v in gain.items() if a_ in nm), 0); D = Ro.from_matrix(np.einsum('nij,kj->nik', q[:, i], q[0, i])).as_rotvec() * (k * e)[:, None]; out[:, i] = rv(D) @ S0[i]
    for s in 'LR': h = ix[f'B_{s}_Hand']; out[:, h] = out[:, par[h]] @ S0[par[h]].T @ S0[h]; [out.__setitem__((slice(None), i), out[:, par[i]] @ S0[par[i]].T @ S0[i]) for i in KIDS[h]]
    return out, s0 + (rt - rt[0]) * (e * gain.get('root', 0))[:, None], t
def bow_arm(R, root, B, G): p = fk(R, root); el = p[:, ix['B_L_Forearm']] - .5 * (p[:, ix['B_L_UpperArm']] + p[:, HL]); left_to(R, p, B, G, steady(p[:, HL] - p[:, ix['B_L_UpperArm']], el, .8)); fingers(R, 'L', GRIP[None])
# hit: thrown back by the blow, the free arm flies up, the bow arm swings out, the feet hold
R, root, t = added('c_w1', .6, {'Spine': .85, 'Neck': .8, 'Head': .7, 'Clavicle': .6, 'UpperArm': .55, 'Forearm': .5, 'Pelvis': .6, 'root': .6}, [(0, 0), (.10, .18), (.20, .32), (.34, .50), (.6, .8)]); planted(R, root); p = fk(R, root); k = np.sin(math.pi * np.clip(t / .6, 0, 1)) * ss(0, .12, t) * (1 - ss(.42, .6, t)); B = carryR(len(t), pitch=PITCH + 10 * k, yaw=YAW + 14 * k, lean=LEAN) @ Ro.from_rotvec(np.outer(.25 * np.minimum(1, k * 1.6), Z)).as_matrix(); G = p[:, HL] + ein(B @ bow_in_hand.T, bow_off); G = CL['Standing|p'][0, BO] + (G - G[0]) * .8 + np.outer(k, [.05, -.02, .03]); bow_arm(R, root, B, G); put('Hit', R, root)
# fidget: he brings the bow up across his body, plucks the string, listens, and lowers it (the sprite's idle)
def fidget(T=2.8, zq=.225, tp=(.62, 1.05, 1.28)):
    n = round(T * 30) + 1; t = np.linspace(0, T, n); R = np.repeat(S0[None], n, 0); root = np.repeat(s0[None], n, 0); u = ss(.05, .72, t) * (1 - ss(1.85, 2.65, t)); br = np.sin(2 * math.pi * t / T); root[:, 2] -= .010 * u; root[:, 0] -= .012 * u; turn(R, 'B_Pelvis', rv(np.outer(-.05 * u, Z))); turn(R, 'B_Spine', rv(np.outer(.07 * u, X))); turn(R, 'B_Spine1', rv(np.outer(-.10 * u, Z) + np.outer(.05 * u - .01 * br, X)))
    dip = ss(.10, .60, t) * (1 - ss(1.55, 2.2, t)); turn(R, 'B_Neck', rv(np.outer(.14 * dip, X) + np.outer(.05 * dip, Z))); turn(R, 'B_Head', rv(np.outer(.16 * dip, X) + np.outer(.08 * dip, Z))); planted(R, root); p = fk(R, root)
    z = unit(np.array([*FZ, .50])); y = np.array([FY[0], FY[1], 1.]); y = unit(y - (y @ z) * z); B1 = np.stack([np.cross(y, z), y, z], -1); wb = ss(.08, .60, t) * (1 - ss(1.80, 2.62, t)); B = slerpR(np.repeat(CL['Standing|R'][0, BO][None], n, 0), np.repeat(B1[None], n, 0), wb); g0 = CL['Standing|p'][0, BO]; G = g0 + np.outer(wb, np.array(FG) - g0) + np.outer(np.sin(math.pi * wb), [.02, -.05, 0]); bow_arm(R, root, B, G)
    t0, t1, t2 = tp; pull = ss(t0 + .08, t1, t) * (t < t1 + .12) * .055; ring_ = np.where(t >= t1 + .12, .010 * np.exp(-np.maximum(t - t1 - .12, 0) / .10) * np.cos((t - t1 - .12) * 2 * math.pi * 7.5), 0); off = np.where(t < t1 + .12, pull, ring_); hold = (t >= t0) & (t <= t1 + .12); S = G + ein(B, np.c_[np.zeros(n), BRC + off, np.full(n, zq)]); e_ = CL['Standing|p'][0, HR]; tgt = np.repeat(e_[None], n, 0); wS = ss(.12, t0 - .02, t) * (1 - ss(t1 + .20, t1 + .62, t)); k0, k1 = round(t0 * 30), int((t1 + .12) * 30); fwd = -B[:, :, 1]
    for it in range(10):
        two(R, p, 'R', 'arm', tgt, np.tile([-.75, .35, -.45], (n, 1))); fo = -R[:, ix['B_R_Forearm']][:, :, 0]; Fh = unit(fo * .8 + fwd * .1); A_ = unit(B[:, :, 2] - (B[:, :, 2] * Fh).sum(1)[:, None] * Fh); HS = np.stack([-Fh, A_, np.cross(-Fh, A_)], -1); st = R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ BR[HR]; Hr = slerpR(st, HS, wS * .85); dS = S - ein(Hr, SP); a_ = t[k0]; b_ = t[k1]
        pr = CubicSpline([0, .22, a_ - .10, a_], np.array([e_, e_ + [-.05, -.10, .10], dS[k0] + [-.03, .05, -.05], dS[k0]]), bc_type=((1, np.zeros(3)), (1, np.zeros(3))))(np.clip(t, 0, a_)); po = CubicSpline([b_, b_ + .10, b_ + .32, T - .35, T], np.array([dS[k1], dS[k1] + FP[:3], dS[k1] + FP[3:], e_ + [-.04, -.05, .05], e_]), bc_type=((1, np.array([-.3, .3, 0])), (1, np.zeros(3))))(np.clip(t, b_, T)); new = np.where((t < a_)[:, None], pr, np.where((t <= b_)[:, None], dS, po)); tgt = .5 * tgt + .5 * new if it < 8 else new
    en = np.maximum(1 - ss(0, .2, t), ss(T - .3, T, t)); R[:, HR] = slerpR(Hr, np.repeat(S0[HR][None], n, 0), en); HK = HOOK.copy(); HK[3:] = [[34, 60, 35], [40, 62, 35]]; cu = keys(t, [(0, EASE.ravel()), (t0 - .06, EASE.ravel()), (t0 + .06, HK.ravel()), (b_, HK.ravel()), (b_ + .07, OPEN.ravel()), (b_ + .45, EASE.ravel()), (T, EASE.ravel())]).reshape(n, 5, 3); fingers(R, 'R', cu); en2 = np.maximum(1 - ss(0, .15, t), ss(T - .15, T, t))
    on = hold | (np.abs(off) > .0008); p2 = fk(R, root); print('fidget: string to fingers mm', round(float(np.linalg.norm(p2[:, HR] + ein(R[:, HR], SP) - S, axis=1)[hold].max() * 1000), 1)); put('Fidget', R, root, True, nock=np.where(on[:, None], S, np.nan))
FZ, FY, FG, FP = (-.690, -.738), (-.239, .349), (.200, -.297, .911), np.array([-.041, .050, -.029, -.130, .046, -.021])      # from tune_fidget.py
fidget()
# death: the blow throws him back, he lands on seat, back and arms; the bow stays in his fist, the quiver gives way to his left side
def death(T=1.2):
    c = load('c_d2', True); n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t); w = 1 - ss(0, .24, t); fingers(R, 'R', EASE[None]); fingers(R, 'L', GRIP[None])
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], n, 0), w)
    root = root * (1 - w[:, None]) + s0 * w[:, None]; root[:, :2] += (s0 - root[0])[:2]; fall = ss(.42, .80, t); turn(R, 'B_Spine', rv(np.outer(ROLLD * fall, Y))); turn(R, 'B_Neck', rv(np.outer(-ROLLD * .6 * fall, Y)))
    for s in 'LR': h = ix[f'B_{s}_Hand']; R[:, h] = R[:, par[h]] @ BR[par[h]].T @ BR[h]
    fingers(R, 'R', keys(t, [(0, EASE.ravel()), (.35, OPEN.ravel()), (.8, OPEN.ravel()), (T, (EASE * .8).ravel())]).reshape(n, 5, 3)); q = np.repeat(CL['Standing|R'][0, HL][None], n, 0); p = fk(R, root)
    # the bow hand: from the carry to flat beside him, string lifted off the forearm
    fo = -R[:, ix['B_L_Forearm']][:, :, 0]; y = unit(-fo[-1] * [1, 1, 0]); z = np.cross(Z, y) * -1; z = z if z[1] > 0 else -z; Bf = np.stack([np.cross(y, z), y, z], -1) @ rv([0, 0, TILTD]); Hf = Bf @ bow_in_hand.T; free = R[:, HL].copy(); R[:, HL] = slerpR(slerpR(free, q, 1 - ss(.02, .26, t)), np.repeat(Hf[None], n, 0), ss(.34, .84, t)); fingers(R, 'L', GRIP[None])
    # he comes to rest with the free arm on the ground and one knee up, as in the sprite
    def rest_():
        p = fk(R, root); lie = ss(.66, 1.0, t)[:, None]; e = p[:, ix['B_R_Forearm']] - .5 * (p[:, ix['B_R_UpperArm']] + p[:, HR]); sh = p[-1, ix['B_R_UpperArm']]; g_ = np.array([sh[0] - .40, sh[1] + .02, .052]); H_ = R[:, HR].copy(); two(R, p, 'R', 'arm', p[:, HR] * (1 - lie) + g_ * lie, unit(e) * (1 - lie) + np.array([-.1, .55, -.35]) * lie); fo_ = R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ BR[HR]; R[:, HR] = slerpR(H_, fo_, lie[:, 0])
        kn = p[:, ix['B_L_Calf']] - .5 * (p[:, ix['B_L_Thigh']] + p[:, ix['B_L_Foot']]); F_ = rv(Z * math.radians(12)) @ BR[ix['B_L_Foot']]; g_ = np.array([p[-1, 0, 0] + .17, p[-1, 0, 1] - .50, Bp[ix['B_L_Foot'], 2] + .002]); two(R, p, 'L', 'leg', p[:, ix['B_L_Foot']] * (1 - lie) + g_ * lie, unit(kn) * (1 - lie) + np.array([.12, -.2, 1]) * lie); T_ = R[:, ix['B_L_Toe0']].copy(); f0 = R[:, ix['B_L_Foot']].copy(); R[:, ix['B_L_Foot']] = slerpR(f0, np.repeat(F_[None], n, 0), lie[:, 0]); R[:, ix['B_L_Toe0']] = R[:, ix['B_L_Foot']] @ np.einsum('nji,njk->nik', f0, T_)
    k = ss(.40, .85, t); core = isp('Tunic', 'Thighs', 'Helmet', 'Coif', 'Boot.R', 'Sole.R', 'Belt', 'Gorget'); every = ~isp('String', 'Quiver', 'Arrows', 'Fletching'); low = lambda sel: skin(R, fk(R, root), sel)[..., 2].min(1); lie = ss(.66, 1.0, t)
    root[:, 2] -= gaussian_filter1d(np.where(t < .7, low(every), low(core)), 1.0, mode='nearest')
    for _ in range(4): h = low(isp('Helmet', 'Coif')) - .012; a_ = np.clip(h / .22, -.2, .075) * lie; turn(R, 'B_Neck', rv(np.outer(-a_ * .5, X))); turn(R, 'B_Head', rv(np.outer(-a_ * .5, X)))      # the head sinks back to the ground
    rest_(); root[:, 2] += gaussian_filter1d(np.maximum(0, .002 - low(core)), .8); root[:, 2] += np.maximum(0, .001 - low(core))
    def drop(s, z_of, both):                               # an arm sinks until it lies on the ground, and never goes into it
        for _ in range(5): p = fk(R, root); h = z_of() - .004; d = np.where(h < 0, h, h * both); H_ = R[:, ix[f'B_{s}_Hand']].copy(); el = p[:, ix[f'B_{s}_Forearm']] - .5 * (p[:, ix[f'B_{s}_UpperArm']] + p[:, ix[f'B_{s}_Hand']]); two(R, p, s, 'arm', p[:, ix[f'B_{s}_Hand']] - np.outer(d, Z), el); R[:, ix[f'B_{s}_Hand']] = H_
    bw = np.load(P / 'work/bow.npz')['v']; setf = lambda: (fingers(R, 'L', GRIP[None]), fingers(R, 'R', keys(t, [(0, EASE.ravel()), (.35, OPEN.ravel()), (.8, OPEN.ravel()), (T, (EASE * .8).ravel())]).reshape(n, 5, 3)), rolls(R))
    R[:, HL] = slerpR(R[:, HL], np.repeat(Hf[None], n, 0), ss(.34, .84, t))
    def bowz(): setf(); p = fk(R, root); G = p[:, HL] + ein(R[:, HL], bow_off); return np.minimum(np.einsum('nij,vj->nvi', R[:, HL] @ bow_in_hand, bw)[..., 2].min(1) + G[:, 2], low(isp('Hand.L', 'Mail.L')))
    def handz(): setf(); return low(isp('Hand.R', 'Mail.R', 'Cuff.R'))
    o_ = ein(fr_(R, S1), unit(np.array([-.6, -1., 0]))); d_ = -R[:, ix['B_R_UpperArm']][:, :, 0]; turn(R, 'B_R_UpperArm', rv(unit(np.cross(d_, o_)) * (AWAY * bump(t, .46, .72, .86, 1.06))[:, None])); drop('R', handz, lie); drop('L', bowz, ss(.70, .90, t)); setf(); print('lowest by part at the end', {k: round(float(skin(R[-1:], fk(R, root)[-1:], isp(k))[..., 2].min() * 1000)) for k in PARTS if k not in ('String',)}); print('death: bow lowest mm', (bowz() * 1000).round().astype(int).tolist()); 
    # the quiver gives way to his left side and lies level on the ground beside and under him
    qv = ix['B_Quiver']; p = fk(R, root); QM = fr_(R, S1); qR = QM @ rv(np.outer(k, QROT)); ax_ = ein(qR, QAX); fl = unit(ax_ * [1, 1, 0]); m_ = np.array([Ro.from_matrix(minrot(a, b)).as_rotvec() for a, b in zip(ax_, fl)]); qR = rv(m_ * lie[:, None]) @ qR; qp = p[:, S1] + ein(QM, Bp[qv] - Bp[S1]) + ein(QM, np.outer(k, QSH) + np.outer(bump(t, .62, .74, .80, .88), [.022, .012, 0]) + np.outer(bump(t, .80, .90, .95, 1.06), [-.012, 0, 0])); sel = isp('Quiver', 'Arrows', 'Fletching'); z_ = (np.einsum('nij,vj->nvi', qR, V[sel] - Bp[qv])[..., 2]).min(1) + qp[:, 2]; qp[:, 2] -= np.where(z_ < 0, z_, z_ * lie)
    put('Death', R, root, quiver=(qR @ BR[qv], qp), plate=np.outer(bump(t, .54, .65, .72, .84), [0, -.024, 0]) + np.outer(bump(t, .74, .87, .97, 1.08), [.010, 0, 0])); p = CL['Death|p']; print('head', p[-1, HD].round(2), 'pelvis', p[-1, 0].round(2), 'chest', p[-1, S1].round(2), 'hands', p[-1, HL].round(2), p[-1, HR].round(2)); qz = skin(CL['Death|R'], p, isp('Quiver', 'Arrows', 'Fletching'))[..., 2]; print('quiver lowest mm', (qz.min(1) * 1000).round().astype(int).tolist())
ROLLD, TILTD, QROT, QSH = .10, .30, np.array([0, .35, 0]), np.array([-.13, 0, 0])
death(); n = 31
for a_ in ('|R', '|p', '|s'): CL['Dead' + a_] = np.repeat(CL['Death' + a_][-1:], n, 0); OUT_['Dead' + a_] = np.repeat(OUT_['Death' + a_][-1:], n, 0)
exec(open(P / 'scripts/clips_end.py').read())
