"""The golem's clips: bodies from the library (keys in work/donors.txt), own keys for hips, chest and fists after the sprite, feet that stay where they stand (plant.py), calm head in the gaits (calm.py), what hangs from hang.py.
Writes work/clips.npz (30 fps, world matrices per joint). clips.py [name ...]: only these (Standing always); out=<file>: into another file (auditions)."""
import json, sys
from motion import *
import plant, calm, hang
FF = json.loads((P / 'scripts/fist.json').read_text()); FIST = np.array(FF['hinge']); THUMB['L'] = THUMB['R'] = np.array(FF['base']); THUMB['R'] = THUMB['L'] * [1, -1, -1]
OPEN = np.array([[4, 10, 12], [10, 22, 14], [14, 26, 16], [18, 28, 16], [20, 28, 16]], float)      # big half open hands
def closer(k=.55):                                         # the open hand: fingers closer together than the hand was modelled (swing at their bases, in the palm's plane, towards the middle finger)
    B = lambda n: Bp[ix['B_L_' + n]]; d = [unit(B(f'Finger{f}1') - B(f'Finger{f}')) for f in range(1, 5)]; w = unit(B('Finger2') - B('Hand')); n = np.cross(B('Finger1') - B('Finger4'), w); n = unit(n - w * (n @ w)); e = np.cross(n, w); a = [math.atan2(x @ e, x @ w) for x in d]; o = np.zeros((5, 3))
    for i in range(4): o[i + 1] = n * -(a[i] - a[1]) * k
    print('fingers closer by', [round(math.degrees(np.linalg.norm(x))) for x in o]); return o
SOFT = {'L': closer()}; SOFT['R'] = SOFT['L'] * [1, -1, -1]
SPREAD = np.array([[-6, 0, 2], [-6, 4, 2], [-4, 5, 3], [-2, 6, 3], [0, 8, 4]], float)
ein = hang.ein; CL, INFO, HD, CH = {}, {}, ix['B_Head'], ix['B_Spine2']; M_ = np.array([1., -1, 1])      # keys are written (left, ahead, up)
UL, FL = np.linalg.norm(loc[ix['B_R_Forearm']]), np.linalg.norm(loc[ix['B_R_Hand']])
FEET = plant.Planter(g, fk); STRIDE = json.loads((P / 'scripts/stride.json').read_text()); PUSH = dict(Walk2=(16., 6), Walking=(16., 6), Running=(6., 3), Sprint=(6., 3))
def curl(t, ks):                                           # (time, q): 0 half open, 1 fist, -1 spread
    """The thumb closes last and opens first: it comes to lie outside on the fingers, so it must not be there before them."""
    q = keys(t, ks, .8) if len(ks) > 1 else np.full(len(t), ks[0][1]); q = np.asarray(q); f = np.repeat(np.clip(q, 0, 1)[:, None], 5, 1); f[:, 0] = thumb_q(f[:, 0]); a = np.where(q[:, None, None] >= 0, OPEN + (FIST - OPEN) * f[..., None], OPEN + (SPREAD - OPEN) * np.maximum(-q, 0)[:, None, None]); return a, f
thumb_q = lambda q: ss(.55, 1., q)
def yaw_lean(R, j):
    q = fr(R, j); f = ein(q, -Y); u = ein(q, Z); a = np.arctan2(f[:, 0], -f[:, 1]); d = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); return a, np.arctan2((u * d).sum(1), u[:, 2])
def aim(R, n, yaw=None, lean=None, k=1.):                  # turns joint n and all it carries to face yaw (+ = right side forward) and lean forward (degrees); what else the donor does with it stays
    a, l = yaw_lean(R, ix[n]); y = a if yaw is None else a + k * (np.radians(yaw) - a); q = rv(np.outer(y, Z)) @ rv(np.outer(l * 0 if lean is None else k * (np.radians(lean) - l), X)) @ rv(np.outer(-a, Z)); turn(R, n, q)
