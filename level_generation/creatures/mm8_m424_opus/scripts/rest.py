"""rest.py [key=value ...] [only=<clip>] [--dry]: the relaxed stand (user, 2026-12-23: the dagger arm held out looked wrong). Takes the accepted clips in
work/clips_raised.npz (clips.py), whose stand held the dagger up, and changes only the two arms: Standing gets both arms down and a breath,
Attack, Hit, Fidget and Death ease from and into that pose. Body, legs, hair, skirt, Walking, Running, the cut and the toss stay as they are, bit for bit.
Writes work/clips.npz. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
from scipy.spatial import cKDTree
_s = Path(__file__).resolve().with_name('clips.py'); _a = sys.argv[1:]; exec(_s.read_text().split('# --- standing')[0].replace('Path(__file__)', 'Path(_s)'))
KW = dict(x.split('=') for x in _a if '=' in x)
def num(k, d): return np.array([float(x) for x in KW[k].split(',')]) if k in KW else np.atleast_1d(np.array(d, float))
HAND = {'R': num('hr', (-.31, -.05, .03)), 'L': num('hl', (.300, -.075, -.005))}      # wrist from the pelvis joint (m): his right -x, forward -y
ELB = {'R': num('er', (-.25, .80, -.5)), 'L': num('el', (.25, .30, -.9))}                # where the elbow points from the line shoulder to wrist
BL = unit(num('blade', (-.20, -.90, -.45))); LO = -float(num('lo', .72)[0])                  # wanted blade direction, and how far the wrist may tip it to the forearm (sine)
old = dict(np.load(P / 'work/clips_raised.npz')); new = {k: v.copy() for k, v in old.items()}; ARMS = {s: [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')] for s in 'LR'}
FR_ = {s: [i for i in FING if f'_{s}_' in NM[i]] for s in 'LR'}; PEL, DAG = ix['B_Pelvis'], ix['Dagger']; CLAV = {s: ix[f'B_{s}_Clavicle'] for s in 'LR'}
def arm(R, root, s, target, pole, elbow=None):
    """Shoulder fixed, wrist on the target, elbow in the plane of the pole; the bones keep the donor's roll."""
    p = fk(R, root); a, f, h = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); L1 = np.linalg.norm(loc[f]); L2 = np.linalg.norm(loc[h]); A = p[:, a]; T = target - A; D = np.linalg.norm(T, axis=1); T = T / D[:, None]; pole = pole if elbow is None else elbow - A; pv = unit(pole - (T * pole).sum(1)[:, None] * T)
    c = (L1 ** 2 + D ** 2 - L2 ** 2) / (2 * L1 * D); c = np.clip(c, -1, 1); E_ = A + L1 * (c[:, None] * T + np.sqrt(1 - c ** 2)[:, None] * pv)
    Q = align(unit(p[:, f] - A), unit(E_ - A)); R[:, ARMS[s][:2]] = np.einsum('nij,nkjl->nkil', Q, R[:, ARMS[s][:2]]); Q2 = align(unit(p[:, h] - p[:, f]), unit(target - E_)); R[:, ARMS[s][2:]] = np.einsum('nij,nkjl->nkil', Q2, R[:, ARMS[s][2:]]); return R
def fingers(R, Rold):
    """The fingers keep their place on the hand."""
    for s in 'LR':
        h = ix[f'B_{s}_Hand']; q = R[:, h] @ Rold[:, h].transpose(0, 2, 1); R[:, FR_[s]] = np.einsum('nij,nkjl->nkil', q, Rold[:, FR_[s]])
    return R
