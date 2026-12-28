"""The other clips -> work/clip_<name>.npz and work/clips.npz (film): Standing, Walk, Run, Hit, Death, Dead, Fidget. clips.py [names] [noclear]
Poses in px read off the sprite (his left, forwards, up), walk and run on the donors' legs and trunk, bow with a solved hand in every one."""
import os, sys
from solve import *
from clear import push, widen, SGN
import stride
STAND = dict(HIP=(.5, 7, 100), LA=(24, 5, 12.45), RA=(-16, -29, 12.6), GR=(48.5, 21.5, 117), AX=(30, 58, 149), FI=(-34.2, 13.6, 97), EL=(-39.4, -14, 132), ELL=(26, -1, 128), LK=(22, 29, 57), RK=(-14, 8, 56), PEL=-12, CH=-10, LEAN=9, ROLL=0, HY=2, HP=0, HR=0, FY=-12, FP=0, LY=14, LP=0, BK=(-.375, -.927, 0), PL=.35, OP=.45)
RIFT = (0., 0.)
def poses(T, rows, N, loop=False, sig=.8, own={}):         # rows: dicts of changes against the stand; missing entries stay at the last given value
    cur, seq = dict(STAND), []
    for r in rows: cur = {**(STAND if r == 'stand' else cur), **({} if r == 'stand' else r)}; seq.append(dict(cur))
    out = {}
    for k in STAND:
        a = [s[k] for s in seq]; v = np.ndim(a[0]) == 0 or k in ('AX', 'BK'); q = track(own.get(k, T), a, N, sig=sig, deg=v, loop=loop); out[k] = q * [1, -1, 1] if k in ('AX', 'BK') else q
    return out
def build(name, q, extra=None, nock=None, lift=False):
    N = len(q['HIP']); HIP = q['HIP'] + (extra['hip'] if extra else 0)
    for it in range(4 if lift else 1):
        R, root = trunk(N, HIP, q['PEL'], q['CH'], q['LEAN'], q['ROLL'], PL=q['PL'], extra=extra); head(R, q['HY'], q['HP'], q['HR']); err = legs(R, root, q['LA'], q['RA'], q['LK'], q['RK'], rz(q['LY']) @ rx(q['LP']), rz(q['FY']) @ rx(q['FP'])); p = fk(R, root)
        if lift: v = skin(R, p, TRUNK)[..., 2].min(1); up = np.maximum(-v, 0); HIP = HIP + np.maximum(up, gaussian_filter1d(up, 1.2))[:, None] * [0, 0, 1]
    if lift: HIP = HIP - down(SINK, N)[:, None] * [0, 0, 1]; q['RA'] = q['RA'] - down(HEEL, N)[:, None] * [0, 0, 1]; R, root = trunk(N, HIP, q['PEL'], q['CH'], q['LEAN'], q['ROLL'], PL=q['PL'], extra=extra); head(R, q['HY'], q['HP'], q['HR']); err = legs(R, root, q['LA'], q['RA'], q['LK'], q['RK'], rz(q['LY']) @ rx(q['LP']), rz(q['FY']) @ rx(q['FP']))
    return finish(name, R, root, q, err, nock)
