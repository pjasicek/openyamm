"""m214 left bow solver. Adapted from the m154 archer in working axes."""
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
PITCH, YAW, LEAN, ROLL = 27, -14, -6, .42                  # the sprite's carry: level at the hip, front tip up and inwards, string on top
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
def shoulder_on(R, root, s, k):                            # the shoulder comes forward by k radians (n) of the collar bone; the hand stays where it is
    h_ = ix[f'B_{s}_Hand']; keep = {i: R[:, i].copy() for i in [h_] + KIDS[h_]}; p = fk(R, root); h = p[:, h_].copy(); el = p[:, ix[f'B_{s}_Forearm']] - .5 * (p[:, ix[f'B_{s}_UpperArm']] + h); turn(R, f'B_{s}_Clavicle', rv(ein(fr_(R, S1), Z) * (k * (1 if s == 'R' else -1))[:, None])); two(R, fk(R, root), s, 'arm', h, el)
    for i, q in keep.items(): R[:, i] = q
bump = lambda t, a, b, c, d: ss(a, b, t) * (1 - ss(c, d, t))
def put(name, R, root, loop=False, nock=None, arrow=None, plate=None):
    """nock: string point (n,3) or nan (string at rest). arrow: (R (n,3,3), p (n,3), scale (n))."""
    if name in ('Attack','Fidget','Hit','Death'):
        R[0]=S0
        root[0]=s0
        if name!='Death':
            R[-1]=S0
            root[-1]=s0
        if name=='Fidget':
            w=np.minimum(1,np.minimum(np.arange(len(R))/7,np.arange(len(R))[::-1]/11))
            hand=R[:,HR].copy()
            for s in 'LR':
                for bone in ('UpperArm','Forearm','Hand'):
                    j=ix[f'B_{s}_{bone}']
                    R[:,j]=slerpR(np.repeat(S0[j][None],len(R),0),R[:,j],ss(0,1,w))
            fingers(R,'L',GRIP[None])
            for i in KIDS[HR]:
                R[:,i]=R[:,HR]@hand.transpose(0,2,1)@R[:,i]

    R[:, BO] = R[:, HL] @ bow_in_hand; [R.__setitem__((slice(None), ix[k]), R[:, BO]) for k in ('BowTop', 'BowBottom', 'BowNock')]; ro = rolls(R); qv = ix['B_Quiver']; R[:, qv] = R[:, S1] @ BR[S1].T @ BR[qv]; p = fk(R, root); n = len(R)
    if nock is not None: k = ~np.isnan(nock[:, 0]); p[k, ix['BowNock']] = nock[k]
    # Move both tip ties with the string, conserving the two free lengths.
    pull=np.einsum('nji,nj->ni',R[:,BO],p[:,ix['BowNock']]-p[:,BO])
    dy=np.maximum(0,pull[:,1]-BRC)
    tip=.35*dy
    for sn,j in [(1,'BowTop'),(-1,'BowBottom')]:
        dz=sn*TIE-NZ
        u=np.sqrt(np.maximum(.001,dz*dz-(dy-tip)**2-pull[:,0]**2))
        p[:,ix[j]]=p[:,BO]+ein(R[:,BO],np.c_[np.zeros(n),BRC+tip,pull[:,2]+sn*u])
    sc = np.zeros(n); A, q = R[:, BO] @ (BR[BO].T @ BR[ix['Arrow']]), p[:, BO] + ein(R[:, BO], np.array([.0155, -.1, NZ]))
    if arrow is not None: A, q, sc = arrow
    for k in ('Arrow', 'Socket_Arrow_Release'): R[:, ix[k]] = A; p[:, ix[k]] = q
    if loop: R[-1], p[-1] = R[0], p[0]
    CL[name + '|R'], CL[name + '|p'], CL[name + '|s'] = R, p, sc; a, b = real(R, p); OUT_[name + '|R'], OUT_[name + '|p'], OUT_[name + '|s'] = a, b, sc
    z = skin(R, p, ~isp('Arrow.', 'Bow', 'String'))[..., 2]; js = ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; ang = [int(np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).as_rotvec(), axis=1)).max()) for x in ('B_R_Hand', 'B_L_Hand', 'Bow')]
    INFO[name] = {'s': round((n - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis chest head draw bow': st.max(0).round().astype(int).tolist(), 'max turn deg/frame draw bow Bow': ang, 'wrist bend draw bow': (int(bend(R, 'R').max()), int(bend(R, 'L').max())), 'rolls': ro}
def hang(R, w=1.0, out=0.0, bent=0.0, amp=1.0):
    """The free arm hangs a little out from the pocket, elbow soft: its mean pose is ours, the donor gives the swing."""
    n = len(R); d = {'UpperArm': unit([-.26 - out, .10, -.92]), 'Forearm': unit([-.10 - out + .12 * bent, -.42 - .75 * bent, -.89 + .55 * bent])}; qs = fr_(R, S1); base = Ro.from_matrix(qs[:-1] if n > 2 else qs).mean().as_matrix()
    for x in ('UpperArm', 'Forearm'):
        i = ix[f'B_R_{x}']; a = R[:, i]; m_ = Ro.from_matrix(a[:-1] if n > 2 else a).mean().as_matrix(); aim = base @ minrot(-BR[i][:, 0], base.T @ d[x]) @ BR[i]; D = a @ m_.T; D = rv(Ro.from_matrix(D).as_rotvec() * amp); R[:, i] = slerpR(a, D @ aim, np.full(n, w))
    R[:, HR] = R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ rv([0, 0, 0]) @ BR[HR]
OUT_X, FWD = .139, .069                                    # grip hand from its shoulder: outwards, forwards
def carry(R, root, swing=0.0, **kw):
    """Bow arm in stand and gaits: the hand's path = our place at the hip plus a share of the donor's swing."""
    p = fk(R, root); n = len(R); rel = p[:, HL] - p[:, ix['B_L_UpperArm']]; m = rel[:-1].mean(0); d = (rel - m) * swing * [.5, 1, 1]; rel = np.array([OUT_X, -FWD, 0]) + d; L = (UL + FL) * .955; rel[:, 2] = -np.sqrt(np.maximum(L ** 2 - rel[:, 0] ** 2 - rel[:, 1] ** 2, .12)); B = carryR(n, **kw); H = B @ bow_in_hand.T; two(R, p, 'L', 'arm', p[:, ix['B_L_UpperArm']] + rel, np.tile([.55, .85, 0], (n, 1))); R[:, HL] = H; fingers(R, 'L', GRIP[None]); return R
def legs_to(R, root, foot, frot, tw=.5):
    p = fk(R, root)
    for s in 'LR':
        toe = ein(frot[s] @ BR[ix[f'B_{s}_Foot']].T, Bp[ix[f'B_{s}_Toe0']] - Bp[ix[f'B_{s}_Foot']]);
        a,b=ix[f'B_{s}_Thigh'],ix[f'B_{s}_Calf']
        goal=unit(toe*[1,1,0])
        across=np.cross(goal,Z)
        ang=np.zeros(len(R))
        for _ in range(5):
            pole=goal*np.cos(ang[:,None])+across*np.sin(ang[:,None])
            two(R,p,s,'leg',foot[s],pole)
            knee=p[:,a]+ein(R[:,a],loc[b])
            err=np.sum((knee-foot[s])*across,axis=1)
            ang=np.clip(ang-err/.13,-.98,.98)
        R[:, ix[f'B_{s}_Foot']] = frot[s]; R[:, ix[f'B_{s}_Toe0']] = frot[s] @ BR[ix[f'B_{s}_Foot']].T @ BR[ix[f'B_{s}_Toe0']]
# --- standing: the donor's body, soft knee at hip width
DROP = -.0055
def stand():
    c = load('w_stand', True); T = 2.4; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, t / T * c['t'][-1]); R[:] = np.repeat(Ro.from_matrix(R[:-1].transpose(1, 0, 2, 3).reshape(-1, 3, 3)).as_matrix().reshape(NJ, n - 1, 3, 3)[:, :1].transpose(1, 0, 2, 3), n, 0); root = np.repeat(root[:1], n, 0); root[:, :2] = 0
    br = np.sin(2 * math.pi * t / T); turn(R, 'B_Pelvis', np.repeat(rv(X * math.radians(3))[None], n, 0)); turn(R, 'B_Spine1', rv(np.outer(-.012 * br, X))); turn(R, 'B_Neck', rv(np.outer(.010 * br, X))); root = floor(R, root, 'feet', 0); p = fk(R, root); foot, frot = {}, {}
    f = ein(fr_(R, HD), -Y); turn(R, 'B_Neck', np.array([minrot(a, unit(a * [.15, 1, 0] + [0, 0, -.03])) for a in f]))      # she looks ahead, level
    for s, (x, y, a) in {'L': (.092, .021, 12), 'R': (-.092, -.020, -9)}.items():
        foot[s] = np.tile([x, y, Bp[ix[f'B_{s}_Foot'], 2]], (n, 1)); frot[s] = np.repeat((rv(Z * math.radians(a) - 0 * Z) @ rv(Z * -math.atan2(*(Bp[ix[f'B_{s}_Toe0']] - Bp[ix[f'B_{s}_Foot']])[:2] * [1, -1])) @ BR[ix[f'B_{s}_Foot']])[None], n, 0)
    root[:, 2] = 0; h = Bp[0, 2] - DROP - .002 * (.5 - .5 * np.cos(2 * math.pi * t / T)); root[:, 2] = h; root[:, 0] += .006 * np.sin(2 * math.pi * t / T); legs_to(R, root, foot, frot); hang(R); fingers(R, 'R', EASE[None] + 3 * br[:, None, None]); carry(R, root); return R, root
R, root = stand(); root[-1] = root[0]; R[-1] = R[0]; put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); FT = {s: CL['Standing|p'][0, ix[f'B_{s}_Foot']].copy() for s in 'LR'}; FR = {s: S0[ix[f'B_{s}_Foot']].copy() for s in 'LR'}
print('stand: feet', {s: FT[s].round(3).tolist() for s in 'LR'}, 'grip', CL['Standing|p'][0, BO].round(3), 'free hand', CL['Standing|p'][0, HR].round(3))
# --- gaits
def even_feet(R, root, low=.022):
    """Both feet do the same half a cycle apart (each averaged with the other's mirror), and the ball of the planted foot runs back at one speed: no foot slides while the game moves her."""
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
    calm(R); hang(R, 1, .03 if bent else .075, bent, amp=arms); fingers(R, 'R', EASE[None]); carry(R, root, swing, **kw); root = floor(R, root, fl)
    if even: R, root = even_feet(R, root); root = floor(R, root, fl)
    if name=='Running':
        # The hand follows the opposite thigh. Use a constant 88 degree included angle.
        p=fk(R,root)
        thigh=p[:,ix['B_L_Calf'],1]-p[:,0,1]
        a=.57*(thigh-thigh.mean())/np.max(abs(thigh-thigh.mean()))+.64
        r=np.sqrt(UL**2+FL**2+2*UL*FL*np.cos(np.radians(92))-.108**2)
        wrist=p[:,ix['B_R_UpperArm']]+np.c_[np.full(n,-.108),-r*np.sin(a),-r*np.cos(a)]
        # Open the elbow on the backswing to clear the hanging feathers.
        pole_x=-.16-.19*(1-np.sin(a))
        two(R,p,'R','arm',wrist,np.c_[pole_x,np.cos(a),-np.sin(a)])
        R[:,HR]=R[:,ix['B_R_Forearm']]@BR[ix['B_R_Forearm']].T@BR[HR]
        fingers(R,'R',EASE[None]*1.6)
    R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
# GAITS
FORW, AWAY = .14, .44                                      # the drawing shoulder at .63 s of the attack; the free arm away from the quiver in the fall
gait('Walking', 'w_walk', swing=.35, pitch=24, arms=.8, even=True); gait('Running', 'w_run', T=.7, fl='low', swing=.28, legs_=.68, arms=.7, bent=.8, quiet=.5, even=True, pitch=20)
# --- the shot: the drawing foot steps back out of the stand, the body turns side on, hand to the quiver, arrow on the string, draw, release, and back
TILT = math.radians(18.4)                                  # the string hand leans, knuckles outwards, as archers do; it saves the forearm that much roll
OPENING = math.radians(20.4)                               # chest turned from the donor's side-on stance towards the target, so that the string clears the sleeve
TR, TQ, TN, TE = 1.10, 10 / 30, 21 / 30, 53 / 30                # release, hand at the quiver, arrow on the string, end
BACK, PIV, WINR = (-.169, .278), -8, ((.02, .27), (TR + .24, TR + .52))      # where the drawing foot goes, how the bow foot turns, when it steps
def attack(T=TE, tr=TR):
    a, b = load('m_draw'), load('m_rec'); n = round(T * 30) + 1; t = np.arange(n) / 30; ta = a['t'][-1]
    src = keys(t, [(0, 0), (.24, .38), (.34, .47), (TN, .62), (tr - .10, 1.0), (tr, ta + .17), (tr + .14, ta + .27), (tr + .34, ta + .45), (T, ta + .70)], 1.0); Ra, ra = sample(a, src); Rb, rb = sample(b, src - ta); k = src > ta; Ra[k] = Rb[k]; ra[k] = rb[k]; R, root = Ra, ra
    w = 1 - ss(0, .28, t) * (1 - ss(tr + .18, T - .02, t)); R, root = blend(R, root, w); foot, frot = {}, {}
    (a0, a1), (b0, b1) = WINR; u = ss(a0, a1, t) - ss(b0, b1, t); lift = sum(np.sin(math.pi * np.clip((t - x) / (y - x), 0, 1)) ** 2 for x, y in WINR) * .06; ST = np.array([*BACK, FT['R'][2]]); foot['R'] = FT['R'] + np.outer(u, ST - FT['R']) + np.outer(lift, Z); frot['R'] = rv(np.outer(-lift * 3.0, X)) @ rv(np.outer(math.radians(-48) * u, Z)) @ FR['R']
    foot['L'] = np.repeat(FT['L'][None], n, 0); frot['L'] = np.repeat(FR['L'][None], n, 0); v = ss(.10, .36, t) - ss(tr + .20, tr + .46, t); q = rv(np.outer(math.radians(PIV) * v, Z)); ball = np.array([*CL['Standing|p'][0, ix['B_L_Toe0']][:2], 0]); foot['L'] = ball + ein(q, foot['L'] - ball); frot['L'] = q @ frot['L']       # she turns on the ball of the bow foot
    mid = .54 * foot['L'] + .46 * foot['R']; act = ss(.0, .40, t) - ss(tr + .18, tr + .54, t); root[:, :2] = s0[:2] + (gaussian_filter1d(mid, 2.0, axis=0, mode='nearest') - mid[0])[:, :2] + np.outer(act * ss(TN - .05, tr - .06, t), [0, .02]); root[:, 2] = s0[2] - act * .023
    turn(R, 'B_Pelvis', rv(np.outer(OPENING * act, Z))); p = fk(R, root); f = round(tr * 30); sh = p[f, ix['B_L_UpperArm']] - p[f, ix['B_R_UpperArm']]; print('shoulder line at the release, degrees from the shot', round(math.degrees(math.atan2(sh[0], -sh[1])), 1), 'chest up', R[f, S1][:, 0].round(2), 'over the feet', (p[f, 0, :2] - mid[f, :2]).round(3))
    return t, R, root, foot, frot, act
def shot(t, R, root, tq=TQ, tn=TN, D=None):
    """Solves both arms: the bow from carry to aim, the arrow out of the quiver, nock, draw to the jaw, release."""
    D = D or DRAW; n = len(t); up = np.tile(Z, (n, 1)); fr = round(TR * 30); kq = round(tq * 30); kn = round(tn * 30)
    w = ss(.10, tn, t) * (1 - ss(TR + .2, TE - .08, t)); f = ein(fr_(R, HD), -Y); q = np.array([Ro.from_matrix(minrot(a, b)).as_rotvec() for a, b in zip(f, np.tile([0, -1, .0], (n, 1)))]) * w[:, None]; turn(R, 'B_Neck', rv(q * .4)); turn(R, 'B_Head', rv(q * .6))      # she looks at the target from the nocking on
    u = ein(fr_(R, HD), X); roll = np.arcsin(np.clip(u[:, 2], -1, 1)); turn(R, 'B_Head', rv(np.outer(roll * w * .9, Y)))
    turn(R,'B_Neck',rv(np.outer(.27*bump(t,.07,.224,.267,.39),Y)))
    p = fk(R, root); dL, dR = p[:, HL].copy(), p[:, HR].copy(); el = lambda s, h: p[:, ix[f'B_{s}_Forearm']] - .5 * (p[:, ix[f'B_{s}_UpperArm']] + h); pL, pR = el('L', dL), el('R', dR)
    dL += np.outer(np.sin(math.pi * np.clip((t - TR - .02) / (TE - TR - .06), 0, 1)), [.07, -.05, .05]); dL += np.outer(np.sin(math.pi * np.clip((t - .05) / (tn - .10), 0, 1)), [.03, -.03, 0])
    # bow: its axes go from the carry over a canted, lowered bow at the nocking to the upright aim
    pit, cant = keys(t, [(0, -20), (tn, -22), (tn + .12, -3), (TR - .08, 0), (TE, 0)]), keys(t, [(0, 40), (tn - .06, 27), (tn + .07, 8), (TR - .07, 6), (TE, 6)]); aim = np.stack([np.zeros(n), -np.cos(np.radians(pit)), np.sin(np.radians(pit))], 1); B1 = bowR(aim, up, -np.radians(cant)); wB = ss(.10, tn - .04, t) * (1 - ss(TR + .06, TR + .44, t)); B = slerpR(carryR(n), B1, wB)
    pL = steady(dL - p[:, ix['B_L_UpperArm']], pL)
    for it in range(4):                                    # the bow gives way where the wrist would bend more than 26 degrees
        q_ = R.copy(); left_to(q_, p, B, dL + ein(B @ bow_in_hand.T, bow_off), pL); Hs = q_[:, ix['B_L_Forearm']] @ BR[ix['B_L_Forearm']].T @ BR[HL]; wd = bend(q_, 'L'); k_ = gaussian_filter1d(np.minimum(1, 26 / np.maximum(wd, 1)), 1.5, mode='nearest'); k_ = np.where((t > TR - .13) & (t < TR + .1), 1, k_); B = slerpR(Hs, q_[:, HL], k_) @ bow_in_hand
    B = B @ Ro.from_rotvec(np.outer(.30*bump(t,TR,TR+.14,TR+.18,TR+.38),X)).as_matrix()
    B = B @ Ro.from_rotvec(np.outer(TW * np.sin(math.pi * np.clip((t - TR - .12) / (TE - TR - .14), 0, 1)) ** .7, Z)).as_matrix()
    aim = -B[:, :, 1]; H = B @ bow_in_hand.T; G = dL + ein(H, bow_off); anc = p[:, HD] + ein(fr_(R, HD), ANCHOR - Bp[HD]); GF = anc - ein(B, np.array([ARX, D, NZ+.001])); wF = (ss(tn - .04, TR - .10, t) * (1 - ss(TR + .10, TR + .36, t)))[:, None]; G = G * (1 - wF) + GF * wF
    wg = (ss(TR + .02, TR + .16, t))[:, None]; G = G * (1 - wg) + gaussian_filter1d(G, 3.0, axis=0, mode='nearest') * wg      # the bow sinks in one line
    ends = (1 - ss(0, .16, t) * (1 - ss(TE - .2, TE, t)))[:, None]; G = G * (1 - ends) + CL['Standing|p'][0, BO] * ends; over = left_to(R, p, B, G, pL); print('bow arm short by mm at the draw', int(over[fr] * 1000)); fingers(R, 'L', GRIP[None])
    # Unwind the wrist after the shot as the grip descends.
    for _ in range(3):
        natural=R[:,ix['B_L_Forearm']]@BR[ix['B_L_Forearm']].T@BR[HL]
        B=slerpR(R[:,HL],natural,np.maximum(0,1-24/np.maximum(bend(R,'L'),1))*ss(1.13,1.21,t))@bow_in_hand
        left_to(R,p,B,G,pL)
    # Fingertip frames are world-space. Rebuild them after the final wrist change.
    fingers(R,'L',GRIP[None])
    ek = keys(t, [(0, (-.14, .99, -.1)), (.14, (-.87, .31, -.29)), (tq, (-.9, -.31, .06)), (tq + .09, (-.85, -.35, .0)), (tn, (-.9, .1, -.1))]); we = ss(tn - .1, tn + .06, t)[:, None]; pR = unit(ein(fr_(R, S1), unit(ek))) * (1 - we) + unit(pR) * we
    y = BRC + (D - BRC) * ss(tn + .05, TR - .05, t) * (1-ss(TR,TR+2/30,t)); S = G + ein(B, np.c_[ARX*ss(tn,TR-.12,t)*(1-ss(TR,TR+2/30,t)), y, NZ+.001*ss(tn,TR-.12,t)]); on = (t >= tn - 1e-6) & (t < TR + 2/30 - 1e-6)      # string: at rest y BRC, drawn D
    elbow_lock=bump(t,.80,1.0,1.14,1.37)[:,None]
    pR=unit(pR)*(1-elbow_lock)+np.array([-.56,.91,-.22])*elbow_lock
    low=ss(TR+.02,TR+.29,t)[:,None]
    pR=unit(pR)*(1-low)+np.array([-.48,.84,-.23])*low
    straight = lambda: R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ BR[HR]
    wS = ss(tq + .05, tn - .01, t) * (1 - ss(TR, TR + .30, t)); QM = fr_(R, S1); quiv = p[:, S1] + ein(QM, SHAFT - Bp[S1]); tgt = dR.copy()
    for it in range(16):                                   # drawing hand: straight behind the forearm, on the string in line with the arrow
        two(R, p, 'R', 'arm', tgt, steady(tgt - p[:, ix['B_R_UpperArm']], pR,2.7)); fo = -R[:, ix['B_R_Forearm']][:, :, 0]; Fh = unit(fo * .62 + unit(aim) * .38); A_ = unit(B[:, :, 2] - (B[:, :, 2] * Fh).sum(1)[:, None] * Fh); A_ = A_ * math.cos(TILT) + np.cross(Fh, A_) * -math.sin(TILT); HS = np.stack([-Fh, A_, np.cross(-Fh, A_)], -1); Hr = slerpR(straight(), HS, wS); c = ein(Hr, SP)
        dS = S - c; sh_ = p[:, ix['B_R_UpperArm']]; via = lambda x, v: sh_[round(x * 30)] + QM[round(x * 30)] @ (np.array(v) * ARM)
        ks = [(0, CL['Standing|p'][0, HR]), (VIA0[0], via(*VIA0)), (tq, (quiv - c)[kq]), (tq + 2 / 30, (quiv - c + LIFT * ein(QM, QAX))[kq + 2]), (VIA1[0], via(*VIA1)), (tn, dS[kn])]; sp = CubicSpline([k[0] for k in ks], np.array([k[1] for k in ks]), bc_type=((1, np.zeros(3)), (1, (dS[kn + 1] - dS[kn - 1]) * 15)))(np.clip(t, 0, tn))
        e_ = CL['Standing|p'][0, HR]; out = CubicSpline([TR, TR + .094, TR + .277, TE - .20, TE], np.array([dS[fr], dS[fr] + REC[0], dS[fr] + REC[1], e_ + REC[2], e_]), bc_type=((1, np.array([-.7, .9, 0.])), (1, np.zeros(3))))(np.clip(t, TR, TE)); new = np.where((t <= tn)[:, None], sp, np.where((t <= TR + 1e-6)[:, None], dS, out)); e1 = (ss(TE - .2, TE, t))[:, None]; new = new * (1 - e1) + e_ * e1; tgt = .5 * tgt + .5 * new if it < 11 else new
    for s in 'LR':
        for name in ['UpperArm','Forearm']:
            i=ix[f'B_{s}_{name}']
            R[:,i]=slerpR(R[:,i],np.repeat(S0[i][None],n,0),ends[:,0]**3)
    R[:, HR] = slerpR(Hr, np.repeat(S0[HR][None], n, 0), ends[:, 0]); cu = keys(t, [(0, EASE.ravel()), (.17, OPEN.ravel()), (tq + .02, HOOK.ravel()), (TR, HOOK.ravel()), (TR + .075, OPEN.ravel()), (TR + .36, OPEN.ravel()), (TE, EASE.ravel())]).reshape(n, 5, 3); fingers(R, 'R', cu)
    # Smooth the elbow's axial turn over the transfer to the string.
    a,b=ix['B_R_UpperArm'],ix['B_R_Forearm']
    p2=fk(R,root)
    axis=unit(p2[:,HR]-p2[:,a])
    from scipy.optimize import least_squares
    frames=np.arange(kq,kn+5)
    def transfer(x):
        return rv(axis[frames]*np.r_[0,x,0][:,None])
    def penalty(x):
        mat=transfer(x)
        A=mat@R[frames,a]
        D=Ro.from_matrix(A[1:]@A[:-1].transpose(0,2,1)).as_rotvec()
        spin=(D*A[1:,:,0]).sum(1)
        return np.r_[spin,.33*np.diff(D,axis=0).ravel(),.135*x,3*np.maximum(abs(spin)-.18,0)]
    opt=least_squares(penalty,np.zeros(len(frames)-2),max_nfev=12)
    M=transfer(opt.x)
    for j in (a,b): R[frames,j]=M@R[frames,j]
    # Swing the upper arm from its rest frame to the quiver, then fold the elbow.
    # Do this in FK so that the pole never changes side in the overhead reach.
    a,b=ix['B_R_UpperArm'],ix['B_R_Forearm']
    for j in (HR,b,a):
        j0=par[j]
        if j==a:
            A0,A1=S0[j],R[kq,j]
        else:
            A0,A1=S0[j0].T@S0[j],R[kq,j0].T@R[kq,j]
        x=np.linspace(0,1,kq+1)
        w=.55*x+.45*ss(0,1,x)
        R[:kq+1,j]=slerpR(np.repeat(A0[None],kq+1,0),np.repeat(A1[None],kq+1,0),w)
    # Spread the axial turn into the arm swing instead of winding the shoulder in place.
    base=R[:kq+1,a].copy()
    def reach(x):
        return rv(np.vstack([np.zeros(3),x.reshape(-1,3),np.zeros(3)]))@base
    def cost(x):
        U=reach(x)
        D=Ro.from_matrix(U[1:]@U[:-1].transpose(0,2,1)).as_rotvec()
        spin=(D*U[1:,:,0]).sum(1)
        return np.r_[np.diff(D,axis=0).ravel(),.05*x,.11*D.ravel(),14*np.maximum(abs(spin)-.166,0)]
    R[:kq+1,a]=reach(least_squares(cost,np.zeros(3*(kq-1)),max_nfev=75).x)
    reach_curve=R[:kq+1,a].copy()
    # Follow the bend arc through the wrist. Keep the elbow moving out as the palm turns.
    R[:kq+1,a]=rv(np.outer(.19*np.sin(math.pi*x),Y))@reach_curve
    R[:kq+1,b]=R[:kq+1,a]@R[:kq+1,b]
    R[:kq+1,HR]=R[:kq+1,b]@R[:kq+1,HR]
    fingers(R,'R',cu)
    p2 = fk(R, root); hs = p2[:, HR] + ein(R[:, HR], SP); print('string to fingers mm while drawn', (np.linalg.norm(hs - S, axis=1)[on&(t<=TR)] * 1000).round(1).tolist(), '| hand to the quiver arrow mm', round(float(np.linalg.norm(hs - quiv, axis=1)[kq] * 1000), 1), '| elbow before anchor adjustment', round(float(p2[fr, ix['B_R_Forearm'], 2] - p2[fr, ix['B_R_UpperArm'], 2]), 3))
    # arrow: nock in the hand; its direction by the smoothest way that stays clear of her, from the quiver's axis to the bow
    Bh = R[:, HL] @ bow_in_hand; Gh = p2[:, HL] + ein(R[:, HL], bow_off); rest = Gh + ein(Bh, np.array([ARX, 0, NZ + .001])); dn = unit(rest - S); k0, k1 = kq + 1, kn; fs = np.arange(k0, k1 + 1); qd = ein(QM, -QAX); grow = keys(t, [(0, .50), (k0 / 30, .50), (k0 / 30 + .08, .72), (tn - .04, 1.0), (TE, 1.0)])
    path = arrow_way(R, p2, np.where((t >= tn - 1e-6)[:, None], S, hs), Bh, Gh, dn, qd, k0, k1, grow, **(dict(m=260,sub=2) if 'draft' in sys.argv else {}))
    dr = dn.copy(); dr[fs] = path; vis = (t >= k0 / 30 - 1e-6) & (t <= TR + 1e-6); nk = np.where((t >= tn - 1e-6)[:, None], S, hs); nk[t > TR] = S[fr]; dr[t > TR] = dn[fr]; dr[t < k0 / 30] = qd[k0]; nk[t < k0 / 30] = hs[k0]
    e = B[:, :, 2]; yy = unit(e - (e * dr).sum(1)[:, None] * dr); AR = np.stack([np.cross(yy, dr), yy, dr], -1); sc = np.where(vis, grow, 0.0); org = nk + dr * (.386 * np.maximum(grow, .01))[:, None]
    # Take the fletching orientation from the nocked pose and carry it back along
    # the shaft path. Projecting the bow limb onto a nearly parallel shaft flips it.
    for i in range(k1-1,-1,-1):
        AR[i]=minrot(dr[i+1],dr[i])@AR[i+1]
    AR[fr+1:]=AR[fr]
    spin=Ro.from_matrix(AR[1:]@AR[:-1].transpose(0,2,1)).magnitude()
    assert np.degrees(spin.max()) < 40
    return R, root, np.where(on[:, None], S, np.nan), (AR, org, sc)
VIA0, VIA1 = (.18, (-.172, -.342, .015)), (.525, (-.202, -.173, .318))      # the hand's way: time, place from the drawing shoulder in the chest's axes (outwards, front, up)
ARX = .0178                                              # the arrow lies on the side of the bow
DRAW = .515                                              # string to grip at the full draw
LIFT = .11                                               # the arrow comes this far straight out of the quiver before the hand swings forward
REC = np.array([[-.098, .049, -.149], [-.137, .018, -.376], [-.045, -.064, .093]])        # the string hand after the release: back past the jaw, out, down
TW = 0.35                                                # the bow turns this much (radians) about its limbs while it sinks after the shot, so that the string clears the forearm
ANCHOR = np.array([-.160, -.121, 1.522]); q_ = V[isp('Arrows')]; QAX = unit(Bp[ix["B_Quiver"]] - np.array([.129, .134, 1.074])); q_ = q_[q_ @ QAX > (q_ @ QAX).max() - .012]; q_ = q_[np.linalg.norm(q_ - q_[(q_ @ QAX).argmax()], axis=1) < .014]; SHAFT = q_.mean(0); print('arrow she takes', SHAFT.round(3))
t, R, root, foot, frot, act = attack(); legs_to(R, root, foot, frot); R, root, nock, arrow = shot(t, R, root)
# A pole solve also resets roll at zero weight. Keep the FK reach and return intact.
outside=(t<=TQ+1.e-6)|(t>=TE-.2-1.e-6)
saved={j:R[outside,j].copy() for j in (ix['B_R_UpperArm'],ix['B_R_Forearm'])}
shoulder_on(R, root, 'R', FORW * bump(t, .62, .81, .86, 1.01))
# At anchor the shoulder rolls up and forward to put the elbow behind the
# nock. Keep both the nock and the hand fixed during this adjustment.
def anchor_elbow():
    a,b,c=(ix['B_R_'+n] for n in ('UpperArm','Forearm','Clavicle'))
    u=bump(t,.80,1.015,1.115,1.32)
    p=fk(R,root)
    R[:,c]=rv(np.outer(u,[.33,0,-.25]))@R[:,c]
    raised=fk(R,root)
    h=p[:,HR]
    mid=.5*(raised[:,a]+h)
    desired=h+np.array([.017,.267,0])
    desired[:,2]=raised[:,a,2]-.010
    pole=p[:,b]*(1-u[:,None])+desired*u[:,None]-mid
    two(R,raised,'R','arm',h,pole)
    final=fk(R,root)
    print('elbow over shoulder at release mm',round(1000*(final[33,b,2]-final[33,a,2]),2))
    print('hand drift mm at anchor',np.max(np.linalg.norm((final-h[:,None])[:,HR][u>0],axis=1))*1000)
anchor_elbow()
for j,poses in saved.items(): R[outside,j]=poses
put('Attack', R, root, nock=nock, arrow=arrow, plate=np.outer(bump(t, .19, .275, .32, .40), [0, -.010, .016]))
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
R, root, t = added('c_w1', .6, {'Spine': .85, 'Neck': .8, 'Head': .7, 'Clavicle': .6, 'UpperArm': .55, 'Forearm': .5, 'Pelvis': .6, 'root': .6}, [(0, 0), (.10, .18), (.20, .32), (.34, .50), (.6, .8)]); planted(R, root)
shock=ss(.0,.157,t)*(1-ss(.172,.525,t))
turn(R,'B_Spine1',rv(np.outer(-.205*shock,X)))
turn(R,'B_Neck',rv(np.outer(-.092*shock,X)))
p = fk(R, root); k = np.sin(math.pi * np.clip(t / .6, 0, 1)) * ss(0, .12, t) * (1 - ss(.42, .6, t)); B = carryR(len(t), pitch=PITCH + 19 * k, yaw=YAW + 14 * k, lean=LEAN) @ Ro.from_rotvec(np.outer(.25 * np.minimum(1, k * 1.6), Z)).as_matrix(); G = p[:, HL] + ein(B @ bow_in_hand.T, bow_off); G = CL['Standing|p'][0, BO] + (G - G[0]) * .8 + np.outer(k, [.176, -.035, .245]); bow_arm(R, root, B, G); put('Hit', R, root)
# fidget: she brings the bow up across her body, brushes the upper limb, and lowers it (the sprite's idle)
def fidget(T=2.8, zq=.225, tp=(.62, 1.05, 1.28)):
    n = round(T * 30) + 1; t = np.linspace(0, T, n); R = np.repeat(S0[None], n, 0); root = np.repeat(s0[None], n, 0); u = ss(.05, .72, t) * (1 - ss(1.85, 2.65, t)); br = np.sin(2 * math.pi * t / T); root[:, 2] -= .010 * u; root[:, 0] -= .012 * u; turn(R, 'B_Pelvis', rv(np.outer(-.05 * u, Z))); turn(R, 'B_Spine', rv(np.outer(.07 * u, X))); turn(R, 'B_Spine1', rv(np.outer(-.10 * u, Z) + np.outer(.05 * u - .01 * br, X)))
    dip = ss(.10, .60, t) * (1 - ss(1.55, 2.2, t)); turn(R, 'B_Neck', rv(np.outer(.14 * dip, X) + np.outer(.05 * dip, Z))); turn(R, 'B_Head', rv(np.outer(.16 * dip, X) + np.outer(.08 * dip, Z))); planted(R, root); p = fk(R, root)
    z = unit(np.array([*FZ, .68])); y = np.array([FY[0], FY[1], 1.]); y = unit(y - (y @ z) * z); B1 = np.stack([np.cross(y, z), y, z], -1); wb = ss(.08, .60, t) * (1 - ss(1.80, 2.62, t)); B = slerpR(np.repeat(CL['Standing|R'][0, BO][None], n, 0), np.repeat(B1[None], n, 0), wb); g0 = CL['Standing|p'][0, BO]; G = g0 + np.outer(wb, np.array(FG) - g0) + np.outer(np.sin(math.pi * wb), [.02, -.05, 0]); bow_arm(R, root, B, G)
    t0, t1, t2 = tp
    hold=(t>=t0)&(t<=t1+.12)
    zq=.35+.083*ss(t0,t1,t)
    S=G+ein(B,np.c_[-.0657*np.ones(n),np.interp(zq,[.35,.4,.433],[.074,.108,.125]),zq])
    e_ = CL['Standing|p'][0, HR]; tgt = np.repeat(e_[None], n, 0); wS = ss(.12, t0 - .02, t) * (1 - ss(t1 + .20, t1 + .62, t)); k0, k1 = round(t0 * 30), int((t1 + .12) * 30); fwd = -B[:, :, 1]
    for it in range(10):
        two(R, p, 'R', 'arm', tgt, np.tile([-.75, .35, -.45], (n, 1))); fo = -R[:, ix['B_R_Forearm']][:, :, 0]; Fh = unit(fo * .8 + fwd * .1); A_ = unit(B[:, :, 2] - (B[:, :, 2] * Fh).sum(1)[:, None] * Fh); HS = np.stack([-Fh, A_, np.cross(-Fh, A_)], -1); st = R[:, ix['B_R_Forearm']] @ BR[ix['B_R_Forearm']].T @ BR[HR]; Hr = slerpR(st, HS, wS * .85); dS = S - ein(Hr, SP); a_ = t[k0]; b_ = t[k1]
        pr = CubicSpline([0, .22, a_ - .10, a_], np.array([e_, e_ + [-.05, -.10, .10], dS[k0] + [-.03, .05, -.05], dS[k0]]), bc_type=((1, np.zeros(3)), (1, np.zeros(3))))(np.clip(t, 0, a_)); po = CubicSpline([b_, b_ + .10, b_ + .32, T - .35, T], np.array([dS[k1], dS[k1] + FP[:3], dS[k1] + FP[3:], e_ + [-.04, -.05, .05], e_]), bc_type=((1, np.array([-.3, .3, 0])), (1, np.zeros(3))))(np.clip(t, b_, T)); new = np.where((t < a_)[:, None], pr, np.where((t <= b_)[:, None], dS, po)); tgt = .5 * tgt + .5 * new if it < 8 else new
    en = np.maximum(1 - ss(0, .2, t), ss(T - .3, T, t)); R[:, HR] = slerpR(Hr, np.repeat(S0[HR][None], n, 0), en); HK = HOOK*.56; HK[1]=[5,7,8]; cu = keys(t, [(0, EASE.ravel()), (t0 - .06, EASE.ravel()), (t0 + .06, HK.ravel()), (b_, HK.ravel()), (b_ + .07, OPEN.ravel()), (b_ + .45, EASE.ravel()), (T, EASE.ravel())]).reshape(n, 5, 3); fingers(R, 'R', cu); en2 = np.maximum(1 - ss(0, .15, t), ss(T - .15, T, t))
    p2 = fk(R, root); print('fidget: limb to fingers mm', round(float(np.linalg.norm(p2[:, HR] + ein(R[:, HR], SP) - S, axis=1)[hold].max() * 1000), 1)); put('Fidget', R, root, True)
FZ, FY, FG, FP = (-.688, -.305), (-.369, 1.142), (.215, -.355, 1.047), np.array([-.041, .050, -.029, -.130, .046, -.021])      # from tune_fidget.py
fidget()
# MM9 fall. The bow stays in the grip and the case rides on the thorax.
def death(T=1.2):
    n=round(T*30)+1
    t=np.arange(n)/30
    R,root=sample(load('c_d2',True),t)
    R,root=blend(R,root,1-ss(0,.24,t))
    root[:,:2]+=(s0-root[0])[:2]
    lie=ss(.59,.96,t)
    turn(R,'B_Spine',rv(np.outer(.093*ss(.45,.82,t),Y)+np.outer(-.102*lie+.30*bump(t,.25,.415,.51,.64),X)))
    turn(R,'B_Spine1',rv(np.outer(.16*bump(t,.30,.405,.48,.60),X)))
    qv=ix['B_Quiver']
    R[:,qv]=fr_(R,S1)@BR[qv]
    def low(sel): return skin(R,fk(R,root),sel)[...,2].min(1)
    # Give the trailing leg a short upward kick on the fall, then let its heel settle.
    turn(R,'B_R_Thigh',rv(np.outer(-.46*bump(t,.515,.69,.746,.87),X)))
    # Transfer support from the feet to the seat and case. Set the raised knee
    # after this pass to avoid using that heel to lift the pelvis.
    base=isp('Leg','Boot.R','Pocket','Pouch','Quiver','Arrows','Fletching','Feather','Chest')
    support=np.minimum(low(base),low(isp('Boot.L'))+.74*ss(.47,.80,t))
    root[:,2]-=gaussian_filter1d(support,.86,mode='nearest')
    root[:,2]+=np.maximum(0,.001-low(base))
    p=fk(R,root)
    a,b,c=(ix['B_L_'+j] for j in ('Thigh','Calf','Foot'))
    foot=p[:,c]*(1-lie[:,None])+(p[:,0]*[1,1,0]+[.16,-.48,.082])*lie[:,None]
    pole=unit(p[:,b]-.5*(p[:,a]+p[:,c]))*(1-lie[:,None])+[.12,-.2,1.]*lie[:,None]
    two(R,p,'L','leg',foot,pole)
    A=R[:,c].copy()
    R[:,c]=slerpR(A,np.repeat((rv(.2*Z)@BR[c])[None],n,0),lie)
    R[:,c+1]=R[:,c]@A.transpose(0,2,1)@R[:,c+1]
    for _ in range(6):
        nod=np.clip((low(isp('Head'))-.005)/.24,-.12,.13)*lie
        for j in ['B_Neck','B_Head']: turn(R,j,rv(np.outer(-nod*.5,X)))
    root[:,2]+=np.maximum(0,.001-low(base|isp('Head','Boot.L')))
    for _ in range(3):
        low_leg=low(isp('Boot.R'))
        turn(R,'B_R_Thigh',rv(np.outer((low_leg-.004)*ss(.85,1.14,t)/.91,X)))
    root[:,2]+=np.maximum(0,.001-low(base))
    bw=np.load(P/'work/bow.npz')['v']
    for side,sign,h in [('R',-1,HR),('L',1,HL)]:
        a,b=[ix[f'B_{side}_{j}'] for j in ('UpperArm','Forearm')]
        p=fk(R,root)
        target=p[:,h].copy()
        end=p[:,a]*[1,1,0]+[sign*.441,.022,.054]
        mix=ss(.38,.83,t)[:,None]
        target+=(end-target)*mix
        el=p[:,b]-.5*(p[:,a]+p[:,h])
        pole=steady(target-p[:,a],unit(el)*(1-mix)+[.1*sign,.87,-.39]*mix,2.)
        if side=='L':
            # Bow long axis along the floor, string raised just clear of the arm.
            flat=rv(-.24*Z)@rv(.109*X)@np.c_[-Z,-X,Y]@rv(.39*Z)
            H=flat@bow_in_hand.T
        for _ in range(6):
            two(R,p,side,'arm',target,pole)
            hand=R[:,b]@BR[b].T@BR[h]
            if side=='L':
                hand=hand@bow_in_hand@rv(.23*Z)@bow_in_hand.T
                hand=slerpR(hand,np.repeat(H[None],n,0),ss(.38,.735,t))
                # Keep the direction through the wrist tied to the forearm during the roll.
                correction=np.array([minrot(-x[:,0],-y[:,0]) for x,y in zip(hand,R[:,b])])
                hand=rv(Ro.from_matrix(correction).as_rotvec()*(.65*bump(t,.32,.49,.59,.71))[:,None])@hand
                hand=slerpR(np.repeat(S0[h][None],n,0),hand,ss(.01,.21,t))
                R[:,h]=hand
                fingers(R,'L',GRIP[None])
            else:
                R[:,h]=hand
                fingers(R,'R',keys(t,[(0,EASE.ravel()),(.34,OPEN.ravel()),(.75,OPEN.ravel()),(T,(EASE*.7).ravel())]).reshape(n,5,3))
            rolls(R)
            wrist=fk(R,root)[:,h]
            z=low(isp('Hand.'+side,'Mail.'+side))
            if side=='L':
                zbow=(wrist+ein(hand,bow_off))[:,2]+((hand@bow_in_hand)[:,2]@bw.T).min(1)
                z=np.minimum(z,zbow)
            target[:,2]=wrist[:,2]-np.minimum(z-.003,(z-.003)*ss(.72,.93,t))
    put('Death',R,root)
    print('floor mm', {k:round(float(skin(R[-1:],CL['Death|p'][-1:],isp(k))[...,2].min()*1000)) for k in PARTS})
    print('bow mm',np.round(zbow*1000))
death(); n = 31
for a_ in ('|R', '|p', '|s'): CL['Dead' + a_] = np.repeat(CL['Death' + a_][-1:], n, 0); OUT_['Dead' + a_] = np.repeat(OUT_['Death' + a_][-1:], n, 0)
exec(open(P / 'scripts/clips_end.py').read())
