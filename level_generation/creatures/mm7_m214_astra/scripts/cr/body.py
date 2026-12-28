"""Step 1: the woman under the clothes. MakeHuman base mesh (CC0, mh.py) with the build of shape.json, laid exactly on the joints of joints.py in the bind pose:
arms and legs turned to the rig's directions, every bone stretched along its own axis, the trunk moved by smooth maps of height, the hands laid rigidly on the rig's knuckles.
Writes work/cr/body.npz: V (cage, metres), F (quads), W (rig weights, 68 joints), J (own joints), grp shares used by the garments."""
import json, sys
from scipy.interpolate import PchipInterpolator as PC
from mh import *
import joints as RIG
ID = json.loads((P / 'scripts/cr/face_ids.json').read_text())
def kabsch(a, b): ca, cb = a.mean(0), b.mean(0); u, s, v = np.linalg.svd((a - ca).T @ (b - cb)); d = np.sign(np.linalg.det(v.T @ u.T)); R = v.T @ np.diag([1, 1, d]) @ u.T; return R, cb - R @ ca
def stretch(a, b, A, B): R = between(b - a, B - A); u = unit(B - A); k = np.linalg.norm(B - A) / np.linalg.norm(b - a); S = (np.eye(3) + (k - 1) * np.outer(u, u)) @ R; return S, A - S @ a
def posed(T):
    V, F = shaped({'macro': T['macro'], 'upper': T['upper'], 'face': T['face'], 'targets': T['targets']}, T['face_targets']); J, par = joints(V); lo = V[:NB, 2].min(); K = T['crown'] / (V[:NB, 2].max() - lo); fix = lambda a: (np.asarray(a) - [0, 0, lo]) * K
    V = fix(V); J = {n: fix(a) for n, a in J.items()}; names, W = weights(); S = Pose(J, par); r = lambda n: RIG.pos[RIG.ix[n]]
    for s, k in (('.L', 'L'), ('.R', 'R')):
        q = lambda n: r(f'B_{k}_{n}'); S.aim('upperarm01' + s, 'lowerarm01' + s, q('Forearm') - q('UpperArm')); S.aim('lowerarm01' + s, 'wrist' + s, q('Hand') - q('Forearm')); S.aim('upperleg01' + s, 'lowerleg01' + s, q('Calf') - q('Thigh')); S.aim('lowerleg01' + s, 'foot' + s, q('Foot') - q('Calf'))
        root = [f'finger{f}-1{s}' for f in range(1, 6)]; a = np.array([S.at(n) for n in root]); b = np.array([q(f'Finger{f}') for f in range(5)]); R, t = kabsch(np.vstack([a, [S.at('wrist' + s)] * 3]), np.vstack([b, [q('Hand')] * 3])); S.turn('wrist' + s, R)
        for f in range(5):
            for j in (1, 2): S.aim(f'finger{f + 1}-{j}{s}', f'finger{f + 1}-{j + 1}{s}', q(f'Finger{f}{j}') - q(f'Finger{f}' + ('' if j == 1 else str(j - 1))))
            S.turn(f'finger{f + 1}-3{s}', S.R[f'finger{f + 1}-2{s}'] @ S.R[f'finger{f + 1}-3{s}'].T)
        d = S.at('toe3-1' + s) - S.at('foot' + s); w = q('Toe0') - q('Foot'); S.turn('foot' + s, rot([0, 0, 1], np.arctan2(w[0], -w[1]) * 1. - np.arctan2(d[0], -d[1])))
        # the sole flat again after the shin was turned
        i = [names.index(n) for n in names if n.endswith(s) and n.startswith(('foot', 'toe'))]; X = S.skin(V[:NB], names, W); g = W[:, i].sum(1) > .95; Y = X[g]; m = lambda y0, y1: Y[(Y[:, 1] > y0) & (Y[:, 1] < y1)][:, 2].min(); y0, y1 = Y[:, 1].min(), Y[:, 1].max(); L = y1 - y0; h, t_ = m(y1 - .2 * L, y1), m(y0 + .18 * L, y0 + .40 * L); S.turn('foot' + s, rot([1, 0, 0], np.arctan2(t_ - h, .60 * L)))
    X = S.skin(V[:NB], names, W); J = {n: np.array([S.at(n), S.at(n, 1)]) for n in J}; return X, F, J, names, W
