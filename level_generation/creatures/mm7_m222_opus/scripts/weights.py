"""Joints of the rig and the weights of the cage. Joint names as in the installed model (B_*), plus her own: both tassets (hinged at the belt), the shoulder plate, the scabbard
and the lower half of the hair. clothe(K) hangs the finished weights behind K.W, so every cut of the clothes carries them along."""
import numpy as np
from shapes import *
def jmap(n):
    s = '_L_' if n.endswith('.L') else '_R_'; b = n[:-2] if n[-2:] in ('.L', '.R') else n
    for k, v in (('pelvis', 'B_Pelvis'), ('root', 'B_Pelvis'), ('spine05', 'B_Pelvis'), ('spine04', 'B_Spine'), ('spine03', 'B_Spine'), ('spine02', 'B_Spine1'), ('spine01', 'B_Spine2'), ('breast', 'B_Spine2'), ('neck', 'B_Neck')):
        if b.startswith(k): return v
    for k, v in (('clavicle', 'Clavicle'), ('shoulder01', 'Clavicle'), ('upperarm01', 'UpperArm'), ('upperarm02', 'UpperArmTwist'), ('lowerarm01', 'Forearm'), ('lowerarm02', 'ForearmTwist'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(k): return 'B' + s + v
    if b.startswith('finger'): f, j = int(b[6]) - 1, int(b[8]) - 1; return f'B{s}Finger{f}' + (str(j) if j else '')
    return 'B_Head'
def skeleton(K):
    J = K.J; H, T, Pa = {}, {}, {}
    def add(n, p, h, t): H[n], T[n], Pa[n] = np.array(h, float), np.array(t, float), p
    add('B_Pelvis', '', (J['upperleg01.L'][0] + J['upperleg01.R'][0]) / 2 + [0, 0, .03], J['spine04'][0]); add('B_Spine', 'B_Pelvis', J['spine04'][0], J['spine02'][0]); add('B_Spine1', 'B_Spine', J['spine02'][0], J['spine01'][0]); add('B_Spine2', 'B_Spine1', J['spine01'][0], J['neck01'][0]); add('B_Neck', 'B_Spine2', J['neck01'][0], J['head'][0]); add('B_Head', 'B_Neck', J['head'][0], J['head'][0] + [0, 0, .14])
    for s, q in (('L', '.L'), ('R', '.R')):
        b = f'B_{s}_'; j = lambda n, e=0: J[n + q][e]
        add(b + 'Clavicle', 'B_Spine2', j('clavicle'), j('upperarm01')); add(b + 'UpperArm', b + 'Clavicle', j('upperarm01'), j('lowerarm01')); add(b + 'UpperArmTwist', b + 'UpperArm', (j('upperarm01') + j('lowerarm01')) / 2, j('lowerarm01')); add(b + 'Forearm', b + 'UpperArm', j('lowerarm01'), j('wrist')); add(b + 'ForearmTwist', b + 'Forearm', (j('lowerarm01') + j('wrist')) / 2, j('wrist')); add(b + 'Hand', b + 'Forearm', j('wrist'), j('finger3-1'))
        for f in range(5):
            for k in range(3): n = b + f'Finger{f}' + (str(k) if k else ''); add(n, b + 'Hand' if k == 0 else b + f'Finger{f}' + (str(k - 1) if k > 1 else ''), j(f'finger{f + 1}-{k + 1}'), j(f'finger{f + 1}-{k + 1}', 1))
        add(b + 'Thigh', 'B_Pelvis', j('upperleg01'), j('lowerleg01')); add(b + 'Calf', b + 'Thigh', j('lowerleg01'), j('foot')); add(b + 'Foot', b + 'Calf', j('foot'), j('toe3-1')); add(b + 'Toe0', b + 'Foot', j('toe3-1'), j('toe3-3', 1))
    add('B_Tasset_L', 'B_Pelvis', [.078, -.090, .985], [.092, -.115, .55]); add('B_Tasset_R', 'B_Pelvis', [-.078, -.090, .985], [-.088, -.115, .50]); add('B_Plate', 'B_R_Clavicle', [-.070, .004, 1.355], [-.220, .004, 1.300]); add('B_Scabbard', 'B_Spine1', [-.076, .110, 1.270], [.240, .130, 1.040]); add('B_Hair', 'B_Spine2', [0, .060, 1.420], [0, .110, 1.280])
    N = list(H); return N, [N.index(Pa[n]) if Pa[n] else -1 for n in N], np.array([H[n] for n in N]), np.array([T[n] for n in N])
def four(W): i = np.argsort(-W, 1)[:, 4:]; W = W.copy(); np.put_along_axis(W, i, 0, 1); W[W < .01] = 0; return W / W.sum(1)[:, None]
def cage_weights(K):
    N, Pa, H, T = skeleton(K); ix = {n: i for i, n in enumerate(N)}; B = np.zeros((NB, len(N))); W0 = K.W[:, :len(K.names)]; [np.add.at(B, (slice(None), ix[jmap(n)]), W0[:, i]) for i, n in enumerate(K.names)]
    e0 = np.concatenate([K.F[:, [i, (i + 1) % 4]] for i in range(4)]); e0 = np.vstack([e0, e0[:, ::-1]]); A = sp.csr_matrix((np.ones(len(e0)), (e0[:, 0], e0[:, 1])), shape=(NB, NB)); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; X = K.B[:NB]
    for s, sg in (('L', 1), ('R', -1)):                    # the twist joint takes hold only below the armpit; there breast, shoulder and arm run into each other over a wider strip
        u, tw = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_UpperArmTwist']; a, b = H[u], T[u]; k = ss(.34, .62, (X - a) @ (b - a) / ((b - a) @ (b - a))); mv = B[:, tw] * (1 - k); B[:, tw] -= mv; B[:, u] += mv
        c = np.array([.158 * sg, .035, 1.258]); d = np.linalg.norm(X - c, axis=1); f = ss(.165, .070, d)[:, None]; cl = ix[f'B_{s}_Clavicle']; mv = B[:, ix['B_Spine2']] * .65 * ss(.16, .05, d); B[:, ix['B_Spine2']] -= mv; B[:, cl] += mv      # the skin over the shoulder blade goes with it
        for _ in range(45): B = B * (1 - .6 * f) + (A @ B) * .6 * f
        s1, s2 = ix['B_Spine1'], ix['B_Spine2']            # neighbours must keep the same four joints, or the cut to four makes steps
        for a_, b_, g in ((tw, u, ss(.165, .125, d)), (s1, s2, ss(.115, .050, d)), (ix['B_Spine'], s1, ss(.190, .145, d)), (ix['B_Neck'], s2, ss(.190, .145, d))): mv = B[:, a_] * g; B[:, a_] -= mv; B[:, b_] += mv
    f = ss(.110, .040, np.linalg.norm((X - [0, -.01, .815]) * [.8, .8, 1], axis=1))[:, None]
    for _ in range(14): B = B * (1 - .6 * f) + (A @ B) * .6 * f      # between the legs
    z = X[:, 2]; arms = [i for n, i in ix.items() if ('_L_' in n or '_R_' in n) and not any(q in n for q in ('Thigh', 'Calf', 'Foot', 'Toe'))]; g = .85 * ss(.950, .985, z) * ss(1.030, 1.008, z) * (B[:, arms].sum(1) < .05); B = B * (1 - g[:, None]); B[:, ix['B_Pelvis']] += g      # what lies under the belt goes with the belt
    return N, Pa, H, T, ix, four(B)
def clothe(K):
    """K.W gets the rig weights as further columns; returns the skeleton."""
    r = cage_weights(K); K.W = np.hstack([K.W[:, :len(K.names)], r[5]]); K.nw = len(K.names); return r
