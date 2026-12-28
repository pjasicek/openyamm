"""Step 2b: his clips. Bodies from donors (keys in work/donors.txt, sampled by donor.py) laid on our skeleton by motion.py; his own lunge, sword carry, planted feet (plant.py), calm head (calm.py), hand from forearm and blade.
Writes work/clips.npz (30 fps, world matrices per joint). clips.py [name ...]: only these (Standing always). audition=<key,key>: donor blows on his body as they are, clips named by key. Run with claude_shared/gltf_venv."""
import json, sys
from motion import *
import plant, calm, shoulder, swing as air
from scipy.ndimage import maximum_filter1d
U = .00955; GP = json.loads((P / 'scripts/grip.json').read_text()); GRIP = np.array(GP['hinge']); THUMB['R'] = np.array(GP['base']); HR, SWD, S1, HD = (ix[x] for x in ('B_R_Hand', 'Sword', 'B_Spine1', 'B_Head')); K_SW = BR[HR].T @ BR[SWD]; BL = K_SW[:, 1]; TILT = math.asin(-BL[0]); TIPY = .638
ARGS = [a for a in sys.argv[1:] if '=' not in a]; OPT = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
CLAW = np.array([[4, 30, 34], [40, 62, 40], [44, 66, 42], [48, 68, 42], [50, 68, 42]], float); OPEN_R = np.array([[0, -14, 4], [-2, 6, 6], [0, 8, 8], [2, 10, 8], [4, 12, 10]], float); LIMP = np.array([[0, 6, 14], [14, 24, 20], [16, 28, 22], [18, 30, 22], [20, 32, 24]], float); SPREAD = np.array([[-6, 4, 6], [-6, 14, 12], [-4, 16, 14], [-2, 18, 14], [2, 20, 16]], float)      # the free hand: half closed as on the sprite; thrown open
ein = lambda R, v: np.einsum('nij,nj->ni' if np.ndim(v) > 1 else 'nij,j->ni', R, v); LOWS = isp('Boot.'); CL, INFO, JAW = {}, {}, []
bdir = lambda side, elev: np.array([math.sin(math.radians(side)) * math.cos(math.radians(elev)), -math.cos(math.radians(side)) * math.cos(math.radians(elev)), math.sin(math.radians(elev))])      # side: + = to his left
def soft(x, lo, hi, k=.10): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def wield(R, b, lo=-.42, hi=.42):
    """The sword hand from the forearm and the wanted blade direction b (n,3): forearm and hand stay in one plane with the blade; the wrist tips it towards the fingers (lo) or back (hi, radians), never sideways out of the grip."""
    e = R[:, ix['B_R_Forearm']][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = soft(np.arcsin(np.clip(s, -1, 1)) + TILT, lo, hi)[:, None]
    y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, HR] = np.stack([x, y, np.cross(x, y)], -1); R[:, SWD] = R[:, HR] @ K_SW; return R
def swing(R, b, lo=-.72, hi=.55, roll=(-95, 95), lam=.0012, sig=.7, ends=True):
    """wield for a whole blow: the best run of forearm rolls and wrist tips that carries the blade along b (n,3) without ever turning the hand over. Roll (degrees, from rest) and tip stay inside what a hand can do; a blade
    asked to lie along the forearm no longer flips. Returns the angle by which the blade misses b."""
    F = R[:, ix['B_R_Forearm']]; e = F[:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); n = len(b); q0 = BR[ix['B_R_Forearm']].T @ BR[SWD][:, 1]; r0 = math.atan2(q0[2], q0[1]); G = np.radians(np.arange(roll[0], roll[1] + 1, 1.)); D = np.linspace(lo, hi, 45)
    pr = np.einsum('n,gi->ngi', np.ones(n), np.stack([0 * G, np.cos(G + r0), np.sin(G + r0)], 1)); pr = np.einsum('nij,ngj->ngi', F, pr); s = np.einsum('ngi,ni->ng', pr, b); c = (e * b).sum(1); d = np.clip(np.arctan2(c[:, None], s) + TILT, lo, hi); t = d - TILT; dot = np.cos(t) * s + np.sin(t) * c[:, None]; cost = 1 - dot
    if ends: cost[[0, -1]] *= 200
    st = lam * ((np.degrees(G)[:, None] - np.degrees(G)[None]) / 10) ** 2; A = cost[0].copy(); back_ = []
    for i in range(1, n): M = A[None] + st; j = M.argmin(1); back_.append(j); A = M[np.arange(len(G)), j] + cost[i]
    k = [int(A.argmin())]
    for j in back_[::-1]: k.append(int(j[k[-1]]))
    k = np.array(k[::-1]); g_ = gaussian_filter1d(G[k], sig, mode='nearest'); dd = gaussian_filter1d(d[np.arange(n), k], sig, mode='nearest')[:, None]; p_ = np.einsum('nij,nj->ni', F, np.stack([0 * g_, np.cos(g_ + r0), np.sin(g_ + r0)], 1)); y = np.cos(dd) * p_ + np.sin(dd) * e; x = np.cos(dd) * e - np.sin(dd) * p_; R[:, HR] = np.stack([x, y, np.cross(x, y)], -1); R[:, SWD] = R[:, HR] @ K_SW
    return np.stack([np.degrees(np.arccos(np.clip((R[:, SWD][:, :, 1] * b).sum(1), -1, 1))), np.degrees(g_), np.degrees(dd[:, 0])]).round().astype(int)
def rolls(R):
    """The hand's roll about the forearm goes onto ForearmTwist (cuff and radius): the cuff follows the hand, the ulna stays."""
    o = {}
    for s in 'LR':
        f, h, t = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'Hand', 'ForearmTwist')); q = np.einsum('nji,njk->nik', R[:, f] @ BR[f].T @ BR[f], R[:, h] @ BR[h].T @ BR[f]); a = np.unwrap(twistang(q)); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, t] = R[:, f] @ Ro.from_rotvec(np.outer(.85 * a, X)).as_matrix(); o[s] = (int(np.degrees(a.min())), int(np.degrees(a.max())))
    return o
def yaw_lean(R, j):
    q = fr(R, j); f = ein(q, -Y); u = ein(q, Z); a = np.arctan2(f[:, 0], -f[:, 1]); d = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); return a, np.arctan2((u * d).sum(1), u[:, 2])
def aim(R, n, yaw=None, lean=None, k=1.):                  # turns joint n and all it carries so that it faces yaw (+ = to his left) and leans forward by lean (degrees); what else the donor does with it stays
    a, l = yaw_lean(R, ix[n]); y = a if yaw is None else a + k * (np.radians(yaw) - a); q = rv(np.outer(y, Z)) @ rv(np.outer(l * 0 if lean is None else k * (np.radians(lean) - l), X)) @ rv(np.outer(-a, Z)); turn(R, n, q)
def trunk(R, t, hips, chest, lean, hl=.25, hk=.8):         # own keys (time, degrees): the hips lead, the chest follows, the spine lies between
    h, c, l = (keys(t, x, hk) for x in (hips, chest, lean)); aim(R, 'B_Pelvis', h, l * hl); aim(R, 'B_Spine', h * .5 + c * .5, l * .62); aim(R, 'B_Spine1', c, l)
def look(R, level=-.02, w=1., side=0., kn=.35):            # the head looks at the victim: level, neck and head share the turn; side: share of the donor's sideways look that stays
    n = len(R); w = np.broadcast_to(w, n)
    for j, k in (('B_Neck', kn), ('B_Head', 1.)): f = ein(fr(R, HD), -Y); turn(R, j, rv(np.array([Ro.from_matrix(minrot(x, unit([x[0] * side, -1, lv]))).as_rotvec() for x, lv in zip(f, np.broadcast_to(level, n))]) * (k * w)[:, None]))