# panel 3, 26: the control body's back is thicker than the real cloth: millimetres by which hips (SINK) and right ankle (HEEL) go lower than it allows, frame: mm
SINK, HEEL = (eval(os.environ.get(*x)) for x in (('SINK', '{0: 0, 8: 0, 10: 11, 11: 38, 12: 60, 13: 48, 14: 41, 15: 34, 16: 27.5, 18: 21.5, 20: 18, 24: 15, 28: 12.5, 32: 11, 36: 12, 42: 12}'), ('HEEL', '{0: 0, 3: 2, 6: 16, 8: 29, 9: 34, 10: 39.5, 11: 49, 12: 46, 14: 16, 17: 0, 42: 0}')))
def down(k, N): return PchipInterpolator(list(k), list(k.values()))(np.arange(N)) / 1000
TRUNK = np.isin(W.argmax(1), [ix[k] for k in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head', 'B_L_Thigh', 'B_R_Thigh')])
def finish(name, R, root, q, err, nock=None):
    SGN.clear()
    N = len(R); gr, fi, tw = q['GR'].copy(), q['FI'].copy(), np.zeros(N); loop = np.abs(gr[0] - gr[-1]).max() < 1e-6 and name in ('Walk', 'Run', 'Standing')
    for it in range(16):                                   # into reach, out of the body, string off the arm
        Rb = bowframe(q['AX'], q['BK']); Rb = Rb @ rz(np.degrees(tw)); p, e2 = arms(R, root, gr, Rb, fi, q['EL'], q['ELL'], open_=q['OP'], wristL=q.get('WL', .75), sig=0 if loop else 1.8); s = string(R, p, Rb, gr, rests(N)); sh = p[:, [ix['B_L_UpperArm'], ix['B_R_UpperArm']]]; ps, tn = push(R, p, s)
        a = gr + unit(sh[:, 0] - gr) * widen(e2['L'] * 1.05)[:, None]; short = e2['L'].max(); fi = fi + unit(sh[:, 1] - fi) * widen(e2['R'] * 1.05)[:, None]
        if short < .002 and not ps.any() and not tn.any(): break
        if loop: ps[0] = ps[-1] = (ps[0] + ps[-1]) / 2
        else: k_ = np.arange(N); win = ss(0, 2.4, k_) * (1 if name == 'Death' else 1 - ss(N - 5, N - 1, k_)); ps = ps * win[:, None]; tn = tn * win                  # first (and last) frame stay the stand's
        gr = a + widen(ps) * .7; gr[:, 2] = np.maximum(gr[:, 2], q['GR'][:, 2] - .03); tw = tw + widen(tn) * .7
        if not loop: gr = q['GR'] + (gr - q['GR']) * win[:, None]; tw = tw * win
        if loop: gr[0] = gr[-1] = (gr[0] + gr[-1]) / 2; tw[0] = tw[-1] = (tw[0] + tw[-1]) / 2
    if name in TURN:                                        # panel 3: the cords stay beside the forearm, which is a little thicker now: degrees by which the bow turns in the hand
        tw = tw + np.radians(PchipInterpolator(*map(list, (TURN[name].keys(), TURN[name].values())))(np.arange(N))); Rb = bowframe(q['AX'], q['BK']) @ rz(np.degrees(tw)); p, e2 = arms(R, root, gr, Rb, fi, q['EL'], q['ELL'], open_=q['OP'], wristL=q.get('WL', .75), sig=1.8); s = string(R, p, Rb, gr, rests(N))
    if name == 'Death':                                     # the bow comes to lie on the floor: not above it, not in it
        for _ in range(4):
            zb = skin(R, p, None, s)[:, BOWV, 2].min(1); k_ = np.arange(N); gr[:, 2] += widen(np.where(k_ >= 36, .001 - zb, np.maximum(.001 - zb, 0))[:, None])[:, 0] * ss(0, 6, k_); gr[37:, 2] = gr[37:, 2] * .5 + gr[37:, 2].mean() * .5
            Rb = bowframe(q['AX'], q['BK']) @ rz(np.degrees(tw)); p, e2 = arms(R, root, gr, Rb, fi, q['EL'], q['ELL'], open_=q['OP'], wristL=q.get('WL', .75), sig=1.8); s = string(R, p, Rb, gr, rests(N))
    if name == 'Hit':                                       # the string passes the forearm between two frames, not in one
        k_ = np.arange(N); tw = tw + np.radians(HTW) * np.exp(-((k_ - HTF) / HTS) ** 2) * ss(0, 3, k_); Rb = bowframe(q['AX'], q['BK']) @ rz(np.degrees(tw)); p, e2 = arms(R, root, gr, Rb, fi, q['EL'], q['ELL'], open_=q['OP'], wristL=q.get('WL', .75), sig=1.8); s = string(R, p, Rb, gr, rests(N))
    print(f"{name}: settled after {it + 1} rounds, bow moved up to {np.linalg.norm(gr - q['GR'], axis=1).max() * 1000:.0f} mm, turned {np.degrees(np.abs(tw).max()):.0f} deg"); q['GR'] = gr; err = {**err, **e2}
    report(name, R, p, err); z = skin(R, p, None, s)[..., 2]; b = np.arange(len(V)) >= (g['piece'] >= 0).sum(); print(f'  lowest point: body {z[:, ~b].min() * 1000:.0f} mm at frame {z[:, ~b].min(1).argmin()}, bow {z[:, b].min() * 1000:.0f} mm at frame {z[:, b].min(1).argmin()}'); np.savez(P / f'work/clip_{name}.npz', R=R, p=p, s=s, op=q['OP']); OUT[name] = (R, p, s); return R, p, s
def life(q, key, T, N, k=1.):                              # the donor's breathing on top of our stand
    c = load(key); R, root = sample(c, np.linspace(0, c['t'][-1], N)); d = root - root[0]; d = d - np.linspace(0, 1, N)[:, None] * d[-1]; q['HIP'] = q['HIP'] + d * k; Q = Ro.from_matrix(R[:, ix['B_Spine2']]); e = (Q * Q[0].inv()).as_rotvec(); e = e - np.linspace(0, 1, N)[:, None] * e[-1]; return {'hip': np.zeros((N, 3)), 'pel': e * 0, 'chest': e * k}
def standing():
    N = 61; w = np.sin(np.linspace(0, 2 * np.pi, N)); w2 = np.sin(np.linspace(0, 2 * np.pi, N) - .8) + math.sin(.8); q = poses([0, 2.], ['stand', 'stand'], N); x = life(q, 'sta_e', 2., N)
    q['LEAN'] = q['LEAN'] + .9 * w2 - 0; q['CH'] = q['CH'] + 1.6 * w; q['HY'] = q['HY'] - 2.2 * w; q['HP'] = q['HP'] - .8 * w2; q['GR'] = q['GR'] + np.stack([.003 * w, -.004 * w2, -.007 * w2], 1); q['AX'] = q['AX'] + np.stack([2 * w2, 2.5 * w, 0 * w], 1); q['FI'] = q['FI'] + np.stack([-.004 * w2, .006 * w, -.006 * w2], 1); return build('Standing', q, x)
def wrot(A, sg): M = Ro.from_matrix(A[:-1]).mean(); v = (M.inv() * Ro.from_matrix(A[:-1])).as_rotvec(); q = (M * Ro.from_rotvec(gaussian_filter1d(v, sg, axis=0, mode='wrap'))).as_matrix(); return np.concatenate([q, q[:1]])
def onehump(y, sg=1.):
    """A swing has one acceleration and one braking: the forward speed of every swing becomes one-peaked (pooled neighbours, so the way stays the same), then lightly smoothed."""
    v = -np.diff(y); n = len(v); k = int(np.argmin(gaussian_filter1d(v, 1.5, mode='wrap'))); v = np.roll(v, -k); base = np.median(np.sort(v)[:n // 3]); on = np.nonzero(v > base + .25 * (v.max() - base))[0]; a, b = on[0], on[-1] + 1
    def pava(x):
        o = []
        for q in x:
            o.append([q, 1])
            while len(o) > 1 and o[-2][0] > o[-1][0]: s, m = o.pop(); t, l = o.pop(); o.append([(s * m + t * l) / (m + l), m + l])
        return np.concatenate([np.full(m, s) for s, m in o])
    w = v[a:b]; c = min(range(1, len(w)), key=lambda c: ((np.concatenate([pava(w[:c]), pava(w[c:][::-1])[::-1]]) - w) ** 2).sum()); v[a:b] = np.concatenate([pava(w[:c]), pava(w[c:][::-1])[::-1]]); v = np.roll(gaussian_filter1d(v, sg, mode='wrap'), k); q = np.concatenate([[0], -np.cumsum(v)]); q += np.linspace(0, 1, n + 1) * ((y[-1] - y[0]) - q[-1]); return q - q[:-1].mean() + y[:-1].mean()
def gait(name, key, T, ph, bow, glove, low=0., osc=.6, up=.8, lean=0., bend=0., foot=None):
    """Donor legs and trunk; bow: 8 px rows (grip l,f,u, axis l,f,u) starting where the bow hand is foremost, at donor phase ph; glove the same."""
    N = round(T * 30) + 1; c = load(key); R, root = sample(c, np.linspace(0, c['t'][-1], N)); u = np.linspace(0, 1, N); root = root - u[:, None] * (root[-1] - root[0]) * [1, 1, 0]; R, root = stride.close(R, root); p = fk(R, root); floor(R, p); m = p[:, 0].mean(0); shift = np.array([m[0], m[1], 0]); p = p - shift; root = p[:, 0].copy(); m = root.mean(0)
    L, Rr, LK, RK = (p[:, ix[k]].copy() for k in ('B_L_Foot', 'B_R_Foot', 'B_L_Calf', 'B_R_Calf')); mid = (L[:-1, 1].mean() + Rr[:-1, 1].mean()) / 2
    wr = lambda a, sg: np.concatenate([(q_ := gaussian_filter1d(a[:-1], sg, axis=0, mode='wrap')), q_[:1]])
    for a in (L, Rr, LK, RK): a[:] = wr(a, 1.0)
    for a in (LK, RK): a[:, 1] -= .25
    FT = [stride.feet(s_, N, donor=a, **{k_: v_ for k_, v_ in foot.items() if k_ not in 'LR'}, **foot[s_]) for s_, a in (('L', L), ('R', Rr))]
    root = m + (root - m) * [osc, osc, up] - [0, 0, low * PX]
    for j in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2'):
        i = ix[j]; Q = Ro.from_matrix(R[:, i]); M = Q[:-1].mean(); R[:, i] = rx(np.full(N, -lean * dict(B_Pelvis=.2, B_Spine=.5, B_Spine1=.8, B_Spine2=1.)[j])) @ (M * Ro.from_rotvec((M.inv() * Q).as_rotvec() * osc)).as_matrix()
    for s in 'LR': i = ix[f'B_{s}_Clavicle']; R[:, i] = R[:, ix['B_Spine2']] @ BR[i]
    head(R, 1.2 * np.sin(2 * np.pi * u), -bend + 1.1 * np.sin(4 * np.pi * u + 1), None); k = lambda rows, **kw: track((np.arange(len(rows) + 1) / len(rows) * T), rows, N, loop=True, sig=.6, **kw); roll = lambda a: np.concatenate([np.roll(a[:-1], round(ph * (N - 1)), 0), np.roll(a[:-1], round(ph * (N - 1)), 0)[:1]])
    B = np.array(bow, float); q = dict(GR=roll(k(B[:, :3])), AX=roll(k(B[:, 3:], deg=True)) * [1, -1, 1], BK=np.tile([[0., 1, 0]], (N, 1)), FI=roll(k(glove)), OP=np.full(N, .35))
    for it in range(12):                                   # hips as high as the legs reach, eased over the neighbours
        err = legs(R, root, FT[0][0], FT[1][0], LK, RK, FT[0][1], FT[1][1]); e_ = np.maximum(err['Lleg'], err['Rleg'])
        if e_.max() < .0004: break
        a = widen(np.concatenate([e_[:-1]] * 3)[:, None] * 1.4)[:, 0][N - 1:2 * N - 1]; a[-1] = a[0]; root = root - a[:, None] * [0, 0, 1]
    R[:, ix['B_L_Toe0']], R[:, ix['B_R_Toe0']] = FT[0][2], FT[1][2]; p = fk(R, root); print(f'{name}: hips settled after {it} rounds, on the ground L', np.nonzero(FT[0][3])[0].tolist(), 'R', np.nonzero(FT[1][3])[0].tolist())
    sh = p[:, ix['B_L_UpperArm']]; q['ELL'] = (sh + q['GR']) / 2 + np.array([.05, .20, -.02]); sh = p[:, ix['B_R_UpperArm']]; q['EL'] = (sh + q['FI']) / 2 + np.array([-.07, .22, -.03]); return finish(name, R, root, q, err)
MIDK = .8; FOOT_ = [np.isin(W.argmax(1), [ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']]) for s in 'LR']
def wheels(t, b, l):                                       # sprite: top and bottom wheel in the side view -> grip and axis
    m = (np.array(t, float) + b) / 2; d = np.array(t, float) - b; n = np.array([d[1], -d[0]]) / np.hypot(*d) * 21; return [l, m[0] + n[0], m[1] + n[1], 0, *d]
WALK = [wheels(t, b, l) for t, b, l in (((82, 172), (-27, 55), 47), ((82, 172), (-40, 66), 47), ((79, 165), (-65, 87), 48), ((70, 150), (-82, 97), 48), ((57, 147), (-87, 91), 48), ((70, 153), (-82, 97), 48), ((79, 168), (-63, 90), 48), ((82, 173), (-40, 69), 47))]
def walk(): return gait('Walk', 'wal_c', float(os.environ.get('WT', 1.2)), 0., WALK, [(-36, -28, 103), (-37, -20, 101), (-38.5, 5, 99), (-35.5, 36, 104), (-31, 54, 112), (-31, 45, 109), (-35, 16, 100), (-37, -16, 100)], low=5, osc=.56, up=.55, lean=-6, bend=5, foot=dict(stride=1.36, clear=float(os.environ.get('WC', .02)), D=22, pits=(14, -48), L=dict(strike=19, y0=-.335, x0=.092, yaw=9), R=dict(strike=1, y0=-.335, x0=-.112, yaw=-9)))
def run():
    w = [(1 - .5) * np.array(WALK[2]) + .5 * np.array(x) for x in WALK]; w = [[50, x[1] + 6, x[2] + 3, 0, *x[4:]] for x in w]; return gait('Run', 'run_a', float(os.environ.get('RT', .90)), .34, w, [(-40, -20, 106), (-41, -14, 103), (-38, 12, 102), (-32, 44, 112), (-27, 60, 124), (-28, 52, 118), (-34, 24, 104), (-39, -10, 103)], low=float(os.environ.get('RL', -7)), osc=.65, up=float(os.environ.get('RU', .09)), lean=float(os.environ.get('RN', 2)), bend=2, foot=dict(stride=2.34, D=float(os.environ.get('RD', 7)), pits=(9, float(os.environ.get('RP', -50))), swing=-68, down=.22, rise=float(os.environ.get('RR', .42)), keys=eval(os.environ.get('RKEYS', '[(.26, .40, .43), (.50, .10, .45), (.76, -.30, .30)]')), L=dict(strike=22.5, y0=float(os.environ.get('RY', -.29)), x0=.075, yaw=6), R=dict(strike=9, y0=float(os.environ.get('RY', -.29)), x0=-.075, yaw=-6)))
def hit():
    HG, HA = (float(x) for x in os.environ.get('HN', '0 8').split())                 # rack of arrows clear of the left breeches at the doubling up
    T = [0, .10, .20, .33, .47, .61, .74, .87]; N = 27; q = poses(T, ['stand', dict(HIP=(1, -8, 76), BK=(.3, -.95, 0), CH=-8, PEL=-10, LEAN=25, ROLL=6, HY=-14, HP=16, GR=(37 + HG, 31, 104), AX=(-10 - HA, 53, 150), FI=(-68, -48, 138), EL=(-54, -40, 146), ELL=(44, -6, 98), LK=(24, 38, 53), RK=(-34, 12, 48), OP=.9, PL=.5),
        dict(HIP=(2, -16, 70), CH=12, PEL=-4, LEAN=37, ROLL=12, HY=6, HP=28, GR=(14 + HG * .6, 36, 95), AX=(-110 - HA * .5, 14, 118), BK=(0, -.85, .45), FI=(-42, -92, 84), EL=(-58, -72, 118), ELL=(38, -8, 92), LK=(24, 33, 50), RK=(-36, 6, 42)),
        dict(HIP=(1, -17, 71), CH=-6, LEAN=30, ROLL=4, HY=-16, HP=17, GR=(22, 30, 90), AX=(-150, 26, 62), BK=(0, -.6, .8), FI=(-42, -76, 66), EL=(-60, -64, 106), ELL=(44, -10, 92), OP=.7),
        dict(HIP=(-1, -14, 78), CH=-26, PEL=-12, LEAN=11, ROLL=-7, HY=-24, HP=2, GR=(47, 6, 84), AX=(-80, 134, 40), BK=(-.4, -.25, .85), FI=(-52, -14, 78), EL=(-56, -36, 104), ELL=(48, -28, 102), LK=(24, 33, 58), OP=.5),
        dict(HIP=(0, -9, 86), CH=-12, LEAN=-7, ROLL=0, HY=0, HP=-16, GR=(50, -14, 88), AX=(-6, 150, 60), BK=(-.2, -.4, .85), FI=(-46, 9, 86), EL=(-46, -26, 110), ELL=(44, -34, 112), LK=(23, 32, 61)),
        dict(HIP=(0, -2, 93), CH=-10, LEAN=-6, HP=-9, GR=(50, 4, 99), AX=(10, 112, 115), BK=(-.1, -.8, .5), FI=(-38, 12, 90), EL=(-40, -20, 118), ELL=(36, -22, 120), LK=(22, 31, 60), PL=.4), 'stand'], N, own={k: [0, .13, .235, .36, .49, .63, .75, .87] for k in ('FI', 'EL')}); return build('Hit', q, momentum('hit_a', T, [0, .10, .20, .34, .47, .62, .78, .95], N, .5))
def death():
    DH, DY_ = (float(x) for x in os.environ.get('DHY', '15 0').split())          # neck back until the hood rests on the ground
    T = [0, .10, .27, .48, .66, .86, 1.06, 1.20, 1.4]; N = 43; q = poses(T, ['stand', dict(HIP=(0, -8, 84), BK=(.3, -.95, 0), LEAN=26, HP=22, ROLL=4, GR=(38, 28, 112), AX=(-14, 40, 156), ELL=(48, -6, 108), FI=(-62, -44, 136), EL=(-54, -36, 146), LK=(18, 40, 58), RK=(-26, 14, 52), LA=(20, 14, 16), OP=.9, PL=.6),
        dict(HIP=(0, -16, 50), LEAN=52, HP=46, HY=-10, CH=-8, PEL=-12, ROLL=0, GR=(22, 14, 112), AX=(-44, -46, 146), BK=(0, -.85, -.5), FI=(-46, -92, 66), EL=(-50, -72, 98), ELL=(40, -14, 86), LA=(2, 70, 60), RA=(-17, 8, 16), LK=(10, 34, 92), RK=(-24, 34, 58), LP=30, FP=0, PL=.8),
        dict(HIP=(0, -8, 18), LEAN=84, HP=62, HY=-14, CH=-6, PEL=-14, GR=(6, -36, 88), AX=(-70, -138, 34), BK=(.15, 0, -1), FI=(-50, -100, 30), EL=(-50, -84, 48), ELL=(34, -18, 56), LA=(-14, 64, 84), RA=(-24, 80, 26), LK=(2, 32, 62), RK=(-18, 44, 40), LP=62, FP=62, FY=-20, LY=-5, PL=1.),
        dict(HIP=(0, -7, 17), LEAN=88, HP=70, HY=-20, GR=(12, -38, 90), AX=(-34, -160, 20), BK=(.1, 0, -1), FI=(-50, -106, 26), LA=(-14, 78, 47), RA=(-25, 88, 19), LK=(4, 38, 48), FP=72),
        dict(LEAN=89, HP=76 + DH * .3, HY=-26 + DY_ * .3, GR=(48, -46, 70), AX=(-4, -166, 8), BK=(-.55, 0, -.8), ELL=(42, -22, 40), FI=(-66, -112, 12), EL=(-64, -92, 30), LA=(-4, 88, 19), LK=(9, 41, 34), RA=(-22, 92, 11), FP=78, LP=70),
        dict(LEAN=float(os.environ.get('LE', 89.7)), HP=80 + DH * .7, HY=-32 + DY_ * .7, GR=(79, -58, 27), AX=(0, -166, -6), BK=(-1, 0, -.3), ELL=(50, -30, 26), FI=(-76, -106, 9.2), EL=(-60, -92, 26), LA=(4, 91, 11), LK=(13, 42, 26), LP=76, LY=8),
        dict(HP=82 + DH, HY=-35 + DY_, GR=(82, -60, 13.6), AX=(0, -166, -8), BK=(-1, 0, .02), ELL=(52, -34, 14), LA=(6, 91, 10.6), LK=(14, 42, 24)), dict(GR=(82, -60, 13.6))], N, own={k: [0, .14, .31, .52, .69, .88, 1.07, 1.20, 1.4] for k in ('FI', 'EL')}); return build('Death', q, lift=True)
def dead(): R, p, s = OUT['Death']; k = lambda a: np.repeat(a[-1:], 31, 0); np.savez(P / 'work/clip_Dead.npz', R=k(R), p=k(p), s=k(s), op=np.full(31, .45)); OUT['Dead'] = (k(R), k(p), k(s))
def fidget():
    T = [0, .32, .70, 1.05, 1.40, 1.72, 2.05, 2.4]; N = 73; q = poses(T, ['stand', dict(GR=(42, 27, 129), AX=(24, 40, 158), BK=(0, -1, 0), HP=-4, HY=8, CH=-4, HIP=(1, 8, 99), FI=(-14, 38, 122), EL=(-34, 6, 138)), dict(GR=(32, 37, 139), AX=(-4, 14, 165), HP=-6, HY=16, HR=4, CH=0, FI=(0, 40, 168), EL=(-34, 14, 156), HIP=(2, 9, 98)),
        dict(GR=(26, 38, 138), AX=(-22, 6, 163), HP=3, HY=14, HR=7, CH=2, FI=(0, 40, 190), EL=(-38, 12, 164)), dict(GR=(22, 37, 134), AX=(-34, 10, 161), HP=9, HY=9, HR=9, FI=(0, 40, 196), EL=(-40, 10, 166)), dict(GR=(23, 36, 130), AX=(-34, 16, 160), HR=5, HP=5), dict(GR=(37, 28, 122), AX=(16, 42, 157), FI=(-24, 34, 128), EL=(-35, 2, 140), HP=0, HY=5, HR=1, CH=-6), 'stand'], N)
    t = np.arange(N) / 30; along = np.interp(t, [0, .5, .70, 1.05, 1.40, 1.72, 2.4], [.40, .42, .46, .63, .655, .60, .5]); w = ss(.42, .70, t) * (1 - ss(1.72, 2.0, t)); Rb = bowframe(q['AX'], q['BK']); lim = np.array([[0, *BW.ROD(np.clip((a - .27) / (.70 - .27), 0, 1))] for a in along]); touch = np.einsum('nab,nb->na', Rb, lim + [-.045, .0, 0]) + q['GR']; q['FI'] = q['FI'] * (1 - w[:, None]) + touch * w[:, None]; q['OP'] = np.interp(t, [0, .4, .8, 1.7, 2.1, 2.4], [.45, .7, .28, .28, .6, .45]); return build('Fidget', q, life(q, 'sta_e', 2.4, N, .8))
import os; TURN = dict(Death={0: 0, 8: 0, 13: -7, 18: -6, 24: -9, 30: -6, 42: -5}, Fidget={0: 0, 38: 0, 47: -5, 56: 0, 72: 0}, Hit={0: 0, 10: 0, 16: -5, 22: 0, 26: 0}); HTW, HTF, HTS = (float(x) for x in os.environ.get('HT', '-2 5.2 1.1').split()); OUT = {}; BOWV = np.arange(len(V)) >= (g['piece'] >= 0).sum()
if __name__ == '__main__':
    F = dict(Standing=standing, Walk=walk, Run=run, Hit=hit, Death=death, Dead=dead, Fidget=fidget); ask = [a for a in sys.argv[1:] if a in F] or list(F); from clear import touch as contacts, show
    for k in ask: F[k]()
    for k in [] if 'noclear' in sys.argv else OUT: show(k, contacts(*OUT[k][:3])) if k != 'Dead' else None