def trunk(R, t, hips, chest, lean, hl=.25, sig=.8):        # the hips lead, the chest follows, the spine lies between; a statue bends in the waist only
    h, c, l = (keys(t, x, sig) for x in (hips, chest, lean)); aim(R, 'B_Pelvis', h, l * hl); aim(R, 'B_Spine', h * .6 + c * .4, l * .52); aim(R, 'B_Spine1', h * .3 + c * .7, l * .80); aim(R, 'B_Spine2', c, l)
def face(R, w=1., level=-.05, side=0., kn=.35):            # eyes on the victim: neck and head share the turn
    n = len(R); lv = np.broadcast_to(level, n); w = np.broadcast_to(w, n)
    for nm, k in (('B_Neck', kn), ('B_Head', 1.)): f = ein(fr(R, HD), -Y); turn(R, nm, rv(np.array([Ro.from_matrix(minrot(x, unit([x[0] * side, -1, l]))).as_rotvec() for x, l in zip(f, lv)]) * (k * w)[:, None]))
ROLL = lambda R, n, a: turn(R, n, rv(np.outer(np.radians(a), Y)))
def square(R, k=.85):                                       # both shoulders at one height: takes the donor's side tilt out of the chest, spread over the spine
    for nm, w in (('B_Spine', .35), ('B_Spine1', .5), ('B_Spine2', k)):
        x = ein(fr(R, ix[nm]), X); a = np.arcsin(np.clip(x[:, 2], -1, 1)); ax = np.stack([x[:, 1], -x[:, 0], 0 * a], 1); turn(R, nm, rv(unit(ax) * (-a * w)[:, None]))
def upright(R, k=1.):                                      # takes the side tilt out of the head
    u = ein(fr(R, HD), Z); a = np.arctan2(u[:, 0], u[:, 2]); turn(R, 'B_Head', rv(np.outer(-a * k, Y)))