ROLL = lambda R, n, a: turn(R, n, rv(np.outer(np.radians(a) * np.ones(len(R)), Y)))      # tilts to the side: + = right side up
UL, FL = np.linalg.norm(loc[ix['B_R_Forearm']]), np.linalg.norm(loc[HR])
def hand_to(R, root, s, pos, pole, w=1., keep=False):      # an arm by its wrist: pos (n,3) in the room, the elbow towards pole; w: share against the pose that is there
    n = len(R); p = fk(R, root); Q = R.copy(); o = p[:, ix[f'B_{s}_UpperArm']]; v = pos - o; l = np.linalg.norm(v, axis=1); m = (UL + FL) * .985; q = m - .022 * np.logaddexp(0, (m - l) / .022); pos = o + v * (np.minimum(q, l) / l)[:, None]; two(Q, p, s, 'arm', pos, np.broadcast_to(pole, (n, 3)).astype(float)); js = [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')]; Q[:, js[2]] = R[:, js[2]] if keep else Q[:, js[1]] @ BR[js[1]].T @ BR[js[2]]
    for i in js: R[:, i] = slerpR(R[:, i], Q[:, i], np.broadcast_to(w, n))
    return l
def elbow(R, root, hand, ang):                             # elbow direction round the shoulder-to-hand line, right arm: 0 = up, 90 = out to his right, 180 = down (n degrees); the table is from pole_scan.py
    w = unit(hand - fk(R, root)[:, ix['B_R_UpperArm']]); up, ri = armframe(R, w); a = np.radians(ang)[:, None]; return up * np.cos(a) + ri * np.sin(a)
def armframe(R, w): o = ein(fr(R, S1), -X); ri = unit(o - (o * w).sum(1)[:, None] * w); return np.cross(ri, w), ri      # out = the chest's own right, so nothing turns over when the arm passes the vertical
def palm(R, s, to, w=1., tip=0.):                          # rolls hand s about its forearm so that the palm looks towards `to`; tip: hand bent back (+) or towards the palm (-), degrees
    j, h = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; n = len(R); F = -R[:, j][:, :, 0]; k = -1; N = np.broadcast_to(np.asarray(to, float), (n, 3)); N = unit(N - (N * F).sum(1)[:, None] * F); t = np.broadcast_to(np.radians(tip), n)[:, None]; F2 = F * np.cos(t) - N * np.sin(t); N2 = N * np.cos(t) + F * np.sin(t); A = np.cross(N2, F2) * k; Q = np.stack([-F2, A, np.cross(-F2, A)], -1); R[:, h] = slerpR(R[:, h], Q, np.broadcast_to(w, n)); return R
def soles(R, root): return skin(R, fk(R, root), LOWS)[..., 2].min(1)
FEET = plant.Planter(g, fk); STRIDE = dict(Walking=1.50, Running=2.30, Sprint=3.00); PUSH = dict(Walking=(18., 6), Running=(6., 3))
CLEAR = {'Running': (0, 16, 42, 62, 70), 'Sprint': (0, 18, 46, 66, 76)}      # lowest a swinging boot may be, mm, 0, 1, 2 ... frames from its contact
def swing_clear(name, R, root, plan):
    """A boot on its way to the ground comes down late instead of skimming the floor: the ankle is lifted by what the sole is too low, the leg follows, the boot keeps its direction."""
    p = fk(R, root); A = skin(R, p); dm = W.argmax(1); n = len(R); m = n - 1; R = R.copy()
    for s in 'LR':
        t, c, a, toe = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); on = np.zeros(m, bool)
        for u0, u1, _ in plan[s]: on[np.arange(u0, u1 + 1) % m] = True
        q = np.where(on)[0]; d = np.array([min(min((i - q) % m), min((q - i) % m)) for i in range(m)]); low = A[:m, np.isin(dm, (a, toe))][..., 2].min(1); need = np.interp(d, range(len(CLEAR[name])), CLEAR[name]) / 1000; up = np.maximum(need - low, 0) * ~on; e = np.concatenate([up, up, up]); up = np.maximum(gaussian_filter1d(e, .8)[m:2 * m] * ~on, up * .8)
        l1, l2 = np.linalg.norm(p[0, c] - p[0, t]), np.linalg.norm(p[0, a] - p[0, c])
        for i in np.where(up > 1e-4)[0]:
            h, k0 = p[i, t], p[i, c]; g_ = p[i, a] + [0, 0, up[i]]; u = unit(g_ - h); L = min(np.linalg.norm(g_ - h), (l1 + l2) * .998); x = (l1 * l1 - l2 * l2 + L * L) / 2 / L; v = k0 - h; v = unit(v - u * (v @ u)); k = h + u * x + v * math.sqrt(max(l1 * l1 - x * x, 1e-9)); g_ = h + u * L
            for j, a0, a1, b0, b1 in ((t, h, k0, h, k), (c, k0, p[i, a], k, g_)): R[i, j] = minrot(unit(a1 - a0), unit(b1 - b0)) @ R[i, j]
        print(name, s, 'boot lifted by mm', (up * 1000).round().astype(int))
    R[-1] = R[0]; return R, root
LFLAP = .19                                                # metres from the flap's joint to its end
def knees(R, both='LR'):
    """The kneecap stands half way between thigh and shin."""
    for s in both: t, c, k = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Knee')); R[:, k] = slerpR(fr(R, t), fr(R, c), np.full(len(R), .5)) @ BR[k]
def hang(R, p, loop=False, floor_=True, stiff=.75, drag=.22, tau=.075):
    """The long torn flap at his left knee: pulled by the thigh's own direction (stiff cloth), by gravity and by the air when the leg is fast, a little late (tau seconds); it never swings into the leg, hardly before the thigh, and never below the floor."""
    k, t = ix['B_L_Flap'], ix['B_L_Thigh']; n = len(R); A = fr(R, t); dn, out, ah = ein(A, -Z), ein(A, X), ein(A, -Y); o = p[:, t] + ein(A, Bp[k] - Bp[t]); p[:, k] = o; e = o + dn * LFLAP * .6
    if loop: v = np.gradient(np.concatenate([e[:-1]] * 3), axis=0)[n - 1:2 * n - 2] * 30; v = np.concatenate([v, v[:1]])
    else: v = np.gradient(e, axis=0) * 30
    q = unit(dn * stiff + np.array([0, 0, -1.]) - np.clip(v, -3, 3) * drag); D = np.zeros((n, 3)); x = q[0]; a_ = 1 - math.exp(-1 / 30 / tau)
    for _ in range(4 if loop else 1):
        for i in range(n): x = q[0] if i == 0 and not loop else unit(x + (q[i] - x) * a_); D[i] = x
    if loop: D[0] = D[-1]
    f_, s_ = np.arctan2((D * ah).sum(1), np.maximum((D * dn).sum(1), .05)), (D * out).sum(1); f_ = np.clip(f_, -1.2, .10); s_ = np.clip(s_, .02, .14); c_ = np.sqrt(1 - s_ ** 2); D = dn * (np.cos(f_) * c_)[:, None] + ah * (np.sin(f_) * c_)[:, None] + out * s_[:, None]
    for i in range(n):
        for a in np.linspace(0, 1, 11) if floor_ else [0.]:      # the ground holds it up: it lies back along the thigh
            d = unit(D[i] * (1 - a) + dn[i] * a); R[i, k] = minrot(dn[i], d) @ A[i] @ BR[k]
            if (o[i] + d * LFLAP)[2] > .004: break