# --- standing: the donor's stand, arms down; a breath lifts chest and hands a little, the forearms a moment later
R, p, t = donor('mm9/NOBLEMAN/stand', dur=3.0); R[:] = R[:1]; p[:] = p[:1]; D0, _ = pose(R, p); o = old['Standing|R']; op = old['Standing|p']; root = op[:, 0].copy(); print('chain kept', float(np.abs(fk(o, root) - op).max()))
R = o.copy(); br = np.sin(2 * math.pi * t / 3); la = np.sin(2 * math.pi * t / 3 - .5); UP = [i for i, n in enumerate(NM) if n in ('B_Spine1', 'B_Neck', 'B_Head') or 'Clavicle' in n or n.startswith('Hair')]
for i in UP: R[:, i] = rx((.35 if NM[i] in ('B_Head',) or NM[i].startswith('Hair') else .7 if NM[i] == 'B_Neck' else 1) * -.012 * br) @ R[:, i]
for s in 'LR':
    k = 1 if s == 'L' else -1
    for i in ARMS[s]: R[:, i] = R[:, CLAV[s]] @ D0[:, CLAV[s]].transpose(0, 2, 1) @ D0[:, i]
    tg = op[:1, PEL] + HAND[s] + np.outer(la, (.003 * k, -.004, .001)) + np.outer(br, (.002 * k, 0, .005)); arm(R, root, s, tg, ELB[s])
wield(R, BL, LO, .30)
f_, h_ = ix['B_L_Forearm'], ix['B_L_Hand']; q = np.einsum('nji,njk->nik', R[:, f_], R[:, h_]); ax = np.cross(np.broadcast_to([1.0, 0, 0], q[:, :, 0].shape), q[:, :, 0]); an = np.arctan2(np.linalg.norm(ax, axis=1), q[:, 0, 0]); ex = an - np.minimum(an, np.where(an > .30, .30 + .16 * np.tanh((an - .30) / .16), an)); R[:, h_] = R[:, f_] @ Ro.from_rotvec(-unit(ax + 1e-12) * ex[:, None]).as_matrix() @ q; print('free wrist bent deg', np.degrees(an - ex).max().round(), 'donor', np.degrees(an).max().round())      # as put() in clips.py
R = fingers(R, o); R[-1] = R[0]; new['Standing|R'], new['Standing|p'] = R, fk(R, root); S1 = R[0]; S0 = o[0]
# --- the one-shots: the difference between the two stands, laid on the arms where the clip starts and ends
AJ = [*ARMS['L'], *ARMS['R'], DAG]; par_ = {**{i: CLAV['L'] for i in ARMS['L']}, **{i: CLAV['R'] for i in ARMS['R']}, DAG: CLAV['R']}
DEL = {i: Ro.from_matrix((S1[par_[i]].T @ S1[i]) @ (S0[par_[i]].T @ S0[i]).T).as_rotvec() for i in AJ}; print('arms turn by deg', {NM[i]: round(math.degrees(np.linalg.norm(v))) for i, v in DEL.items()})
W_ = {'Attack': lambda t: np.maximum(1 - ss(0, .38, t), ss(1.00, 1.36, t)), 'Hit': lambda t: 1 - (1 - float(num('hit', .45)[0])) * ss(0, .22, t) * ss(t[-1], t[-1] - .45, t),
      'Fidget': lambda t: np.maximum(1 - ss(0, .36, t), ss(1.52, 2.06, t)), 'Death': lambda t: 1 - ss(0, .32, t)}