def hand_to(R, root, s, pos, pole, w=1., lift=0.):         # an arm by its wrist: pos (n,3) in the room, the elbow towards pole
    n = len(R); p = fk(R, root); Q = R.copy(); o = p[:, ix[f'B_{s}_UpperArm']]; v = pos - o; l = np.linalg.norm(v, axis=1); m = (UL + FL) * .985; q = m - .022 * np.logaddexp(0, (m - l) / .022); pos = o + v * (np.minimum(q, l) / l)[:, None]
    two(Q, p, s, 'arm', pos, steady(pos - o, np.broadcast_to(pole, (n, 3)).astype(float), 1.2)); js = [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')]; Q[:, js[2]] = Q[:, js[1]] @ BR[js[1]].T @ BR[js[2]] @ rv(np.outer(np.radians(lift) * np.ones(n), Y))
    for i in js: R[:, i] = slerpR(R[:, i], Q[:, i], np.broadcast_to(w, n))
def palm(R, s, to, w=1., tip=0.):                          # rolls the hand about the forearm so that the palm looks towards `to`; tip: bent back (+)
    j, h = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; n = len(R); F = -R[:, j][:, :, 0]; N = np.broadcast_to(np.asarray(to, float), (n, 3)); N = unit(N - (N * F).sum(1)[:, None] * F); t = np.broadcast_to(np.radians(tip), n)[:, None]; F2 = F * np.cos(t) - N * np.sin(t); N2 = N * np.cos(t) + F * np.sin(t)
    X2 = -F2; S = PALM[s]; Z2 = N2 * S[1]; Y2 = np.cross(Z2, X2); Q = np.stack([X2, Y2, Z2], -1) @ S[0]; R[:, h] = slerpR(R[:, h], Q, np.broadcast_to(w, n)); return R
def palms():
    """Which way the palm looks in the hand joint's own frame: from the bases of the index and little finger and the thumb."""
    o = {}
    for s in 'LR':
        h = ix[f'B_{s}_Hand']; q = BR[h].T; a, b, w = (q @ (Bp[ix[f'B_{s}_{x}']] - Bp[h]) for x in ('Finger1', 'Finger4', 'Finger2')); w = w / np.linalg.norm(w); n = np.cross(a - b, w); n = n - w * (n @ w); n /= np.linalg.norm(n); th = q @ (Bp[ix[f'B_{s}_Finger02']] - Bp[h])
        tip = q @ rv(BR[ix[f'B_{s}_Finger2']] @ Y * 1.) @ (Bp[ix[f'B_{s}_Finger21']] - Bp[ix[f'B_{s}_Finger2']]); n = n * np.sign(tip @ n)      # closing the fingers goes towards the palm
        x = -w; z = n; o[s] = (np.stack([x, np.cross(z, x), z], -1).T, 1.)
    return o
PALM = palms(); follow_hand = lambda R: [R.__setitem__((slice(None), k), R[:, par[k]] @ BR[par[k]].T @ BR[k]) for s in 'LR' for k in KIDS[ix[f'B_{s}_Hand']]]
mix = lambda a, b, w: a * (1 - np.reshape(w, (-1, 1))) + b * np.reshape(w, (-1, 1))
def calm_toes(R, plan, loop, off=(.72, .42, .16)):
    """In the air the toes follow the foot softly instead of flicking; on the ground they stay as planted."""
    n = len(R); m = n - 1 if loop else n
    for s in 'LR':
        F, O = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; q = R[:, F] @ BR[F].T; v = Ro.from_matrix(q.transpose(0, 2, 1) @ R[:, O] @ BR[O].T).as_rotvec(); air = np.ones(n)
        for c in (plan or {}).get(s, ()): i = np.arange(c[0], c[1] + 1); air[i % m if loop else i[i < n]] = 0
        if loop: air[-1] = air[0]
        v0 = v.copy()
        for c in (plan or {}).get(s, ()):
            for e, d, ws in ((c[1], 1, off), (c[0], -1, (.60, .22))):
                for i, k in enumerate(ws, 1):
                    f = e + d * i
                    if loop: f %= m; v[f] = v[f] + k * (v0[e % m] - v0[f])
                    elif 0 <= f < n: v[f] = v[f] + k * (v0[e] - v0[f])
        if loop and air.any():                             # gaits: off the ground they are straight again within three frames, and straight when they land
            e = plan[s][0]; b = v0[e[1] % m].copy(); v[air > 0] = 0
            for i, k in enumerate((.55, .2, .05), 1): v[(e[1] + i) % m] = b * k
        if loop: v[-1] = v[0]
        w = np.minimum(smooth_t(air, .8, loop), air)[:, None] * (0 if loop else .5); R[:, O] = q @ rv(v + w * (smooth_t(v, 1.8, loop) - v)) @ BR[O]
def put(name, R, root, plan=None, loop=False, left=None, right=None, knee=None, dress=True):
    n = len(R); o = (np.repeat(OPEN[None], n, 0), np.zeros((n, 5)))
    if plan: R, root = FEET.apply(name, R, root, plan, STRIDE[name] / (n - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=10 if name in ('Walking', 'Walk2') else plant.FADE, knee=knee)
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)
    calm_toes(R, plan, loop)
    for s, c in (('L', left or o), ('R', right or left or o)): fingers(R, s, c[0], base=c[1][..., None] * THUMB[s] + (1 - c[1])[..., None] * SOFT[s])
    rolls(R); d = None
    if loop: R[-1], root[-1] = R[0], root[0]
    d = hang.dress(R, root, loop, name) if dress and not ARGS.get("bare") else halves(R)
    if loop: R[-1], root[-1] = R[0], root[0]
    p = fk(R, root)
    if d and dress and not ARGS.get('bare'):
        for j, q in hang.POS.items(): p[:, j] = q
    if loop: p[-1] = p[0]
    CL[name + '|R'], CL[name + '|p'] = R, p; z = skin(R, p)[..., 2]; js = ('B_Pelvis', 'B_Spine2', 'B_Head', 'B_R_Hand', 'B_L_Hand'); st = np.linalg.norm(np.diff(p[:, [ix[x] for x in js]], axis=0), axis=2) * 1000
    INFO[name] = {'s': round((n - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis chest head RH LH': st.max(0).round().astype(int).tolist(), 'wrist deg': (int(bend(R, 'R').max()), int(bend(R, 'L').max())), 'hang': d}
ONLY = [a for a in sys.argv[1:] if '=' not in a]; OUT = next((a[4:] for a in sys.argv if a.startswith('out=')), str(P / 'work/clips.npz')); wanted = lambda k: not ONLY or k in ONLY; ARGS = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
# --- standing: the sprite's stand: left foot ahead, knees bent, both arms off the body and forward, big hands half open; one slow breath
T = 3.2; n = 97; t = np.linspace(0, T, n); R = np.repeat(BR[None], n, 0); w_ = 2 * math.pi * t / T; br, sway = np.sin(w_), np.sin(w_ - 1.2) - math.sin(-1.2); o_ = np.ones(n); root = np.repeat(Bp[:1], n, 0)
LEAN = 3.; b2 = np.sin(w_ - .7) - math.sin(-.7); FX = {'L': (.022, -.135, 1.), 'R': (-.022, .165, -14.)}; STAND = {s: (Bp[ix[f'B_{s}_Toe0'], 0] + x, Bp[ix[f'B_{s}_Toe0'], 1] + y, math.radians(a)) for s, (x, y, a) in FX.items()}
aim(R, 'B_Pelvis', -5 * o_, 1 * o_); ROLL(R, 'B_Pelvis', .4 * sway); aim(R, 'B_Spine', -4 * o_, 1 * o_ - .4 * br); aim(R, 'B_Spine1', -2 * o_, 2 * o_ - .6 * br); aim(R, 'B_Spine2', -1 * o_ + .5 * sway, LEAN * o_ - 1.0 * br); ROLL(R, 'B_Spine2', -.3 * sway); face(R, 1., -.04); upright(R)
root += np.stack([.006 * sway, 0 * t - .012, -.048 - .003 * (1 - np.cos(w_))], 1); EP = {'L': (.27, .66, -.58), 'R': (-.24, .66, -.58)}
WR = {'R': (-.392, .240, .955), 'L': (.410, .150, .872)}; bb = np.outer(b2, [0, .004, .006]); TS = {'L': -4., 'R': 8.}; NS = {'L': (.85, .10, -.45), 'R': (.72, .05, -.65)}
for s, k in (('L', 1), ('R', -1)): hand_to(R, root, s, np.array(WR[s]) * M_ + bb * [k * .4, -1, 1], unit(EP[s])); palm(R, s, unit(np.array(NS[s]) * [-k, -1, 1]), tip=TS[s])
for s in 'LR':                                             # both feet flat, knees a little bent
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): R[:, ix[f'B_{s}_{x}']] = (np.eye(3) if x in ('Foot', 'Toe0') else rv(Z * math.radians(15 if s == 'L' else -15)) @ rv([-.25 if x == 'Thigh' else .25, 0, 0])) @ BR[ix[f'B_{s}_{x}']]
put('Standing', R, root, dict(L=[(0, n - 1, STAND['L'])], R=[(0, n - 1, STAND['R'])]), True, knee=dict(L=4 * o_, R=8 * o_)); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); SL, SR = STAND['L'], STAND['R']; HP0 = {s: CL['Standing|p'][0, ix[f'B_{s}_Hand']] * M_ for s in 'LR'}
def ends(R, root, t, a=.14, b=.30):                        # begins and ends in the standing pose
    w = np.maximum(1 - ss(0, a, t), ss(t[-1] - b, t[-1], t)); 
    for i in range(NJ): R[:, i] = slerpR(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
def once(src, warp):
    c = load(src); T = warp[-1][0]; n = round(T * 30) + 1; t = np.linspace(0, T, n); s = np.interp(t, *zip(*warp)); s = gaussian_filter1d(s, .8, mode='nearest'); s[0], s[-1] = warp[0][1], warp[-1][1]; R, root = sample(c, s); root[:, :2] += s0[:2] - root[0, :2]; follow_hand(R); return R, root, t
STAY = lambda n: dict(L=[(0, n - 1, SL)], R=[(0, n - 1, SR)])
exec((P / 'scripts/clips_moves.py').read_text())
np.savez_compressed(OUT, **({**dict(np.load(OUT).items()), **CL} if ONLY and Path(OUT).exists() else CL))
for k, v in INFO.items(): print(k, v)
