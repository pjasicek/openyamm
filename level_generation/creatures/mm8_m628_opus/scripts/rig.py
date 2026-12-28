"""Final skeleton and weights -> work/final.npz: v, f, part (per face), parts, mat (per face), mats, w (n, joints), names, parent, pos, R, hi (names). The control rig (work/rig.npz) keeps driving the clips; final.py carries them over.
Bones are rigid on one joint, except the radius (its far end turns with the hand, as in life) and the kneecap (half thigh, half shin). Cloth, leather, mail and sinew blend."""
import sys
import numpy as np
from pathlib import Path
from skel import PN_, PP_, PO_, PA_, PIX, NB, p, handf, FJ, FT, H0, S0, HIP, ORG, unit
P = Path(__file__).resolve().parents[1]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
for q in 'LR': PA_[PIX[f'B_{q}_Thigh']] = PA_[PIX[f'B_{q}_Thigh']] * [1, -1, -1]                                    # reach() poses thigh and calf with one hinge; the stand-in's thigh was turned round by 180 deg, which only its round pieces hid
MIT = [f'B_{s}_Finger{k}' for s in 'LR' for k in ('1', '11')]; NAMES, PAR, POS, AX, SRC = [], [], [], [], []
def joint(n, par, pos, ax, src=-1): NAMES.append(n); PAR.append(NAMES.index(par) if par else -1); POS.append(np.array(pos, float)); AX.append(np.array(ax, float)); SRC.append(src)
for i, n in enumerate(PN_[:NB]):
    if n in MIT: continue
    joint(n, PN_[PP_[i]] if PP_[i] >= 0 else None, PO_[i], PA_[i], i)
def frame(d, y): x = -unit(d); y = np.asarray(y, float); y = unit(y - (y @ x) * x); return np.stack([x, y, np.cross(x, y)], 1)
for s in 'LR':
    f = handf(s); palm = unit(f((0, 1, 0)) - f((0, 0, 0))); along = unit(f((1, 0, 0)) - f((0, 0, 0))); side = unit(f((0, 0, 1)) - f((0, 0, 0))); joint(f'B_{s}_ForeTwist', f'B_{s}_Forearm', p(f'B_{s}_Forearm') * .45 + p(f'B_{s}_Hand') * .55, PA_[PIX[f'B_{s}_Forearm']])
    for d in range(5):
        P_ = [*FJ[s, d], FT[s, d]]; cl = palm if d else unit(palm * .55 - side * .85)                                  # + about y closes the finger; the thumb closes across the palm
        for k in range(3): u = P_[k + 1] - P_[k]; joint(f'B_{s}_Finger{d}{k or ""}', f'B_{s}_Hand' if k == 0 else f'B_{s}_Finger{d}{k - 1 or ""}', P_[k], frame(u, np.cross(unit(u), cl)))
