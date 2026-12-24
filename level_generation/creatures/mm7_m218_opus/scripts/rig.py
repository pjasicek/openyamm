"""Step 5: joints and weights. Joint names as in the installed model (B_*). Skin: the base mesh's own weights by vertex number; parts: head pieces rigid on the head, belt
pieces on the pelvis, stick on the upper spine, strap and bracers from the nearest skin. The loincloth stays on the pelvis until its own strips are made (cloth.py, to do).
Writes work/rig.npz: V, F, part (index), parts (names), joints, parent, head, tail, W (vertices x joints, at most four)."""
import numpy as np
from scipy.spatial import cKDTree
import gear, headgear
from shapes import *
def jmap(n):
    s = '_L_' if n.endswith('.L') else '_R_'; b = n[:-2] if n[-2:] in ('.L', '.R') else n
    for k, v in (('pelvis', 'B_Pelvis'), ('root', 'B_Pelvis'), ('spine05', 'B_Pelvis'), ('spine04', 'B_Spine'), ('spine03', 'B_Spine'), ('spine02', 'B_Spine1'), ('spine01', 'B_Spine2'), ('breast', 'B_Spine2'), ('neck', 'B_Neck')):
        if b.startswith(k): return v
    for k, v in (('clavicle', 'Clavicle'), ('shoulder01', 'Clavicle'), ('upperarm01', 'UpperArm'), ('upperarm02', 'UpperArmTwist'), ('lowerarm01', 'Forearm'), ('lowerarm02', 'ForearmTwist'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(k): return 'B' + s + v
    if b.startswith('finger'): f, j = int(b[6]) - 1, int(b[8]) - 1; return f'B{s}Finger{f}' + (str(j) if j else '')
    return 'B_Head'
NR, NC = 7, 14                                             # rows and columns of one piece of the game cloth (gear.cloth)
LOIN = {}
def loin(q):
    """Rest points of the strips of one piece: three columns, belt / middle / hem, on the middle surface of the cloth."""
    v = LOIN[q]; v = v.reshape(2, NR, NC, 3).mean(0); cols = np.array([1.6, 6.5, 11.4]); rows = [0.45, 3.0, 6.0]; at = lambda r, c: (1 - r % 1) * ((1 - c % 1) * v[int(r), int(c)] + (c % 1) * v[int(r), min(int(c) + 1, NC - 1)]) + (r % 1) * ((1 - c % 1) * v[min(int(r) + 1, NR - 1), int(c)] + (c % 1) * v[min(int(r) + 1, NR - 1), min(int(c) + 1, NC - 1)]); return [[at(r, c) for r in rows] for c in cols]
def loin_weights(ix, n):
    """Weights of the cloth's vertices: across between two strips, down from the belt to the first and second link."""
    out = np.zeros((2 * 2 * NR * NC, n)); k = 0
    for q in 'FB':
        for _ in range(2):
            for r in range(NR):
                for c in range(NC):
                    x = np.clip((c - 1.6) / 4.9, 0, 2); i = min(int(x), 1); f = x - i; b = np.clip((r - .45) / .8, 0, 1); lo = np.clip((r - 2.1) / 1.8, 0, 1)
                    for col, w in ((i, 1 - f), (i + 1, f)): out[k, ix[f'Loin{q}{col}']] += w * b * (1 - lo); out[k, ix[f'Loin{q}{col}b']] += w * b * lo
                    out[k, ix['B_Pelvis']] += 1 - b; k += 1
    return out
def skeleton(K):
    cf = tuple(gear.cloth(K, b, False)[0] for b in (False, True)); LOIN['F'], LOIN['B'] = cf
    J = K.J; H, T, Pa = {}, {}, {}
    def add(n, p, h, t): H[n], T[n], Pa[n] = np.array(h, float), np.array(t, float), p
    add('B_Pelvis', '', (J['upperleg01.L'][0] + J['upperleg01.R'][0]) / 2 + [0, 0, .03], J['spine04'][0]); add('B_Spine', 'B_Pelvis', J['spine04'][0], J['spine02'][0]); add('B_Spine1', 'B_Spine', J['spine02'][0], J['spine01'][0]); add('B_Spine2', 'B_Spine1', J['spine01'][0], J['neck01'][0]); add('B_Neck', 'B_Spine2', J['neck01'][0], J['head'][0]); add('B_Head', 'B_Neck', J['head'][0], J['head'][0] + [0, 0, .14])
    for s, q in (('L', '.L'), ('R', '.R')):
        b = f'B_{s}_'; j = lambda n, e=0: J[n + q][e]
        add(b + 'Clavicle', 'B_Spine2', j('clavicle'), j('upperarm01')); add(b + 'UpperArm', b + 'Clavicle', j('upperarm01'), j('lowerarm01')); add(b + 'UpperArmTwist', b + 'UpperArm', (j('upperarm01') + j('lowerarm01')) / 2, j('lowerarm01')); add(b + 'Forearm', b + 'UpperArm', j('lowerarm01'), j('wrist')); add(b + 'ForearmTwist', b + 'Forearm', (j('lowerarm01') + j('wrist')) / 2, j('wrist')); add(b + 'Hand', b + 'Forearm', j('wrist'), j('finger3-1'))
        for f in range(5):
            for k in range(3): n = b + f'Finger{f}' + (str(k) if k else ''); add(n, b + 'Hand' if k == 0 else b + f'Finger{f}' + (str(k - 1) if k > 1 else ''), j(f'finger{f + 1}-{k + 1}'), j(f'finger{f + 1}-{k + 1}', 1))
        add(b + 'Thigh', 'B_Pelvis', j('upperleg01'), j('lowerleg01')); add(b + 'Calf', b + 'Thigh', j('lowerleg01'), j('foot')); add(b + 'Foot', b + 'Calf', j('foot'), j('toe3-1')); add(b + 'Toe0', b + 'Foot', j('toe3-1'), j('toe3-3', 1))
    # loincloth: front (F) and back (B) piece, three strips of two links each, hung from the pelvis; the spear's own joint in the left hand
    for q in 'FB':
        for c, X in enumerate(loin(q)): add(f'Loin{q}{c}', 'B_Pelvis', X[0], X[1]); add(f'Loin{q}{c}b', f'Loin{q}{c}', X[1], X[2])
    tv = headgear.all_(K, False)['twigs'][0]
    for i, q in enumerate((1, -1)): v = tv[tv[:, 0] * q > 0]; add(f'B_Twig{i}', 'B_Head', v[v[:, 2] < v[:, 2].min() + .015].mean(0), v[v[:, 2] > v[:, 2].max() - .03].mean(0))      # so that the leaves fold up when he lies on his back
    N = list(H); return N, [N.index(Pa[n]) if Pa[n] else -1 for n in N], np.array([H[n] for n in N]), np.array([T[n] for n in N])
def four(W): i = np.argsort(-W, 1)[:, 4:]; W = W.copy(); np.put_along_axis(W, i, 0, 1); W[W < .01] = 0; return W / W.sum(1)[:, None]
if __name__ == '__main__':
    K = Skin(); N, Pa, H, T = skeleton(K); ix = {n: i for i, n in enumerate(N)}; B = np.zeros((NB, len(N))); [np.add.at(B, (slice(None), ix[jmap(n)]), K.W[:, i]) for i, n in enumerate(K.names)]; miss = [n for n in map(jmap, K.names) if n not in ix]; assert not miss, miss
    e0 = np.concatenate([K.F[:, [i, (i + 1) % K.F.shape[1]]] for i in range(K.F.shape[1])]); e0 = np.vstack([e0, e0[:, ::-1]]); dg = np.bincount(e0[:, 0], minlength=NB).astype(float)
    for s in 'LR':                                         # the twist joint takes hold only below the armpit; there breast, shoulder and arm run into each other over a wider strip
        u, tw = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_UpperArmTwist']; a, b = H[u], T[u]; k = ss(.34, .62, (K.B[:NB] - a) @ (b - a) / ((b - a) @ (b - a))); mv = B[:, tw] * (1 - k); B[:, tw] -= mv; B[:, u] += mv
        c = np.array([.180 if s == 'L' else -.180, .045, 1.295]); f = ss(.170, .070, np.linalg.norm(K.B[:NB] - c, axis=1))[:, None]; cl = ix[f'B_{s}_Clavicle']; mv = B[:, ix['B_Spine2']] * .70 * ss(.17, .05, np.linalg.norm(K.B[:NB] - c, axis=1)); B[:, ix['B_Spine2']] -= mv; B[:, cl] += mv      # the skin over the shoulder blade goes with it
        for _ in range(45): A = np.zeros_like(B); np.add.at(A, e0[:, 0], B[e0[:, 1]]); A /= np.maximum(dg, 1)[:, None]; B = B * (1 - .6 * f) + A * .6 * f
        ds = np.linalg.norm(K.B[:NB] - c, axis=1); s1, s2 = ix['B_Spine1'], ix['B_Spine2']      # neighbours must keep the same four joints, or the cut to four makes steps
        for a_, b_, g in ((tw, u, ss(.170, .130, ds)), (s1, s2, ss(.120, .050, ds)), (ix['B_Spine'], s1, ss(.200, .150, ds)), (ix['B_Neck'], s2, ss(.200, .150, ds))): mv = B[:, a_] * g; B[:, a_] -= mv; B[:, b_] += mv
    f = ss(.085, .030, np.linalg.norm(K.B[:NB] - [0, -.01, .84], axis=1))[:, None]
    for _ in range(10): A = np.zeros_like(B); np.add.at(A, e0[:, 0], B[e0[:, 1]]); A /= np.maximum(dg, 1)[:, None]; B = B * (1 - .6 * f) + A * .6 * f      # between the legs
    d = np.load(P / 'work/low.npz'); V, F, cid, eye = d['V'], d['F'], d['cid'], d['eye']; W = np.zeros((len(V), len(N))); W[cid >= 0] = B[cid[cid >= 0]]; W[cid < 0, ix['B_Head']] = 1; W[:, :] = np.where(W.sum(1)[:, None] > 0, W, 0)
    Vs, Fs, Ws, pt, names, m = [V], [F], [W], [np.zeros(len(V), int)], ['skin'], len(V); tree = cKDTree(K.B); rigid = {'hair': 'B_Head', 'band': 'B_Head', 'belt': 'B_Pelvis', 'mount': 'B_Pelvis', 'gem': 'B_Pelvis', 'sheath': 'B_Pelvis', 'knife': 'B_Pelvis', 'cloth': 'B_Pelvis'}
    zb = gear.belt(K, False)[0][0][:, 2]; arms = [i for i, n in enumerate(N) if '_L_' in n or '_R_' in n if 'Thigh' not in n]
    def belted(v, w): z = v[:, 2]; b_ = ss(zb.min() - .185, zb.min() - .055, z) * np.clip((zb.max() + .035 - z) / .03, 0, 1) * (w[:, arms].sum(1) < .05); w = w * (1 - .94 * b_[:, None]); w[:, ix['B_Pelvis']] += .94 * b_; return w      # the skin under and just below the belt goes with the belt
    W = belted(V, W); Ws[0] = W; BW = four(belted(K.B, B)); use = np.isin(BW.argmax(1), [ix[n] for n in N if n in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck') or any(q in n for q in ('Thigh', 'Calf', 'Foot', 'Toe', 'Clavicle'))]); BF = tris(K.F[use[K.F].all(1)])      # complete body without hidden holes: what cloth, hands and spear are tested against
    for k, (v, f) in {**headgear.all_(K, False), **gear.all_(K, False)}.items():
        f = tri(f); f = f[np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-9]; w = np.zeros((len(v), len(N)))
        if k == 'cloth': w = loin_weights(ix, len(N))
        elif k in rigid:
            w[:, ix[rigid[k]]] = 1
            if k == 'hair': q = .96 * ss(K.EZ - .030, K.EZ - .108, v[:, 2])[:, None]; a_, i = tree.query(v, k=8); u = 1 / (a_ + 2e-3); w = (1 - q) * w + q * np.einsum('vk,vkj->vj', u / u.sum(1)[:, None], BW[i])      # the ends lie on the neck: they go with the skin there
        elif k in ('twigs', 'stalks'): w[v[:, 0] > 0, ix['B_Twig0']] = 1; w[v[:, 0] <= 0, ix['B_Twig1']] = 1
        elif k == 'stick': w[:, [ix['B_Pelvis'], ix['B_Spine'], ix['B_Spine1'], ix['B_Spine2']]] = [0, 0, .35, .65]
        else: q, i = tree.query(v, k=6); u = 1 / (q + 1e-3); w = np.einsum('vk,vkj->vj', u / u.sum(1)[:, None], BW[i])
        if k == 'strap': nt = len(gear.strap(K, False)[2][0]); w[-nt:] = 0; w[-nt:, [ix['B_Pelvis'], ix['B_Spine'], ix['B_Spine1'], ix['B_Spine2']]] = [0, 0, .35, .65]      # the ties go with the stick
        Vs.append(v); Fs.append(f + m); Ws.append(w); pt.append(np.full(len(v), len(names))); names.append(k); m += len(v)
    W = four(np.vstack(Ws)); F = np.vstack(Fs); np.savez_compressed(P / 'work/rig.npz', V=np.vstack(Vs), F=F, part=np.concatenate(pt), parts=np.array(names), joints=np.array(N), parent=np.array(Pa), head=H, tail=T, W=W, BV=K.B, BF=BF, BW=BW, eye=np.r_[eye, np.zeros(len(F) - len(eye), int)]); print('rig', len(N), 'joints,', len(F), 'triangles, most influences', int((W > 0).sum(1).max()), 'weights sum', W.sum(1).min().round(4), W.sum(1).max().round(4))