LIM = {'Attack': (-.80, .45)}; H1 = {s: new['Standing|p'][0, ix[f'B_{s}_Hand']] - op[0, PEL] for s in 'LR'}; E1 = {s: new['Standing|p'][0, ix[f'B_{s}_Forearm']] - op[0, PEL] for s in 'LR'}; H0 = {s: op[0, ix[f'B_{s}_Hand']] - op[0, PEL] for s in 'LR'}; E0 = {s: op[0, ix[f'B_{s}_Forearm']] - op[0, PEL] for s in 'LR'}; B0, B1 = S0[DAG][:, 1], S1[DAG][:, 1]; DB = Ro.from_matrix(align(B0[None], B1[None])[0]).as_rotvec()
FACE = g['f']; pn = np.array(PARTS)[g['part']][FACE[:, 0]]
def samples(sel, m): b = np.array([(i, k, m - i - k) for i in range(m + 1) for k in range(m + 1 - i)]) / m; t = np.nonzero(sel)[0]; return np.repeat(t, len(b)), np.tile(b, (len(t), 1))
def pts(X, S): q = X[FACE[S[0]]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return np.einsum('sc,scd->sd', S[1], q), n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
low_ = lambda s: W[:, [ix[x] for x in NM if x.startswith(f'B_{s}_') and any(k in x for k in ('Forearm', 'Hand', 'Finger'))]].sum(1)
BODY = samples(np.isin(pn, ('Trousers', 'Pocket', 'Pocket_flap', 'Skirt_front', 'Skirt_back', 'Belt', 'Vest', 'Lapel', 'Boot.R', 'Boot.R_cuff', 'Boot.L', 'Boot.L_cuff')), 4); SIDE = {s: {'hand': samples(pn == f'Hand.{s}', 2), 'cuff': samples(pn == f'Cuff.{s}', 2), 'sleeve': samples((pn == 'Shirt') & (low_(s)[FACE].min(1) > .85), 2), **({'dagger': samples(pn == 'Dagger', 3)} if s == 'R' else {})} for s in 'LR'}
def skin1(R, p, vs):
    A = R @ BR.transpose(0, 2, 1); q = p - np.einsum('jab,jb->ja', A, Bp); w = W[vs]; return np.einsum('vab,vb->va', np.tensordot(w, A, 1), V[vs]) + w @ q
BV = np.unique(FACE[np.unique(BODY[0])]); AV = {s: np.unique(np.concatenate([FACE[np.unique(x[0])].ravel() for x in SIDE[s].values()])) for s in 'LR'}; TREES = {}; BUF = np.zeros((len(V), 3))
def clear(R, p, s, fr, key):
    """Signed distance (m) of hand, cuff, sleeve and blade to the body surface, least per frame: {part: [..]}. The body is the same for every try, so its trees are kept."""
    o = {k: [] for k in SIDE[s]}
    for f in fr:
        if (key, f) not in TREES: BUF[BV] = skin1(R[f], p[f], BV); C_, N_ = pts(BUF, BODY); TREES[key, f] = cKDTree(C_), C_, N_
        tr, C_, N_ = TREES[key, f]; BUF[AV[s]] = skin1(R[f], p[f], AV[s])
        for k, sm in SIDE[s].items(): q = pts(BUF, sm)[0]; d, j = tr.query(q); sg = ((q - C_[j]) * N_[j]).sum(1); o[k].append(float(np.where((sg < -.6 * d) & (d < .05), -d, d).min()))
    return {k: np.array(v) for k, v in o.items()}
WANT = {'dagger': .018, 'hand': .015, 'cuff': .015, 'sleeve': .005}
ELOUT = {'Death': 1.6}; BOW = {('Death', 'R'): .045}                               # the way down leads this far outside the straight line (m)
if 'only' in KW: _c = dict(np.load(P / 'work/clips.npz')); new.update({k: _c[k] for k in _c if k.split('|')[0] not in ('Standing', KW['only'])})      # the others as they are
for c_, f_ in W_.items():
    if KW.get('only', c_) != c_: continue
    o = old[c_ + '|R']; op = old[c_ + '|p']; n = len(o); t = np.arange(n) / 30; w = f_(t); m = w > 0; fr = np.nonzero(m)[0]; push = {s: BOW.get((c_, s), 0) * 4 * w * (1 - w) for s in 'LR'}; lo, hi = LIM.get(c_, (-.47, .30))
    base = o.copy(); fly = np.abs(fk(o, op[:, 0])[:, DAG] - op[:, DAG]).max(1) > 1e-6
    for i in AJ: Pq = o[m][:, par_[i]]; base[m, i] = Pq @ Ro.from_rotvec(np.outer(w[m], DEL[i])).as_matrix() @ Pq.transpose(0, 2, 1) @ o[m, i]
    PO = fk(o, op[:, 0])
    def build():
        R = base[m].copy(); ww = w[m][:, None]; r_ = op[m, 0]
        for s in 'LR':
            k = 1 if s == 'L' else -1; h = PO[m][:, ix[f'B_{s}_Hand']] + ww * (H1[s] - H0[s]); e = PO[m][:, ix[f'B_{s}_Forearm']] + ww * (E1[s] - E0[s]); sh = PO[m][:, ix[f'B_{s}_UpperArm']]; h[:, 0] += k * push[s][m]; e[:, 0] += k * ELOUT.get(c_, .5) * push[s][m]
            arm(R, r_, s, h, None, elbow=e)
        b = np.einsum('nij,nj->ni', Ro.from_rotvec(np.outer(w[m], DB)).as_matrix(), o[m][:, DAG][:, :, 1]); wield(R, b, lo * (1 - w[m]) + -.92 * w[m], np.full(len(ww), hi)); X = o.copy(); X[m] = fingers(R, o[m]); p = op.copy(); p[m] = fk(X[m], op[m, 0]); return X, p
    lim = {s: clear(o, op, s, fr, c_) for s in 'LR'}                # where the accepted clip itself comes nearer than wanted, its own gap is enough
    for it in range(12):
        R, p = build(); worst = {}; NEED = []; TRY = it
        for s in 'LR':
            cl = clear(R, p, s, fr, c_); need = np.zeros(n)
            for k, v in cl.items(): goal = np.minimum(WANT[k], np.where(w[m] < .999, 1, 1) * WANT[k]); goal = np.where(w[m] < .15, np.minimum(goal, lim[s][k]), goal); need[m] = np.maximum(need[m], goal - v); worst[s + ' ' + k] = round(100 * float(v.min()), 1)
            need = np.where((w > .999) | ~m, 0, need); NEED.append(need.max()); push[s] += .9 * np.maximum(need, 0)
        if max(NEED) < .002: break
        for s in 'LR':
            raw = push[s]; q = np.maximum.reduce([np.roll(raw, k) * (1 if k == 0 else .75) for k in (-1, 0, 1)]); push[s] = np.where(m & (w < .999), gaussian_filter1d(q, .7), 0)
    R, p = build(); e = [0, -1] if c_ != 'Death' else [0]; new[c_ + '|R'], new[c_ + '|p'] = R, p
    print(c_, 'changed', int(m.sum()), 'of', n, 'frames, untouched', (round(float(t[~m].min()), 2), round(float(t[~m].max()), 2)) if (~m).any() else '-', '; dagger flying in changed frames', int((fly & m).sum()), '; ends off the stand deg', [round(max(math.degrees((Ro.from_matrix(R[k, i]) * Ro.from_matrix(S1[i]).inv()).magnitude()) for i in AJ), 2) for k in e], '; tries', TRY + 1, 'push cm', {s: round(100 * float(v.max()), 1) for s, v in push.items()}, 'gaps cm', worst)
# --- numbers
def report(c_, C, fr=slice(None)):
    R, p = C[c_ + '|R'][fr], C[c_ + '|p'][fr]; o = []
    for s in 'RL':
        q = 100 * (p[:, ix[f'B_{s}_Hand']] - p[:, PEL]); o.append(f'{s} side {abs(q[:,0]).mean():.1f} up {q[:,2].mean():.1f} ahead {-q[:,1].mean():.1f} travel {np.linalg.norm(np.ptp(q,axis=0)):.1f}')
    fo = -R[:, ix['B_R_Forearm']][:, :, 0]; b = R[:, DAG][:, :, 1]; ha = -R[:, ix['B_R_Hand']][:, :, 0]; an = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(1), -1, 1))); print(c_, '|', ' | '.join(o), '| blade', b[0].round(2), 'below level deg', round(-math.degrees(math.asin(b[0, 2]))), 'to forearm', an(b, fo).min().round(), '| wrist bend', an(fo, ha).max().round(), '| forearm from plumb', round(math.degrees(math.acos(-fo[0, 2]))))
report('Standing', old); report('Standing', new); report('Walking', new)
print('Standing, cm to trousers, skirt, vest, belt, boots:', {s + ' ' + k: round(100 * float(v.min()), 1) for s in 'RL' for k, v in clear(new['Standing|R'], new['Standing|p'], s, range(0, 91, 10), 'Standing').items()})
if '--dry' not in _a: np.savez_compressed(P / 'work/clips.npz', **new); print('written', P / 'work/clips.npz')