SK = [(20, 'FL'), (62, 'SL'), (112, 'BSL'), (156, 'BL'), (204, 'BR'), (248, 'BSR'), (298, 'SR'), (340, 'FR')]          # degrees round the body from the front to his left
for a, n in SK: q = np.radians(a); joint('Skirt' + n, 'B_Pelvis', (.158 * np.sin(q), .0335 - .116 * np.cos(q), 1.100), frame((0, 0, -1), (np.cos(q), np.sin(q), 0)))        # + about y: see final.py
joint('CoifPeak', 'B_Head', (0, .085, 1.775), np.eye(3)); joint('CoifBib', 'B_Spine2', (0, -.045, 1.520), np.eye(3))
NBODY = len(NAMES)
for i in range(NB, len(PN_)): joint(PN_[i], PN_[PP_[i]], PO_[i], PA_[i], i)
IX = {n: i for i, n in enumerate(NAMES)}; J = len(NAMES); POS, AX, PAR, SRC = map(np.array, (POS, AX, PAR, SRC))
def weights(part, v):
    W = np.zeros((len(v), J)); x, y, z = v.T; b = part.split('.'); k = b[0] + '.' + (b[1] if len(b) > 1 else ''); s = b[-1] if b[-1] in 'LR' else 'R'
    def on(n, w=1.): W[:, IX[n]] += w
    def chain(val, rows):                                  # rows: value, joint: linear between neighbours
        a = [r[0] for r in rows]
        for i, (_, n) in enumerate(rows): t = np.zeros(len(rows)); t[i] = 1; W[:, IX[n]] += np.interp(val, a, t)
    def al(a, c): d = c - a; return ((v - a) @ d) / (d @ d)
    TR = [(1.06, 'B_Pelvis'), (1.15, 'B_Spine'), (1.215, 'B_Spine1'), (1.285, 'B_Spine2')]
    if part in ('Skull', 'Dark.mouth'): on('B_Head')
    elif part == 'Teeth.U': on('B_Head')
    elif part in ('Jaw', 'Teeth.L'): on('Jaw')
    elif part in ('Mail.coif', 'Lining.coif', 'Lining.bib'):
        h = ss(1.560, 1.655, z); n = 2 * h * (1 - h) * .9; h_ = h - n / 2; low = 1 - h_ - n; c = .60 * ss(.105, .165, np.abs(x)) * ss(1.49, 1.545, z); bi = .85 * ss(1.505, 1.425, z) * ss(.05, -.03, y); pk = ss(.080, .135, y) * ss(1.665, 1.72, z) * ss(.085, .045, np.abs(x)); on('B_Head', h_ * (1 - pk)); on('CoifPeak', h_ * pk); on('B_Neck', n); on('B_Spine2', low * (1 - c - bi * (1 - c))); on('CoifBib', low * bi * (1 - c)); W[:, IX['B_L_Clavicle']] += low * c * (x > 0); W[:, IX['B_R_Clavicle']] += low * c * (x < 0)
    elif part == 'Bone.neck': chain(z, [(1.545, 'B_Spine2'), (1.585, 'B_Neck'), (1.625, 'B_Head')])
    elif part == 'Bone.spine': chain(z, TR)
    elif k in ('Bone.ribs', 'Bone.breast') or part == 'Dark.chest': on('B_Spine2')
    elif k == 'Bone.blade': on(f'B_{s}_Clavicle')
    elif part in ('Coat.body', 'Lining.coat'): chain(z, TR); c = .60 * ss(.105, .165, np.abs(x)) * ss(1.49, 1.545, z); W *= (1 - c)[:, None]; W[:, IX['B_L_Clavicle']] += c * (x > 0); W[:, IX['B_R_Clavicle']] += c * (x < 0)
    elif part in ('Belt.band', 'Buckle.belt'): chain(z, TR)
    elif part == 'Button.coat': zc = np.array([1.292, 1.240, 1.196, 1.088]); chain(zc[np.abs(z[:, None] - zc).argmin(1)], TR)
    elif part == 'Coat.skirt':
        t = ss(1.125, .985, z); a = np.degrees(np.arctan2(x, -(y - .0335))) % 360; A = np.array([q[0] for q in SK]); chain(z, TR); W *= (1 - t)[:, None]
        for i in range(len(v)):
            if a[i] <= A[0] or a[i] >= A[-1]: W[i, IX['Skirt' + SK[0 if a[i] <= 180 else -1][1]]] += t[i]; continue
            j = np.searchsorted(A, a[i]) - 1; u = (a[i] - A[j]) / (A[j + 1] - A[j]); W[i, IX['Skirt' + SK[j][1]]] += t[i] * (1 - u); W[i, IX['Skirt' + SK[j + 1][1]]] += t[i] * u
    elif k == 'Bone.humerus' or part == 'Lining.glove': on(f'B_{s}_UpperArm')
    elif k == 'Bone.ulna': on('B_L_Forearm')
    elif k == 'Bone.radius': t = np.clip((al(p('B_L_Forearm'), p('B_L_Hand')) - .10) / .75, 0, 1); on('B_L_Forearm', 1 - t); on('B_L_ForeTwist', t)
    elif part == 'Sinew.elbow.L': t = ss(-.035, .030, (v - p('B_L_Forearm')) @ unit(unit(p('B_L_Hand') - p('B_L_Forearm')) + unit(p('B_L_Forearm') - p('B_L_UpperArm')))); on('B_L_UpperArm', 1 - t); on('B_L_Forearm', t)
    elif part == 'Sinew.wrist.L': t = ss(-.020, .010, (v - p('B_L_Hand')) @ unit(p('B_L_Hand') - p('B_L_Forearm'))); on('B_L_ForeTwist', 1 - t); on('B_L_Hand', t)
    elif k.startswith(('Bone.wrist', 'Bone.meta')): on('B_L_Hand')
    elif k.startswith(('Bone.finger', 'Glove.finger')): q = b[1][6:]; on(f'B_{s}_Finger{q[0]}' + (q[1] if q[1] != '0' else ''))
    elif part == 'Glove.arm':
        a, e, w = p('B_R_UpperArm'), p('B_R_Forearm'), p('B_R_Hand'); d = unit(unit(w - e) + unit(e - a)); t = ss(-.048, .048, (v - e) @ d); f = (v - e) @ unit(w - e) / np.linalg.norm(w - e); tw = np.clip((f - .15) / .60, 0, 1); h = ss(.90, 1.03, f); on('B_R_UpperArm', 1 - t); on('B_R_Forearm', t * (1 - tw)); on('B_R_ForeTwist', t * tw * (1 - h)); on('B_R_Hand', t * tw * h)
    elif part == 'Glove.hand': f = (v - p('B_R_Hand')) @ unit(p('B_R_Hand') - p('B_R_Forearm')); h = ss(-.034, .012, f); on('B_R_Hand', h); on('B_R_ForeTwist', 1 - h)
    elif k == 'Bone.femur' or part == 'Lining.breeches': on('B_L_Thigh')
    elif k in ('Bone.tibia', 'Bone.fibula'): on('B_L_Calf')
    elif k == 'Bone.patella': on('B_L_Thigh', .5); on('B_L_Calf', .5)
    elif part == 'Sinew.knee.L': t = ss(.585, .535, z); on('B_L_Thigh', 1 - t); on('B_L_Calf', t)
    elif part == 'Sinew.ankle.L': t = ss(.135, .100, z); on('B_L_Calf', 1 - t); on('B_L_Foot', t)
    elif k.startswith(('Bone.tarsus', 'Bone.instep')): on('B_L_Foot')
    elif k.startswith('Bone.toe'): on('B_L_Toe0')
    elif k == 'Breeches.L': t = ss(.93, 1.06, z) * .85; on('B_Pelvis', t); on('B_L_Thigh', 1 - t)
    elif k == 'Breeches.R': t = ss(.93, 1.06, z) * .85; c = .6 * ss(.625, .565, z); on('B_Pelvis', t); on('B_R_Calf', c); on('B_R_Thigh', 1 - t - c)
    elif k == 'Band.0' or k == 'Band.1': on('B_R_Thigh')
    elif part == 'Boot.shaft': t = .62 * ss(.530, .615, z); f = ss(.185, .118, z); on('B_R_Thigh', t); on('B_R_Foot', f); on('B_R_Calf', 1 - t - f)
    elif part == 'Shoe.R': t = ss(-.105, -.150, y); on('B_R_Toe0', t); on('B_R_Foot', 1 - t)
    elif part in ('Belt.ankle', 'Buckle.ankle'): on('B_R_Foot')
    else: raise SystemExit('no weights for ' + part)
    for i in range(len(W)): o = np.argsort(-W[i])[4:]; W[i, o] = 0
    return W / W.sum(1, keepdims=True)