def arms_clear(R, root):
    """The ball of each upper arm moves (shoulder.py) so that the bone never cuts the rim of its armhole; the collar bone points at it, the arm is solved again to the same wrist in the same elbow plane. Returns the shift of each arm (metres)."""
    o = {}
    for s in 'LR':
        p = fk(R, root); u, f, h, c = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand', 'Clavicle')); d, _ = shoulder.solve(R, p, s); q = R.copy(); p2 = p.copy(); p2[:, u] += d; w = unit(p[:, h] - p[:, u]); pole = p[:, f] - p[:, u]; pole = pole - (pole * w).sum(1)[:, None] * w; two(q, p2, s, 'arm', p[:, h], pole)
        for j, a, b in ((u, p[:, f] - p[:, u], None), (f, p[:, h] - p[:, f], None)): new = -q[:, j][:, :, 0]; R[:, j] = np.stack([minrot(x, y) @ r for x, y, r in zip(a, new, R[:, j])])
        R[:, c] = np.stack([minrot(x, y) @ r for x, y, r in zip(p[:, u] - p[:, c], p2[:, u] - p[:, c], R[:, c])]); e = fk(R, root); o[s] = p[:, h] - e[:, h]
    return o
def put(name, R, root, plan=None, loop=False, left=CLAW, close=1.0, knee=None, floor_=False):
    """The last steps every clip shares. plan: contacts of the feet (plant.py)."""
    if plan: R, root = FEET.apply(name, R, root, plan, STRIDE[name] / (len(R) - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=dict(Walking=10).get(name, plant.FADE), knee=knee)
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)
    if name in STRIDE: R, root = air.even(FEET, name, R, root, plan)
    if name in CLEAR: R, root = swing_clear(name, R, root, plan)
    SH = arms_clear(R, root)
    n = len(R); left = np.asarray(left, float); left = left if left.ndim == 3 else left[None]; fingers(R, 'R', GRIP[None] * np.reshape(close, (-1, 1, 1)), hold=close); fingers(R, 'L', left, base=np.zeros((5, 3))); ro = rolls(R)
    for j in ('B_Jaw', 'B_Helmet', 'Arrows', 'ArrowsFlank'): R[:, ix[j]] = R[:, par[ix[j]]] @ BR[par[ix[j]]].T @ BR[ix[j]]
    if JAW: q = JAW.pop(); H = fr(R, HD); R[:, ix['B_Jaw']] = H @ rv(np.outer(np.radians(q), X)) @ BR[ix['B_Jaw']]
    if floor_: z = np.minimum(skin(R, fk(R, root))[..., 2].min(1), .002); root[:, 2] += np.maximum(gaussian_filter1d(.002 - z, 1.), .002 - z)
    if loop: R[-1], root[-1] = R[0], root[0]
    knees(R); p = fk(R, root); [p.__setitem__((slice(None), j), p[:, j] + SH[s][:, None]) for s in 'LR' for j in [[ix[f'B_{s}_UpperArm']] + KIDS[ix[f'B_{s}_UpperArm']]]]; hang(R, p, loop); p[-1] = p[0] if loop else p[-1]; CL[name + '|R'], CL[name + '|p'] = R, p; z = skin(R, p)[..., 2]; js = ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000; tip = p[:, SWD] + R[:, SWD][:, :, 1] * TIPY
    ang = {x[2:]: int(np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[x]], R[1:, ix[x]])).as_rotvec(), axis=1)).max()) for x in ('B_R_Hand', 'B_L_Hand', 'B_R_UpperArm', 'B_Head')}
    INFO[name] = {'s': round((n - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis chest head RH LH': st.max(0).round().astype(int).tolist(), 'deg/frame': ang, 'wrist deg': (int(bend(R, 'R').min()), int(bend(R, 'R').max()), int(bend(R, 'L').max())), 'tip lowest mm': round(tip[:, 2].min() * 1000), 'rolls': ro}
def rest(n): return np.repeat(BR[None], n, 0), np.repeat(Bp[:1], n, 0)
# --- standing: the sprite's deep lunge: left leg forward with a bent knee, right leg far behind, trunk forward, skull pushed forward, blade low across the front; one slow breath
W0 = np.array([0., -.045, 0]); FX = {'L': (.232, -.262, 6, 0), 'R': (-.236, .148, -9, 20)}; STAND = {s: (x, y, math.radians(a), math.radians(b)) for s, (x, y, a, b) in FX.items()}; DROP = .130
EP_R, EP_L = unit([-.85, .48, -.06]), unit([.80, .55, -.45]); CARRY = bdir(44, -7); LEAN = 12.; WR_R, WR_L = np.array([-.348, -.045, .800]) + W0, np.array([.318, -.225, .875]) + W0
def stand(n, t=None, T=2.4):
    R, root = rest(n); t = np.zeros(n) if t is None else t; w = 2 * math.pi * t / T; br, b2 = np.sin(w), np.sin(w - .7) - math.sin(-.7); sway = np.sin(w - 1.2) - math.sin(-1.2); o = np.ones(n)
    aim(R, 'B_Pelvis', -6 * o, 7 * o); aim(R, 'B_Spine', -4 * o, 9 * o - .5 * br); aim(R, 'B_Spine1', -2 * o + .7 * sway, LEAN * o - 1.1 * br); look(R, -.03 + .008 * b2, kn=.15); root[:, :2] = W0[:2] + [0, .0]; root[:, 0] += .006 * sway; root[:, 2] = Bp[0, 2] - DROP - .005 * (1 - np.cos(w)) * .5
    turn(R, 'B_L_Clavicle', rv(np.tile([math.radians(4), 0, 0], (n, 1)))); hand_to(R, root, 'R', WR_R + np.outer(b2, [0, .002, .006]), EP_R); hand_to(R, root, 'L', WR_L + np.outer(b2, [0, -.002, .006]), EP_L); palm(R, 'L', unit([-.55, .55, -.30]), tip=-10.); wield(R, CARRY + np.outer(b2, [.006, 0, .012]))
    for s in 'LR':
        for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = (rv([0, 0, STAND[s][2]]) @ (np.eye(3) if x in ('Foot', 'Toe0') else rv([-.5 if x == 'Thigh' else .5, 0, 0]))) @ BR[ix[f'B_{s}_{x}']]
    return R, root
T = 2.4; n = 73; t = np.linspace(0, T, n); R, root = stand(n, t, T); FL_ = {s: [(0, n - 1, STAND[s])] for s in 'LR'}; put('Standing', R, root, FL_, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy()
wanted = lambda k: ('audition' not in OPT) and (not ARGS or k in ARGS)
if ARGS and (P / 'work/clips.npz').exists(): CL = {**dict(np.load(P / 'work/clips.npz').items()), **CL}
def frozen(k, a, b):
    """Panel 2: frames a to b of this clip stay bit for bit those of the accepted state; says how far the new ones are off before they are put back."""
    o = np.load(P / 'work/before_panel2/clips.npz'); s_ = slice(a, b + 1); print(k, 'frames', a, b, 'off by mm', round(float(np.abs(CL[k + '|p'][s_] - o[k + '|p'][s_]).max() * 1000), 3), 'turn', float(np.abs(CL[k + '|R'][s_] - o[k + '|R'][s_]).max().round(5))); CL[k + '|R'][s_], CL[k + '|p'][s_] = o[k + '|R'][s_], o[k + '|p'][s_]
def finish():
    if wanted('Attack') and 'Attack|R' in CL: frozen('Attack', 6, 40)
    np.savez_compressed(P / OPT.get('out', 'work/clips.npz'), **CL)
    for k, v in INFO.items(): print(k, v)
if 'audition' in OPT:
    for k in OPT['audition'].split(','):
        c = load(k); m = max(2, round(c['t'][-1] * 30) + 1); R, root = sample(c, np.linspace(0, c['t'][-1], m)); R[:, SWD] = R[:, HR] @ K_SW; z = soles(R, root); root[:, 2] -= np.percentile(z, 5); root[:, :2] -= root[0, :2] - s0[:2]; put(k, R, root)
    finish(); sys.exit()
def back(R, root, a, b):
    """From frame a to b back into the first frame of Standing."""
    w = ss(a, b, np.arange(len(R)))
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
def begin(R, root, a, b):                                  # out of Standing between frames a and b
    w = 1 - ss(a, b, np.arange(len(R)))
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
def feet_from(R, yawL, yawR, heelR=0., heelL=0.):          # feet by own keys: direction (degrees, + = his left) and heel up (degrees); plant.py puts them on their prints
    n = len(R)
    for s, yw, h in (('L', yawL, heelL), ('R', yawR, heelR)): Yw = rv(np.outer(np.radians(yw) * np.ones(n), Z)); R[:, ix[f'B_{s}_Toe0']] = Yw @ BR[ix[f'B_{s}_Toe0']]; R[:, ix[f'B_{s}_Foot']] = Yw @ rv(np.outer(np.radians(h) * np.ones(n), X)) @ BR[ix[f'B_{s}_Foot']]
def blade_dir(R): return R[:, SWD][:, :, 1]
def dirs(t, ks, sig=.7): q = keys(t, ks, sig); return np.array([bdir(a, e) for a, e in q])
def vkeys(f, ks, sig=.6): return unit(keys(f, [(a, v) for a, v in ks], sig))          # directions through keys (left, ahead, up)
RM = np.array([1., -1, 1])                                 # keys are written (left, ahead, up)
C0 = CARRY * RM
KEEP = np.load(P / 'scripts/blow_keep.npz')                # sword and wrist of the accepted blow: frames 20 to 33 stay as they were; before and after them the way is new
HAND_ = [(0, (WR_R[0], -WR_R[1], WR_R[2])), (3, (-.375, .13, .83)), (6, (-.44, .17, 1.03)), (9, (-.455, .07, 1.36)), (12, (-.40, -.09, 1.60)), (14.5, (-.36, -.16, 1.665)), (16.5, (-.355, -.12, 1.665)), (18.5, (-.375, .06, 1.59))]      # wrist (left, ahead, up)
BLADE_ = [(0, C0), (3, (.60, .74, .22)), (6, (.50, .46, .74)), (9, (.52, .02, .85)), (12, (.66, -.42, .62)), (14.5, (.72, -.56, .42)), (16.5, (.62, -.64, .46)), (18.4, (.22, -.70, .68))]
def along(B, S0_):                                         # a frame carried along directions B (n,3) without turning about them
    o = [S0_]
    for i in range(1, len(B)): o.append(minrot(o[-1][:, 1], B[i]) @ o[-1])
    return np.stack(o)
def about(S, a): return S @ rv(np.outer(a, Y))             # turned about the blade by a (n, radians)
def roll_to(A, S1_): q = A.T @ S1_; return math.atan2(q[0, 2] - q[2, 0], q[0, 0] + q[2, 2])      # how far frame A is turned about the common blade against S1_
def sword_way(S_stand, h_stand, a=20, b=33, n=46):
    """Sword frames and wrist places of the whole blow: the accepted frames a..b, a wind-up on own keys whose edge is set in one even turn, and the way home."""
    So, ho = KEEP['S'], KEEP['h']; f = np.arange(n, dtype=float); kf = [(k, np.asarray(v, float) * RM) for k, v in BLADE_] + [(i, So[i][:, 1]) for i in range(a, b + 1)]; ke = [(37, np.array((.66, .73, -.12)) * RM), (41, (C0 * RM)), (45, C0 * RM)]
    B = unit(keys(f, kf + ke)); hk = keys(f, [(k, np.asarray(v, float) * RM) for k, v in HAND_] + [(i, ho[i]) for i in range(a, b + 1)] + [(37, np.array((-.13, .42, .79)) * RM), (41, np.array((-.29, .19, .80)) * RM), (45, h_stand)])
    m = np.ones(n) * .9; m[a:b + 1] = 0; m[[a - 1, b + 1]] = .5; m[[0, -1]] = 0; G = lambda x: gaussian_filter1d(x, 1.1, axis=0, mode='nearest'); B = unit(B * (1 - m[:, None]) + unit(G(B)) * m[:, None]); hk = hk * (1 - m[:, None]) + G(hk) * m[:, None]; B[0] = S_stand[:, 1]; B[-1] = S_stand[:, 1]; S = np.zeros((n, 3, 3)); S[a:b + 1] = So[a:b + 1]
    A = along(B[:a + 1], S_stand); r = roll_to(A[-1], So[a]); u = np.clip((f[:a + 1] - 1) / (a - 1), 0, 1); S[:a] = about(A, r * u ** 2 * (3 - 2 * u))[:a]; r2 = 0.; A2 = along(B[b:], So[b]); r2 = roll_to(A2[-1], S_stand); u = np.clip((f[b:] - b) / (n - 2 - b), 0, 1); S[b:] = about(A2, r2 * u ** 2 * (3 - 2 * u)); print('edge set over the wind-up by', round(math.degrees(r)), 'degrees, on the way home', round(math.degrees(r2))); return S, hk, a, b
def arm_for(R, root, S, h, a, b):
    """The right arm to wrist h with sword frames S: the elbow's way round the shoulder-to-wrist line and, outside the accepted frames a..b, the turn of the edge are found for the whole clip at once: no wrist past what a wrist
    does, no spin of the upper arm in a few frames, one slow turn of the edge, room in the armhole."""
    from scipy.optimize import least_squares
    n = len(R); p = fk(R, root); u, f_, hd = (ix[f'B_R_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); o = p[:, u]; w = unit(h - o); up, ri = armframe(R, w); l1, l2 = UL, FL; d = np.minimum(np.linalg.norm(h - o, axis=1), (l1 + l2) * .995); ca = (l1 ** 2 + d ** 2 - l2 ** 2) / (2 * l1 * d); sa = np.sqrt(1 - ca ** 2); A = R[:, S1] @ BR[S1].T; Os = (np.einsum('nji,nj->ni', A, o - p[:, S1]) + Bp[S1]) / U; ref = KEEP['e'] - KEEP['u']; ref = np.degrees(np.unwrap(np.arctan2((ref * ri).sum(1), (ref * up).sum(1)))); ref -= 360 * round((ref.mean() - 120) / 360); el = lambda x: up * np.cos(np.radians(x))[:, None] + ri * np.sin(np.radians(x))[:, None]; fre = np.r_[np.arange(1, a), np.arange(b + 1, n - 1)]
    T0 = np.concatenate([along(unit(S[:a + 1, :, 1]), S[0]), S[a + 1:b], along(unit(S[b:, :, 1]), S[b])]); base = np.array([roll_to(T0[i], S[i]) for i in range(n)]); base[:a + 1] = np.unwrap(base[:a + 1]); base[b:] = np.unwrap(base[b:]); base[a + 1:b] = 0; RO0 = None
    def pose(z):
        x = z[:n]; e = el(x); k = o + (w * ca[:, None] + e * sa[:, None]) * l1; ua, fo = unit(k - o), unit(h - k); r = base.copy(); r[fre] = np.radians(z[n:]); H = about(T0, r); H[a + 1:b] = S[a + 1:b]; return k, ua, fo, unit(np.cross(w, e)), H @ K_SW.T, r
    ey = np.array([0, -1.29, 1.60]); vw_ = unit(h + S[:, :, 1] * .35 - ey); sd = unit(np.cross(vw_, S[:, :, 1])); wide = lambda H: np.maximum(.55 - np.abs((np.einsum('nij,jk->nik', H, K_SW)[:, :, 0] * sd).sum(1)), 0)[10:17] * 2.5      # the flat of the blade towards the victim while it hangs over the helmet
    def twist(hinge, H): al = -H[:, :, 0]; y = hinge - (hinge * al).sum(1)[:, None] * al; return np.degrees(np.arctan2((np.cross(y, H[:, :, 1]) * -al).sum(1), (y * H[:, :, 1]).sum(1)))
    def cost(z):
        k, ua, fo, hinge, H, r = pose(z); x = z[:n]; al = -H[:, :, 0]; bn = np.degrees(np.arccos(np.clip((fo * al).sum(1), -1, 1))); Q = np.stack([-ua, hinge, np.cross(-ua, hinge)], -1); dq = Ro.from_matrix(np.einsum('nji,njk->nik', Q[:-1], Q[1:])).as_rotvec(degrees=True); E_ = (np.einsum('nji,nj->ni', A, k - p[:, S1]) + Bp[S1]) / U; q = np.array([shoulder.dist(c_, d_, 'R')[0].min() for c_, d_ in zip(Os, E_)]); wk = np.zeros(n); wk[a + 5:b + 1] = .06; wk[[0, -1]] = 1.; g1, g2 = np.degrees(r[:a + 1]), np.degrees(r[b:]); st = np.r_[np.diff(g1), np.diff(g2)]
        return np.r_[np.maximum(bn - np.where((np.arange(n) >= 20) & (np.arange(n) <= 34), 34, 26), 0) / 5, dq[:, 0] / 10, np.maximum(np.abs(dq[:, 0]) - 14, 0) / 2, dq[:, 1:].ravel() / 40, np.diff(x, 2) / 12, np.maximum(-q - 2.4, 0) * 1.2, np.maximum(4.2 - barrelb(E_), 0), (x - ref) * wk, np.maximum(np.abs((twist(hinge, H) - RO0 + 180) % 360 - 180) - 62, 0) / 8, np.diff(g1, 2) / 2.5, np.diff(g2, 2) / 2.5, np.maximum(np.abs(st) - 9, 0), np.r_[g1[1] - g1[0], g2[-1] - g2[-2]] / 4, wide(H)]
    RO0 = twist(pose(np.r_[ref, np.degrees(base[fre])])[3], pose(np.r_[ref, np.degrees(base[fre])])[4])[0]; best = None
    for t_ in ((110, 95, 100), (140, 150, 130), (90, 70, 95)):
        r = least_squares(cost, np.r_[np.interp(np.arange(n), [0, 8, 14, 20, 24, 45], [ref[0], *t_, ref[24], ref[-1]]), np.degrees(base[fre])], max_nfev=60)
        if best is None or r.cost < best.cost: best = r
    k, ua, fo, hinge, H, r = pose(best.x); x = best.x[:n]; two(R, p, 'R', 'arm', h, el(x)); R[:, hd] = H; R[:, SWD] = H @ K_SW; bn = np.degrees(np.arccos(np.clip((fo * -H[:, :, 0]).sum(1), -1, 1))); print('elbow way', x.round().astype(int).tolist(), 'edge turned', np.degrees(r).round().astype(int).tolist(), 'wrist', bn.round().astype(int).tolist(), 'cost', round(best.cost, 1), sep='\n  ')
def barrelb(E): return shoulder.barrel.body(E[:, 0], -E[:, 1], np.clip(E[:, 2] - 101.5, -4, 45))
def rolled(n, a=None, b=None):
    """The right foot's place with its heel: at a clip's ends as in Standing, from frame a on (and until b) up on the toe. S0 already has its 20 degrees; plant.py takes the first of them for a flat foot's noise."""
    h, d_ = STAND['R'][3], math.radians(2.5); f = np.arange(n); return STAND['R'][:3] + (h - (math.sqrt(h * h + d_ * d_) - d_) + (math.sqrt(h * h + d_ * d_) - d_) * ss(0, a, f) * (1 - ss(b, n - 1, f) if b else 1),)
if wanted('Attack'):                                       # the stamping cut: front knee up and sword thrown back over the head, the foot stamps down ahead, the cut falls from high right through the victim to his left hip
    n = 46; f = np.arange(n); HIT = 23; src = np.interp(f, [0, 5, 10, 14, 17, 20, 22, 23, 24, 25, 27, 31, 45], [0, 2, 5.4, 9.2, 11.2, 12.4, 14.0, 15.0, 16.0, 17.0, 19.0, 23, 40]); c = load('b_w1'); R, root = sample(c, gaussian_filter1d(src, .8, mode='nearest') / 30)
    root[:, 0] = keys(f, [(0, 0), (8, -.022), (15, -.018), (22, .015), (28, .035), (35, .02), (45, 0)], 1.0) + s0[0]; root[:, 1] = s0[1] - keys(f, [(0, 0), (6, -.030), (12, -.045), (16, -.015), (22, .120), (26, .172), (32, .165), (39, .07), (45, 0)], 1.0); root[:, 2] = s0[2] + keys(f, [(0, 0), (7, .030), (14, .046), (18, .022), (23, -.045), (27, -.074), (32, -.060), (40, -.012), (45, 0)], 1.0)
    trunk(R, f, [(0, -6), (8, -20), (14, -25), (17, -17), (20.5, 6), (24, 20), (29, 25), (36, 8), (45, -6)], [(0, -2), (8, -24), (14, -40), (16.6, -33), (19.4, -8), (21.6, 15), (23.8, 28), (27.6, 40), (35, 18), (45, -2)], [(0, 12), (7, 0), (14, -10), (18, -4), (22, 14), (26, 38), (30, 43), (37, 24), (45, 12)])
    look(R, keys(f, [(0, -.03), (14, .02), (23, -.08), (29, -.16), (45, -.03)]), w=1., side=.1)
    feet_from(R, 10, -20, heelR=keys(f, [(0, 0), (17, 0), (24, 18), (31, 20), (39, 0), (45, 0)], .8), heelL=keys(f, [(0, 0), (6, 10), (11, 22), (17, -4), (20, -10), (21.5, 0), (32, 0), (35, 10), (39, 4), (43, 0), (45, 0)], .5))
    R, root = begin(R, root, 0, 11); R, root = back(R, root, 30, 44)
    a = bend(R, 'L'); h, g_ = ix['B_L_Hand'], ix['B_L_Forearm']; R[:, h] = slerpR(R[:, h], R[:, g_] @ (BR[g_].T @ BR[h]), gaussian_filter1d(np.maximum(0, 1 - 30 / np.maximum(a, 1)), 1.5))      # the flung hand bends 35 degrees at most
    arm_for(R, root, *sword_way(S0[SWD], CL['Standing|p'][0, HR]))
    L1 = (STAND['L'][0] + .012, STAND['L'][1] - .235, math.radians(8)); put('Attack', R, root, dict(L=[(0, 4, STAND['L'], .235), (22, 32, L1, .055), (43, n - 1, STAND['L'])], R=[(0, n - 1, rolled(n, 6, 40))]), knee=dict(L=np.zeros(n), R=np.zeros(n)))
# --- gaits: the skeleton's own stalking walk, a run under a bent trunk; the blade stays low across the front as on the sprite, the free arm swings against its leg
def harm(x, k): f = np.fft.rfft(x[:-1], axis=0); f[k + 1:] = 0; y = np.fft.irfft(f, len(x) - 1, axis=0); return np.concatenate([y, y[:1]])      # the first k harmonics of a loop
def share(R, js, q, k=None, about=None):                   # wider or smaller swings of joints about their mean over the loop, on k harmonics; about: +(blend towards that rotation)
    for x in js:
        for s in 'LR':
            i = ix[f'B_{s}_{x}']; M = Ro.from_matrix(R[:-1, i]).mean(); v = (Ro.from_matrix(R[:, i]) * M.inv()).as_rotvec(); R[:, i] = (Ro.from_rotvec((harm(v, k) if k else v) * q) * M).as_matrix()
def gait(name, src, T, plan, legs=1.0, arm=.6, stance=.6, carry=CARRY, own=.12, lean=None, bob=.02, side=6., low=0., phase=0., track=None, wR=None, wL=None):
    """arm: share of the donor's arm swing; stance: how far the arms' mean goes to the arms of Standing; own: metres the sword hand swings; lean: degrees of the chest."""
    if not wanted(name): return
    c = load(src); ts = c['t'][-1]; n = round(T * 30) + 1; t = np.linspace(0, T, n); R, root = sample(c, (t / T) * ts); w = ss(.80, 1., t / T); e = Ro.from_matrix(R[-1] @ R[0].transpose(0, 2, 1)).as_rotvec()
    for i in range(NJ): R[:, i] = rv(-np.outer(w, e[i])) @ R[:, i]
    root -= np.outer(w, root[-1] - root[0]); root[:, :2] -= root[:-1, :2].mean(0); share(R, ('Thigh', 'Calf', 'Foot', 'Toe0'), legs)
    a0, l0 = yaw_lean(R, S1); a1, l1 = yaw_lean(R, 0); yw = harm(np.degrees(a0), 1); yw = yw - yw[:-1].mean(); yp = harm(np.degrees(a1), 1); yp -= yp[:-1].mean(); L_ = lean + harm(np.degrees(l0), 2) - np.degrees(l0[:-1]).mean(); aim(R, 'B_Pelvis', np.clip(yp, -14, 14), L_ * .25); aim(R, 'B_Spine', yw * .4 + yp * .4, L_ * .62); aim(R, 'B_Spine1', yw * .75, L_)
    look(R, -.03, 1., kn=.3); z = soles(R, root); root[:, 2] -= harm(z, 2); root[:, 2] -= low
    d = harm(fk(R, root)[:, ix['B_L_Foot'], 1] - fk(R, root)[:, ix['B_R_Foot'], 1], 1); d /= np.abs(d).max(); p = fk(R, root); Q = np.einsum('nij->nij', fr(R, S1)); o = lambda s: p[:, ix[f'B_{s}_UpperArm']]
    for s, w0, sg in (('R', wR, 1), ('L', wL, -1)): hand = o(s) + ein(rv(np.outer(yw * math.radians(.35), Z)), np.asarray(w0, float) * RM) + np.outer(sg * d, [0, 1., 0]) * (-own if s == 'R' else -arm) + np.outer(d ** 2, [0, 0, .25 * (own if s == 'R' else arm)]); hand_to(R, root, s, hand, EP_R if s == 'R' else EP_L)
    palm(R, 'L', unit([-.75, .35, -.30]), tip=-10.); wield(R, unit(carry + np.outer(harm(d, 1), [.0, 0, .10])), lo=-.6, hi=.5); put(name, R, root, plan, True)
gait('Walking', 'k_walk', .9, dict(L=[(14, 29, None)], R=[(1, 16, None)]), legs=1.0, arm=.17, own=.06, lean=17., low=.01, carry=bdir(34, 0), wR=(-.13, .10, -.50), wL=(.185, .15, -.46))
gait('Running', 'o_run', .667, dict(L=[(6, 11, None)], R=[(16, 21, None)]), legs=.92, arm=.22, own=.08, lean=24., low=.0, wR=(-.14, .12, -.44), wL=(.10, .24, -.36), carry=bdir(28, 4))
gait('Sprint', 'o_run', .533, dict(L=[(5, 8, None)], R=[(13, 16, None)]), legs=.95, arm=.26, own=.10, lean=30., low=.0, wR=(-.14, .08, -.42), wL=(.10, .24, -.34), carry=bdir(24, 6))
# --- one-shots on his own keys, out of Standing and back; every key is a difference from Standing: hips, chest (degrees, + = to his left), lean (degrees forward), root and wrists (metres: left, ahead, up)
def own_pose(n, hips, chest, lean, root_, RH, LH, blade, level=(( 0, 0),), tip=((0, 0),), turn_=((0, 0),), jaw=((0, 0),), sig=.8, poleR=None, palmL=None, rel=0.):
    """rel: share of the chest's movement the wrists take along before their own keys. jaw: degrees it drops. tip: skull towards his left shoulder, turn_: skull to his left (degrees)."""
    f = np.arange(n); K = lambda k: (lambda q: q + np.multiply.outer(1 - ss(0, 3, f), np.asarray(k[0][1], float) - q[0]))(keys(f, k, sig)) if len(k) > 1 else np.zeros((n, 3)) if np.ndim(k[0][1]) else np.zeros(n); R = np.repeat(S0[None], n, 0); p0 = CL['Standing|p'][0]; h, c, l = K(hips), K(chest), K(lean); aim(R, 'B_Pelvis', -6 + h, 7 + .3 * l); aim(R, 'B_Spine', -4 + .5 * h + .5 * c, 9 + .65 * l); aim(R, 'B_Spine1', -2 + c, 12 + l); root = s0 + K(root_) * RM
    lk = -.03 + K(level); look(R, lk, 1., kn=.3); q = rv(np.outer(np.radians(K(turn_)), Z)) @ rv(np.outer(np.radians(K(tip)), Y)); turn(R, 'B_Neck', slerpR(np.repeat(np.eye(3)[None], n, 0), q, np.full(n, .35))); turn(R, 'B_Head', slerpR(np.repeat(np.eye(3)[None], n, 0), q, np.full(n, .65))); p = fk(R, root)
    ride = lambda s: ein(fr(R, S1), p0[ix[f'B_{s}_Hand']] - p0[S1]) + p[:, S1] - ein(fr(np.repeat(S0[None], n, 0), S1), p0[ix[f'B_{s}_Hand']] - p0[S1]) - p0[S1]
    for s, k in (('R', RH), ('L', LH)): hand_to(R, root, s, p0[ix[f'B_{s}_Hand']] + rel * ride(s) + K(k) * RM, (EP_R if s == 'R' else EP_L) if s == 'L' or poleR is None else elbow(R, root, p0[HR] + rel * ride('R') + K(k) * RM, keys(f, poleR, 1.)))
    hl_ = R[:, ix['B_L_Forearm']] @ S0[ix['B_L_Forearm']].T @ S0[ix['B_L_Hand']]
    if palmL == 'follow': R[:, ix['B_L_Hand']] = hl_
    else: palm(R, 'L', unit([-.55, .55, -.30]) if palmL is None else unit(keys(f, palmL, sig) * RM), tip=-10.)
    swing(R, unit(vkeys(f, blade, .5)) * RM); JAW[:] = [K(jaw)]; return R, root
def still(n, a, b=None): return dict(L=[(0, n - 1, STAND['L'])], R=[(0, n - 1, rolled(n, a, b))]), dict(L=np.zeros(n), R=np.zeros(n))
if wanted('Hit'):                                          # struck on the breast plate: thrown back out of the lunge, the skull whips after, the free arm flies up; the feet hold
    n = 24; R, root = own_pose(n, [(0, 0), (4, 10), (9, 6), (23, 0)], [(0, 0), (4, 24), (8, 18), (15, 2), (23, 0)], [(0, 0), (4, -27), (8, -21), (15, 3), (23, 0)], [(0, (0, 0, 0)), (4, (.015, -.085, .012)), (9, (.012, -.075, -.018)), (16, (0, .01, -.012)), (23, (0, 0, 0))],
        [(0, (0, 0, 0)), (5, (-.10, .10, .20)), (10, (-.06, .06, .10)), (18, (0, .01, 0)), (23, (0, 0, 0))], [(0, (0, 0, 0)), (5, (.16, .02, .22)), (10, (.10, .02, .12)), (18, (0, 0, -.01)), (23, (0, 0, 0))], [(0, C0), (5, (.45, .75, .45)), (10, (.52, .80, .20)), (18, C0), (23, C0)],
        level=[(0, 0), (3, -.12), (7, .30), (12, .06), (17, -.04), (23, 0)], tip=[(0, 0), (6, 9), (13, 2), (23, 0)], turn_=[(0, 0), (6, 10), (14, 0), (23, 0)], jaw=[(0, 0), (4, 9), (8, 4), (11, 10), (16, 0), (23, 0)], sig=.7, rel=.7); pl, kn = still(n, 5, 15); put('Hit', R, root, pl, knee=kn, left=SPREAD * 0 + CLAW)
if wanted('Fidget'):                                       # listens: the weight sinks back, the skull tips aside, the jaw claps twice, the sword comes up and rolls once in the fist
    n = 82; R, root = own_pose(n, [(0, 0), (22, -7), (55, -6), (81, 0)], [(0, 0), (24, -15), (40, -13), (58, 6), (81, 0)], [(0, 0), (22, -9), (55, -7), (81, 0)], [(0, (0, 0, 0)), (22, (-.02, -.05, .018)), (55, (-.02, -.045, .016)), (81, (0, 0, 0))],
        [(0, (0, 0, 0)), (24, (.02, .16, .16)), (34, (.02, .17, .19)), (52, (.0, .15, .15)), (81, (0, 0, 0))], [(0, (0, 0, 0)), (24, (.03, -.06, -.02)), (50, (.03, -.05, .0)), (81, (0, 0, 0))], [(0, C0), (12, (.45, .82, .30)), (24, (.20, .62, .76)), (33, (.02, .48, .88)), (42, (.34, .55, .76)), (52, (.42, .74, .52)), (66, (.56, .82, .02)), (81, C0)],
        level=[(0, 0), (16, .17), (38, .19), (54, .08), (81, 0)], tip=[(0, 0), (16, 10), (36, 11), (50, -6), (62, -4), (81, 0)], turn_=[(0, 0), (18, 9), (36, 10), (50, -12), (62, -8), (81, 0)], jaw=[(0, 0), (26, 0), (29, -10), (31, 6), (34, -11), (37, 5), (44, 0), (81, 0)], sig=1.0, rel=.6); pl, kn = still(n, 14, 64); grip_ = 1 - .0 * np.arange(n); put('Fidget', R, root, pl, knee=kn)
def boots_off():
    """The blow lifts him off his soles: ankles go straight (a boot is one stiff piece from here on) and both feet leave the ground by the frame at which the pieces go."""
    R, p = CL['DeathIn|R'], CL['DeathIn|p']; n = len(R); f = np.arange(n); e = ss(1, 8, f)
    for s, up, ahead in (('R', .125, .10), ('L', .035, .02)):
        t, c, a = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); l1, l2 = np.linalg.norm(p[0, c] - p[0, t]), np.linalg.norm(p[0, a] - p[0, c]); w = ss(2, 8, f)
        for i in range(n):
            h, k0, g_ = p[i, t], p[i, c].copy(), p[i, a] + w[i] * np.array([0, -ahead, up]); d = g_ - h; L = min(np.linalg.norm(d), (l1 + l2) * .995); u = unit(d); x = (l1 * l1 - l2 * l2 + L * L) / 2 / L; q = k0 - h; q = unit(q - u * (q @ u)); k = h + u * x + q * math.sqrt(max(l1 * l1 - x * x, 1e-9)); g_ = h + u * L
            for j, a0, a1, b0, b1 in ((t, h, k0, h, k), (c, k0, p[i, a], k, g_)): R[i, j] = minrot(unit(a1 - a0), unit(b1 - b0)) @ R[i, j]
            stiff = R[i, c] @ BR[c].T; toe = ix[f'B_{s}_Toe0']; ft = p[i, toe] - p[i, a]
            for j in (a, toe): R[i, j] = slerpR(R[i, j][None], (stiff @ BR[j])[None], e[i:i + 1])[0]
            p[i, c], p[i, a] = k, g_; p[i, toe] = g_ + R[i, a] @ BR[a].T @ (Bp[toe] - Bp[a])
if wanted('DeathIn'):                                      # the blow that kills him: hurled back, arms wide, the sword torn upwards; death_sim.py lets the pieces go from here
    n = 16; R, root = own_pose(n, [(0, 0), (6, 8), (15, 10)], [(0, 0), (5, 16), (15, 20)], [(0, 0), (5, -34), (9, -38), (15, -34)], [(0, (0, 0, 0)), (5, (.01, -.10, .02)), (9, (.01, -.13, -.03)), (15, (.0, -.14, -.12))],
        [(0, (0, 0, 0)), (3, (-.06, .16, .16)), (6, (-.16, .26, .58)), (9, (-.20, .20, .74)), (15, (-.22, .12, .70))], [(0, (0, 0, 0)), (6, (.24, .0, .38)), (9, (.28, -.04, .46)), (15, (.28, -.06, .40))], [(0, C0), (3, (.45, .80, .35)), (6, (.18, .55, .82)), (9, (.04, .22, .97)), (15, (.02, .15, .98))],
        level=[(0, 0), (3, -.10), (8, .55), (15, .45)], jaw=[(0, 0), (4, 12), (15, 12)], sig=.6, rel=.5, palmL='follow'); pl, kn = still(n, 4); put('DeathIn', R, root, pl, knee=kn, left=CLAW + ss(0, 6, np.arange(n))[:, None, None] * (SPREAD - CLAW)); boots_off(); rh = BR[None].copy(); fingers(rh, 'R', LIMP[None], base=np.zeros((5, 3))); fingers(rh, 'L', LIMP[None], base=np.zeros((5, 3)))
    o = np.load(P / 'work/before_panel2/death_in.npz'); print('DeathIn frames 5 on, off by mm', round(float(np.abs(CL['DeathIn|p'][5:] - o['p'][5:]).max() * 1000), 2)); CL['DeathIn|R'][5:], CL['DeathIn|p'][5:] = o['R'][5:], o['p'][5:]      # panel 2: only the first steps are new, the heap of death_sim.py (work/death_sim.npz) stays the accepted one: do not run death_sim.py again
    np.savez(P / 'work/death_in.npz', R=CL['DeathIn|R'], p=CL['DeathIn|p'], v=skin(rh, fk(rh, Bp[:1]))[0]); [CL.pop(x) for x in ('DeathIn|R', 'DeathIn|p')]
ROLL_L = [(0, 0), (9, 0), (12, -14), (14, -34), (16, -62), (18, -90), (20, -74), (22, -46), (25, -22), (28, -14), (45, -12)]
PIECES = dict(pelvis='B_Pelvis B_Spine B_Pelvis', trunk='B_Spine1 B_Neck B_L_Clavicle B_R_Clavicle Arrows ArrowsFlank', skull='B_Head B_Jaw', helmet='B_Helmet', armR='B_R_UpperArm', armL='B_L_UpperArm', thighR='B_R_Thigh', thighL='B_L_Thigh B_L_Knee B_L_Flap', bootR='B_R_Calf B_R_Knee B_R_Foot B_R_Toe0', bootL='B_L_Calf B_L_Foot B_L_Toe0')
if wanted('Death') and (P / 'work/death_sim.npz').exists():     # death_sim.py's pieces on the joints; the sword on its own throw: up, half a turn, point down into the ground, where it quivers and stands
    m_ = np.load(P / 'work/death_sim.npz'); din = np.load(P / 'work/death_in.npz'); cfg = json.loads((P / 'scripts/death.json').read_text()); go = {'*': cfg['release']}; F0_ = int(m_['F0']); E_, stop = cfg['end'], cfg['ease']; n = E_ + 1; f = np.arange(n, dtype=float); tau = np.where(f <= stop, f, stop + (f - stop) - (f - stop) ** 2 / (2 * (E_ - stop))) if stop < E_ else f; R = np.zeros((n, NJ, 3, 3)); p = np.zeros((n, NJ, 3)); own_ = {k: v.split() for k, v in PIECES.items()}
    for s in 'LR': own_['fore' + s] = [f'B_{s}_Forearm', f'B_{s}_ForearmTwist', f'B_{s}_Hand'] + [x for x in NM if x.startswith(f'B_{s}_Finger')]
    dR, dp = din['R'], din['p']; last = len(dR) - 1
    for k, js in own_.items():
        a = ix[js[0]]; M = np.concatenate([np.concatenate([dR[:F0_, a], dp[:F0_, a, :, None]], 2), m_[k]]); t0 = np.minimum(tau.astype(int), len(M) - 2); w = (tau - t0)[:, None]; Rk = slerpR(M[t0, :, :3], M[t0 + 1, :, :3], w[:, 0]); pk = M[t0, :, 3] * (1 - w) + M[t0 + 1, :, 3] * w; g_ = np.minimum(f, go.get(k, go['*'])).astype(int)
        for j in js: j = ix[j]; q = np.einsum('nij,nik->njk', dR[g_, a], dR[g_, j]); R[:, j] = Rk @ q; p[:, j] = pk + ein(Rk, np.einsum('nij,ni->nj', dR[g_, a], dp[g_, j] - dp[g_, a]))
    from scipy.interpolate import PchipInterpolator
    t = ix['B_L_Thigh']; R[:, t] = rv(unit(p[:, ix['B_L_Calf']] - p[:, t]) * np.radians(PchipInterpolator(*zip(*ROLL_L))(f))[:, None]) @ R[:, t]      # panel 2: the left thigh rolls with its shin while he falls (the knee twisted by 91 degrees); hip, knee and boot stay where they were
    x_ = np.arange(-4, n + 4, .1); o_ = (np.interp(f, x_, gaussian_filter1d(np.clip((x_ - 1) / 7, 0, 1), 7, mode='nearest')) * (f > 0))[:, None, None];      # evenly over frames 1 to 8: no finger turns more than 60 degrees in a frame
    e_ = ss(12, 22, f)[:, None, None]; fingers(R, 'R', (GRIP * (1 - o_) + OPEN_R * o_) * (1 - e_) + LIMP * e_, hold=1 - o_[:, 0, 0]); l_ = ss(0, 6, f)[:, None, None]; fingers(R, 'L', (CLAW * (1 - l_) + SPREAD * l_) * (1 - e_) + LIMP * e_, base=np.zeros((5, 3)))      # the sword hand opens before the sword leaves it, both hands end limp
    for j in range(NJ):
        if 'Finger' in NM[j]: p[:, j] = p[:, par[j]] + ein(R[:, par[j]], np.repeat(loc[j][None], n, 0))
    import fall; np.savez(P / 'work/tmp/fall_in.npz', R=R, p=p); fall.fly(R, p); [fall.settle(R, p, s) for s in 'LR']      # panel 2: helmet, skull and arms
    r0 = cfg['release']; q = cfg['sword_in'] * 1.0; hit_ = q; T_ = (hit_ - r0) / 30; x1, y1 = cfg['sword']; z1 = TIPY - .075; P0, P1 = dp[r0, SWD], np.array([x1, y1, z1]); t_ = np.clip((f - r0) / 30, 0, T_)[:, None]; v0 = (P1 - P0 + np.array([0, 0, 4.905]) * T_ ** 2) / T_; ps = P0 + v0 * t_ - np.array([0, 0, 4.905]) * t_ ** 2; axis = unit(np.asarray(cfg['sword_axis'], float))
    lean_ = Ro.from_rotvec(np.radians(cfg['sword_lean'])).as_matrix(); y0 = dR[r0, SWD][:, 1]; Yend = lean_ @ [0, 0, -1.]; u_ = (t_ / T_)[:, 0]; Q0 = dR[r0, SWD]; e0 = unit(axis - (axis @ y0) * y0); ang0 = 0.; an = math.pi * 1.0 * u_; d0 = np.stack([y0 * math.cos(a) + np.cross(e0, y0) * math.sin(a) for a in an]); d0 = unit(d0 + np.outer(u_ ** 2, Yend - d0[-1]))
    wob = np.where(f >= hit_, np.radians(5.) * np.exp(-(f - hit_) / 3.2) * np.cos((f - hit_) * 1.75 + math.pi / 2), 0); d0 = np.einsum('nij,nj->ni', rv(np.outer(wob, e0)), d0)
    for i in range(n):
        if i <= r0: R[i, SWD], p[i, SWD] = dR[i, SWD], dp[i, SWD]; prev = R[i, SWD]; continue
        prev = minrot(prev[:, 1], d0[i]) @ prev; R[i, SWD] = prev; tip_ = P1 + Yend * TIPY; p[i, SWD] = ps[i] if i < hit_ else tip_ - d0[i] * TIPY
    from scipy.interpolate import PchipInterpolator
    p[:, SWD] += np.outer(PchipInterpolator([0, 6, 7, 8, 9, 10, 11, 14, 20, hit_ - 2, n], [0, 0, .006, .020, .050, .095, .118, .130, .09, 0, 0])(f), dR[r0, HR][:, 2])      # the grip goes out through the open side of the hand
    fall.thumb(R, p, GRIP[0], OPEN_R[0], THUMB['R'][0])
    knees(R, 'L'); hang(R, p)
    PROP = {}; q = np.load(P / 'work/frozen/geo_Arrows.npz'); pn_ = np.array([str(x) for x in np.load(P / 'work/frozen/props_Arrows.npz')['parts']])[q['part']]
    for j, pre, dx in (('Arrows', 'High.', 0), ('ArrowsFlank', 'Flank.', 1.)): v_ = q['v'][np.unique(q['f'][np.array([x.startswith(pre) for x in pn_])])] - [dx, 0, 0]; PROP[j] = np.c_[v_[:, 0], v_[:, 2], -v_[:, 1]]
    lo = np.maximum(-skin(R, p)[..., 2].min(1), 0) * (f <= r0); p[..., 2] += np.maximum(gaussian_filter1d(lo, .8, mode='nearest'), lo)[:, None] * (f <= r0)[:, None]      # before the pieces go no sole dips into the ground
    A = skin(R, p); dm = W.argmax(1)                           # nothing in the ground: every piece (linked ones together) rises by what it sinks, softly
    for grp in (('pelvis', 'trunk', 'thighR', 'thighL', 'bootL'), ('armR', 'foreR'), ('armL', 'foreL'), ('bootR',), ('skull',), ('helmet',)):
        js = [ix[j] for k in grp for j in own_[k]]; lo = A[:, np.isin(dm, js), 2].min(1); lo = np.minimum(lo, np.min([(np.einsum('nab,vb->nva', R[:, ix[k]], v_) + p[:, ix[k]][:, None])[..., 2].min(1) for k, v_ in PROP.items()], axis=0)) if grp[0] == 'pelvis' else lo; need = np.maximum(.001 - lo, 0) * (f > r0); up = np.maximum(gaussian_filter1d(maximum_filter1d(need, 5), 1.2, mode='nearest'), need); p[:, js, 2] += up[:, None]; print('  raised mm', grp[0], (up[::4] * 1000).round().astype(int), 'at rest', round(need[-1] * 1000))
    hang(R, p); A = skin(R, p); z = A[..., 2]; low_ = z.min(1); print('death lowest mm per 3rd frame', (low_[::3] * 1000).round().astype(int)); CL['Death|R'], CL['Death|p'] = R, p
    sp = np.linalg.norm(np.diff(p[:, [ix[v[0]] for v in own_.values()] + [SWD]], axis=0), axis=2) * 30; print('fastest piece m/s per frame', sp.max(1).round(1)); INFO['Death'] = {'s': (n - 1) / 30, 'ends, widest m': np.abs(A[-1, :, :2]).max(0).round(2).tolist(), 'highest at the end': round(float(z[-1].max()), 2)}
    CL['Dead|R'], CL['Dead|p'] = np.repeat(R[-1:], 31, 0), np.repeat(p[-1:], 31, 0)
finish()