GROUP = [('UpperArm', ('upperarm01', 'upperarm02')), ('Forearm', ('lowerarm01', 'lowerarm02')), ('Thigh', ('upperleg01', 'upperleg02')), ('Calf', ('lowerleg01', 'lowerleg02')), ('Foot', ('foot',)), ('Toe0', tuple(f'toe{i}-{j}' for i in range(1, 6) for j in (1, 2, 3)))]
def fitted(T):
    """the posed woman moved onto the rig's joints"""
    X, F, J, names, W = posed(T); r = lambda n: RIG.pos[RIG.ix[n]]; zm, ym, xm = (PC(*np.array(T[k]).T) for k in ('zmap', 'ymap', 'xmap')); phi = lambda p: np.c_[p[:, 0] * xm(p[:, 2]), p[:, 1] + ym(p[:, 2]), zm(p[:, 2])]; O = np.zeros_like(X); used = np.zeros(NB); at = {}
    def put(ns, S, t):
        nonlocal O, used
        w = W[:, [names.index(n) for n in ns if n in names]].sum(1); O += w[:, None] * (X @ S.T + t); used += w; [at.__setitem__(n, (S, t)) for n in ns]
    for s in 'LR':
        q = lambda n: r(f'B_{s}_{n}'); e = lambda b: tuple(x + '.' + s for x in b); j = lambda n: J[n + '.' + s][0]
        put(e(GROUP[0][1]), *stretch(j('upperarm01'), j('lowerarm01'), q('UpperArm'), q('Forearm'))); put(e(GROUP[1][1]), *stretch(j('lowerarm01'), j('wrist'), q('Forearm'), q('Hand')))
        put(e(GROUP[2][1]), *stretch(j('upperleg01'), j('lowerleg01'), q('Thigh'), q('Calf'))); put(e(GROUP[3][1]), *stretch(j('lowerleg01'), j('foot'), q('Calf'), q('Foot')))
        k = T.get('foot', [1, 1, 1]); S = np.diag(k).astype(float); put(e(GROUP[4][1] + GROUP[5][1]), S, q('Foot') - S @ j('foot'))
        h = T.get('hand', 1.); put(e(('wrist',) + tuple(f'metacarpal{i}' for i in range(1, 5))), np.eye(3) * h, q('Hand') - h * j('wrist'))
        for f in range(5):
            for i in range(3): n = f'Finger{f}' + (str(i) if i else ''); b = f'finger{f + 1}-{i + 1}.{s}'; S = np.eye(3) * h; put((b,), S, q(n) - S @ J[b][0])
    O += (1 - used)[:, None] * phi(X); K = {}
    for n in J: K[n] = np.array([at[n][0] @ x + at[n][1] if n in at else phi(x[None])[0] for x in J[n]])
    m = mirror_map(); O = .5 * (O + O[m] * [-1, 1, 1]); return O, F, K, names, W
def jmap(n):
    s = '_L_' if n.endswith('.L') else '_R_'; b = n[:-2] if n[-2:] in ('.L', '.R') else n
    for k, v in (('pelvis', 'B_Pelvis'), ('root', 'B_Pelvis'), ('spine05', 'B_Pelvis'), ('spine04', 'B_Spine'), ('spine03', 'B_Spine1'), ('spine02', 'B_Spine1'), ('spine01', 'B_Spine1'), ('breast', 'B_Spine1'), ('neck', 'B_Neck')):
        if b.startswith(k): return v
    for k, v in (('clavicle', 'Clavicle'), ('shoulder01', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(k): return 'B' + s + v
    if b.startswith('finger'): f, j = int(b[6]) - 1, int(b[8]) - 1; return f'B{s}Finger{f}' + (str(j) if j else '')
    return 'B_Head'
def share(W, names, *k): return W[:, [i for i, n in enumerate(names) if any(n.startswith(q) for q in k)]].sum(1)
if __name__ == '__main__':
    T = json.loads((P / 'scripts/cr/shape.json').read_text()); V, F, J, names, W = fitted(T)
    np.savez_compressed(P / 'work/cr/fit.npz', V=V, F=F, W=W, names=np.array(names), jn=np.array(list(J)), jp=np.array(list(J.values())))
    print('crown', V[:, 2].max().round(4), 'floor', V[:, 2].min().round(4), 'eye', J['eye.L'][0].round(4), 'head joint', J['head'][0].round(3)); w = share(W, names, 'foot', 'toe') > .5; w &= V[:, 0] > 0; print('foot length', np.ptp(V[w, 1]).round(3), 'width', np.ptp(V[w, 0]).round(3), 'y', V[w, 1].min().round(3), V[w, 1].max().round(3), 'z', V[w, 2].min().round(4))
    import fast; S1, F1 = subdivide(NB, F.tolist()); v = S1 @ V; f = tris(F1); c = np.full((len(f), 3), .42)
    g = RIG.g0; gv, gf = g['v'], g['f']; gm = g['mats'][g['mat']]; k = np.isin(gm, ['Vest', 'Skin', 'Arm', 'Trousers', 'Hair', 'Face', 'Foot', 'Neck', 'Ear', 'Guard', 'Wrap']); 
    fast.save([[fast.draw(v, f, c, a, 0, (0, 0, .86), 1.85, 900, 2)[:, 200:700] for a in (0, -45, -90, 180)], [fast.draw(gv, gf[k], np.full((k.sum(), 3), .42), a, 0, (0, 0, .86), 1.85, 900, 2)[:, 200:700] for a in (0, -45, -90, 180)]], P / 'work/tmp/fit.png')