MAT = dict(Skull='bone', Jaw='bone', Teeth='bone', Bone='bone', Dark='dark', Lining='lining', Mail='mail', Coat='coat', Belt='belt', Buckle='brass', Button='brass', Sinew='sinew', Glove='glove', Boot='boot', Shoe='boot', Breeches='cloth', Band='steel'); FILES = ['skull', 'coif', 'trunk', 'coat', 'arm', 'hand', 'glove', 'legs', 'leg', 'foot']
if __name__ == '__main__':
    B = dict(np.load(P / 'work/bow.npz')); mats = [str(x) for x in B['mats']] + sorted(set(MAT.values()) - set(map(str, B['mats']))); V, F, M, W, PT, PN = [], [], [], [], [], []; n = 0; out = {}
    for fn in FILES:
        d = np.load(P / f'work/s_{fn}.npz')
        for q in map(str, d['names']):
            v, f = d[q + '|lv'], d[q + '|lf']
            if q == 'Bone.humerus.R': a_, b_ = p('B_R_UpperArm'), p('B_R_Forearm'); t_ = (v - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)); f = f[t_[f].min(1) < .74]; keep_ = np.unique(f); ren = np.full(len(v), -1); ren[keep_] = np.arange(len(keep_)); v, f = v[keep_], ren[f]            # ends inside the glove
            V.append(v); F.append(f + n); n += len(v); W.append(weights(q, v)); M.append(np.full(len(f), mats.index(MAT[q.split('.')[0]]))); PT.append(np.full(len(f), len(PN))); PN.append(q); g = MAT[q.split('.')[0]]; out[fn] = out.get(fn, 0) + len(f)
    X = np.zeros((len(B['v']), J)); X[:, NBODY:] = B['w']; bp = [str(x) for x in B['part']]; u = sorted(set(bp)); V.append(B['v'] + ORG); F.append(B['f'] + n); W.append(X); M.append(B['m']); PT.append(np.array([len(PN) + u.index(x) for x in bp])); PN += ['Bow.' + x for x in u]; out['bow'] = len(B['f'])
    import hashlib; V_, F_, M_, PT_ = np.concatenate(V), np.concatenate(F), np.concatenate(M), np.concatenate(PT); key = hashlib.sha256(F_.tobytes() + np.round(V_, 5).tobytes()).hexdigest(); hd = P / 'work/hidden.npz'; hide = np.load(hd)['hide'] if hd.exists() and str(np.load(hd)['key']) == key else np.zeros(len(F_), bool); np.savez(P / 'work/final_all.npz', v=V_, f=F_, part=PT_, parts=PN); print('hidden faces left out', int(hide.sum()), 'triangles', int((~hide).sum()))          # vertices keep their numbers
    np.savez(P / 'work/final.npz', v=V_, f=F_[~hide], m=M_[~hide], mats=mats, w=np.concatenate(W), part=PT_[~hide], parts=PN, names=NAMES, parent=PAR, pos=POS, R=AX, src=SRC, clip=B['clip'], nbody=NBODY); print(out, 'total', sum(out.values()), 'joints', J, 'body', NBODY)
    # the same body on the control rig (fingers folded into the mitten joints, cloth joints into what carries them), so that motion.py's floor, reach and contact tests see the real meshes: work/rig_real.npz
    nv = n; V_, W_ = np.concatenate(V), np.concatenate(W); JC = len(PN_); X = np.zeros((len(V_), JC))
    for j, nm in enumerate(NAMES):
        k = SRC[j]
        if k < 0: k = PIX[nm.replace('ForeTwist', 'Forearm') if 'Twist' in nm else 'B_Pelvis' if nm.startswith('Skirt') else 'B_Head' if nm == 'CoifPeak' else 'B_Spine2' if nm == 'CoifBib' else f'B_{nm[2]}_Hand' if 'Finger0' in nm or nm.endswith('Finger0') else f'B_{nm[2]}_Finger1' + ('1' if len(nm.split('Finger')[1]) > 1 else '')]
        X[:, k] += W_[:, j]
    F_, PT_ = np.concatenate(F), np.concatenate(PT); piece = np.full(len(V_), -1); pcs = []; own = X[:nv].argmax(1); vp = np.full(len(V_), -1); vp[F_[:, 0]] = vp[F_[:, 1]] = vp[F_[:, 2]] = PT_
    GR_ = lambda q: {'Lining': 'x', 'Dark': 'x', 'Button': 'Coat', 'Buckle': 'Belt', 'Sinew': 'Bone'}.get(q.split('.')[0], q.split('.')[0]) + ('.' + q.split('.')[1] if q.startswith(('Bone.ulna', 'Bone.radius', 'Bone.fibula')) else '')
    gp_ = np.array([GR_(PN[i]) if i >= 0 else 'x' for i in vp[:nv]])
    for a in sorted(set(zip(gp_, own))): m_ = (gp_ == a[0]) & (own == a[1]); piece[:nv][m_] = len(pcs); pcs.append(f'{a[0]}:{PN_[a[1]]}' if m_.sum() >= 6 and a[0] != 'x' else f'skip:{PN_[a[1]]}')
    r0 = dict(np.load(P / 'work/rig.npz')); np.savez(P / 'work/rig_real.npz', v=V_, f=F_, m=np.concatenate(M), mats=mats, w=X, names=r0['names'], parent=r0['parent'], pos=r0['pos'], R=PA_, clip=B['clip'], piece=piece, pieces=pcs, bowpart=B['part']); print('control body', len(pcs), 'pieces', [q for q in pcs if not q.startswith('skip')])
