"""Claude round: puts the new parts (work/parts, metres) into the files the old chain reads: work/mesh.json, work/cages.json is no longer used, work/sculpt.npz (mm). Hands, bones, weights of cloth and gear come from work/astra_last.
Then: ONLY0=1 python3 export.py"""
from nb import *
import newbones, nudge; bones, old = json.loads((W / 'astra_last/mesh.json').read_text()); bones = newbones.bones(bones); O = {p[0]: p for p in old}; ss_ = lambda x, a, b: ss(a, b, x); g = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
def face_w(p):                                             # the same field as before (fit.py), on the new points
    x, y, z = p.T; fr = ss_(-y, 20, 75); top = ss_(z, 1424 + 20 * fr, 1502 + 28 * fr);      # in front the double chin belongs half to the neck: with the head's weight alone it went through the collar when he looks down
    neck = ss_(z, 1350, 1440); ch = g(np.abs(x), 54, 32) * g(z, 1566, 37) * ss_(-y, 2, 68) * top; return [{k: float(q) for k, q in dict(Head=t - c, Cheeks=c, Neck=n - t, Spine2=1 - n).items() if q > 1e-6} for t, n, c in zip(top, neck, ch)]
def close(T):                                              # hidden ends (neck, waist, cuffs) closed with fans, as before: the probes need a closed garment
    e = {(int(a), int(b)) for t in T for a, b in zip(t, np.roll(t, -1))}; nx = {b: a for a, b in e if (b, a) not in e}; add = []
    while nx:
        a = next(iter(nx)); lp = [a]; b = nx.pop(a)
        while b != a: lp.append(b); b = nx.pop(b)
        add += [(lp[0], lp[i], lp[i + 1]) for i in range(1, len(lp) - 1)]; print('closed a loop of', len(lp))
    return np.vstack([T, np.array(add, int).reshape(-1, 3)]), len(add)
def armhole(w, v):
    w = [dict(q) for q in w]; n0 = len(w) - 588; ring = np.r_[np.zeros(n0, int), np.tile(np.repeat(np.arange(1, 22), 14), 2)]
    for a, s in ((0, 'R_'), (1, 'L_')):
        c, u = s + 'Clavicle', s + 'UpperArm'; sl = n0 + 294 * a + np.arange(294)
        for i in sl[ring[sl] <= 7]: w[i] = {'Spine2': .10, c: .90} if ring[i] <= 5 else {c: .55, u: .45} if ring[i] == 6 else {c: .22, u: .78}
        rim = v[sl[:14]]; d = np.array([np.linalg.norm(rim - p, axis=1).min() for p in v[:n0]]); k = .90 * ss(118, 14, d) * ss(8, 75, np.array([np.linalg.norm(v[n0 - 28:n0] - p, axis=1).min() for p in v[:n0]]))      # nothing at the neckline: its trim stays with the chest
        for i in range(n0):                                # cloth of the trunk round the hole
            if (v[i, 0] < 0) != (a == 0): continue
            q = {b: x for b, x in w[i].items() if b not in (c, u)}; t = sum(q.values()); q = {b: x / t * (1 - k[i]) for b, x in q.items()} if t > 0 else {'Spine2': 1 - k[i]}
            if k[i] > 1e-3: q[c] = float(k[i])
            q = dict(sorted(q.items(), key=lambda x: -x[1])[:4]); t = sum(q.values()); w[i] = {b: float(x / t) for b, x in q.items() if x / t > 1e-6}
    return w
def carried(p, mv):                                       # game mesh and detailed mesh take the same small move: each detailed point the one of the place on the game mesh it lies on
    T, _ = tris(p.lf); t = Tree(p.lv, T); q, i, _ = t.near(p.v); A, B, C_ = (p.lv[T[i, k]] for k in range(3)); u, v, w = B - A, C_ - A, q - A; d = lambda a, b: (a * b).sum(1); k = np.maximum(d(u, u) * d(v, v) - d(u, v) ** 2, 1e-18); y = np.clip((d(v, v) * d(w, u) - d(u, v) * d(w, v)) / k, 0, 1); z = np.clip((d(u, u) * d(w, v) - d(u, v) * d(w, u)) / k, 0, 1); m = mv[T[i, 0]] * (1 - y - z)[:, None] + mv[T[i, 1]] * y[:, None] + mv[T[i, 2]] * z[:, None]
    return type('P', (), dict(lv=p.lv + mv, v=p.v + m, f=p.f, lf=p.lf, m=p.m, lm=p.lm))
def tailored(p):                                           # stop C2: elbow without a fold turned inside (elbow.py), opening of the cuff a third narrower
    n0 = len(p.lv) - 588; mv = np.zeros_like(p.lv); E_ = np.load(W / 'elbow.npz')
    for a, b in enumerate(('R_', 'L_')):
        I = n0 + 294 * a + np.arange(294); mv[I] = E_[b] / 1000; ax = np.subtract(bones[b + 'Hand'][0], bones[b + 'Forearm'][0]); ax = ax / np.linalg.norm(ax)
        for r, k in ((16, .985), (17, .965), (18, .945), (19, .885), (20, .90)): j = I[r * 14:r * 14 + 14]; x = p.lv[j]; d = x - x.mean(0); d = d - np.outer(d @ ax, ax); mv[j] += d * (k - 1)
    (W / 'elbow_in_mesh.json').write_text('true'); return carried(p, mv)
def tucked(p):                                             # stop C2: the lower edge of the hair ends 2 mm inside the skin of the game mesh; it stood off it in places and one saw through below it
    s_ = load('Skin'); t = Tree(s_.lv, tris(s_.lf)[0]); T, _ = tris(p.lf); e = {(int(a), int(b)) for x in T for a, b in zip(x, np.roll(x, -1))}; rim = np.unique([a for a, b in e if (b, a) not in e]); rim = rim[p.lv[rim, 2] < 1.683]; q, i, d = t.near(p.lv[rim]); n = np.cross(t.V[t.T[i, 1]] - t.V[t.T[i, 0]], t.V[t.T[i, 2]] - t.V[t.T[i, 0]]); n = n / np.linalg.norm(n, axis=1)[:, None]; mv = np.zeros_like(p.lv); gap = ((p.lv[rim] - q) * n).sum(1); mv[rim] = -n * np.clip(gap + .002, 0, .004)[:, None]; print('hair edge off the game skin, mm', (gap * 1000).min().round(1), (gap * 1000).max().round(1), 'points', len(rim)); return type('P', (), dict(lv=p.lv + mv, v=p.v, f=p.f, lf=p.lf, m=p.m, lm=p.lm))
MAT = {'skin': 'Skin', 'lip': 'Lips', 'pupil': 'Pupil', 'iris': 'Iris', 'eye': 'White', 'hair': 'Hair', 'cap': 'Cap', 'band': 'Band'}; out, sc = [], {}
NEW = [('Collar', 'Collar'), ('Binding', 'Binding'), ('Belt', 'Belt'), ('Loop', 'Loop'), ('Tail', 'Tail'), ('Buckle', 'Buckle'), ('Tab-1', 'Tab-1'), ('Tab1', 'Tab1'), ('Purse', 'Purse'), ('Flap', 'Flap'), ('Latch', 'Latch'), ('Stud', 'Stud'), ('Robe', 'Robe'), ('R_Boot', 'R_Boot'), (None, 'R_Palm'), ('L_Boot', 'L_Boot'), (None, 'L_Palm'), ('Doublet', 'Doublet'), ('Skin', 'Face'), ('Eye.L', 'LEye'), ('Eye.R', 'REye'), ('Hair', 'Crop'), ('Cap', 'Cap'), ('Club', 'Club')]
print('old parts', list(O)); S0 = np.load(W / 'astra_last/sculpt.npz'); HN = np.load(W / 'hands.npz')
for src, name in NEW:
    if src is None:                                        # hands.py and handlow.py (stop A2); before that Astra's from S0
        s_ = name[0]; bk = [x if x.startswith('Skirt') else x for x in HN[s_ + '_b'].tolist()]; lw = HN[s_ + '_lw']; hw_ = np.array(bones[s_ + '_Hand'][0], float); out.append((name, nudge.palm(s_, HN[s_ + '_lv'], lw, bk, hw_).tolist(), HN[s_ + '_lf'].tolist(), HN[s_ + '_lm'].tolist(), [{bk[i]: float(q) for i, q in enumerate(r) if q > 1e-6} for r in lw]))
        sc |= {name + '_v': nudge.palm(s_, HN[s_ + '_v'], HN[s_ + '_w'], bk, hw_).astype('f4'), name + '_f': HN[s_ + '_f'].astype('i4'), name + '_m': HN[s_ + '_m'], name + '_bones': np.array([list(bones).index(x) for x in bk]), name + '_weights': HN[s_ + '_w'].astype('f4')}; continue
    p = load(src)
    if name.endswith('Boot'):                              # the leg under the skirt is seen by nobody: 11 % thinner from 430 up, else the knee comes through the cloth when he kneels
        zr = p.lv[:, 2]; o_ = np.argsort(zr); cx, cy = (np.interp(np.linspace(0, .7, 60), zr[o_], np.convolve(np.pad(p.lv[o_, c], 12, 'edge'), np.ones(25) / 25, 'valid')) for c in (0, 1)); p = type('P', (), dict(lv=p.lv.copy(), v=p.v.copy(), f=p.f, lf=p.lf, m=p.m, lm=p.lm))
        for q_ in (p.lv, p.v):
            k_ = 1 - .11 * ss_(q_[:, 2], .40, .50); z_ = np.linspace(0, .7, 60)
            for c, m_ in ((0, cx), (1, cy)): mid = np.interp(q_[:, 2], z_, m_); q_[:, c] = mid + (q_[:, c] - mid) * k_
    if name == 'Doublet': p = tailored(p)
    if name == 'Crop': p = tucked(p)
    p = nudge.part(name, p)      # final review 2
    T, i = tris(p.lf); m = [MAT.get(x, x) for x in p.lm[i]]; m = ['Shadow' if name == 'Face' and x == 'Pupil' else x for x in m]; v = p.lv * 1000; a = np.linalg.norm(np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]), axis=1); assert a.min() > 1e-3, (name, 'flat triangle', a.min())
    if name == 'Doublet': T, k_ = close(T); m = list(m) + ['Tunic'] * k_
    if name == 'Face': w = face_w(v)
    elif name == 'Doublet':                                # final review 1: the armhole turns as one ring with the bone Clavicle, which shoulders.py turns half way with the arm about the shoulder joint; sleeve rows follow from there                                # review of stop A2: the back of the tunic hung on the joint of the belly and left the belt when he leans: a rim one could look into. Behind and beside him the cloth above the belt stays with the pelvis
        w = armhole(json.loads((W / 'plain_weights.json').read_text())['Doublet'], v); assert len(w) == len(v); kb = ss_(v[:, 1], -95, 10) * ss_(v[:, 2] - .116 * np.maximum(v[:, 1], 0), 1190, 985) * (np.arange(len(v)) < len(v) - 588)
        for q, k_ in zip(w, kb):
            t_ = sum(q.get(j, 0) for j in ('Belly', 'Spine1')) * float(k_)
            if t_ > 1e-6: [q.__setitem__(j, q[j] * (1 - float(k_))) for j in ('Belly', 'Spine1') if j in q]; q['Pelvis'] = q.get('Pelvis', 0) + t_
        w = [{j: x for j, x in q.items() if x > 1e-6} for q in w]
    elif name in ('LEye', 'REye', 'Crop', 'Cap'): w = [{'Head': 1.}] * len(v)
    elif name == 'Binding': w = [{'Spine2': 1.}] * len(v)
    elif name == 'Collar': w = [{'Spine2': 1 - q, 'Neck': q} if q else {'Spine2': 1.} for q in np.minimum(.97, np.repeat([0, .08, .16, .50, .58, .70], 28) * (1 + ss_(-v[:, 1], 20, 90) * np.repeat([0, 0, 0, .33, .39, .15], 28)) * (1 + ss_(v[:, 1], 15, 75) * np.repeat([0, .3, .6, .5, .5, .36], 28)))]      # rows from the trim up, over the edge and down inside: the collar leans on the neck
    elif name == 'Loop': w = [{'Loop': 1.}] * 40 + [{'Pelvis': 1.}] * (len(v) - 40)      # ring on its hinge, strap on the belt
    elif name in ('Tab-1', 'Tab1'): w = [{k: float(q) for k, q in (('Pelvis', t_), ('Satchel', 1 - t_)) if q > 1e-6} for t_ in ss_(v[:, 2], 862, 892)]      # the straps stay on the belt above and go with the purse below
    elif name == 'Buckle': w = [{'BeltEnd': 1.}] * len(v)
    elif name == 'Robe':                                   # the lining (rows 12 to 14) moves with the cloth at its own height, not with its row: else it cuts through the hem when the skirt swings
        w = [dict(q) for q in O[name][4]]; assert len(w) == len(v) == 540; Rv = v.reshape(15, 36, 3)
        for r, k0, k1, k2 in ((3, .88, .12, 0), (4, .46, .49, .05), (5, .14, .70, .16), (6, .03, .46, .51), (7, 0, .33, .67)):      # stop C2: the share of the three joints runs in a curve down the cloth, not in straight pieces: over a knee it made one corner
            for c in range(36):
                q = {}
                for b, x in w[r * 36 + c].items(): j = b.split('_')[0]; q[j] = q.get(j, 0) + x
                q = dict(sorted({f'{j}_{l}': x * k for j, x in q.items() for l, k in enumerate((k0, k1, k2)) if x * k > 1e-6}.items(), key=lambda y: -y[1])[:4]); t = sum(q.values()); w[r * 36 + c] = {b: x / t for b, x in q.items()}
        for c in range(36):
            for r in (12, 13, 14):
                z = Rv[r, c, 2]; k = next((k for k in range(10, -1, -1) if Rv[k, c, 2] >= z), 0); t = float(np.clip((Rv[k, c, 2] - z) / max(1e-6, Rv[k, c, 2] - Rv[k + 1, c, 2]), 0, 1)); mix = {}
                for q, f_ in ((w[k * 36 + c], 1 - t), (w[(k + 1) * 36 + c], t)):
                    for b, x in q.items(): mix[b] = mix.get(b, 0) + x * f_
                mix = dict(sorted(mix.items(), key=lambda x: -x[1])[:4]); n_ = sum(mix.values()); w[r * 36 + c] = {b: x / n_ for b, x in mix.items() if x / n_ > 1e-6}
    else: w = O[name][4]; assert len(w) == len(v), name
    if name == 'Robe':                                     # final review 1: the lid inside the skirt was cut across from side to side: its long edges came through the sagging back panel of the kneeling and lying man. Now a fan round a middle point: no edge runs along the cloth
        lid = (T >= 504).all(1); m = [x for x, q in zip(m, lid) if not q] + ['Lining'] * 36; e_ = {(int(a), int(b)) for t in T[~lid] for a, b in zip(t, np.roll(t, -1))}; rim = [(b, a) for a, b in e_ if (b, a) not in e_]; assert len(rim) == 36, len(rim); T = np.vstack([T[~lid], [(a, b, 540) for a, b in sorted(rim)]]); v = np.vstack([v, [0, -10, 440]]); w = w + [{f'Skirt{k}_1': .25 for k in (0, 3, 6, 9)}]
    out.append((name, v.tolist(), T.tolist(), m, w)); Td, j = tris(p.f); sc[name + '_v'] = (p.v * 1000).astype('f4'); sc[name + '_f'] = Td.astype('i4'); sc[name + '_m'] = np.array([MAT.get(x, x) for x in p.m[j]], 'U12')
for k in ('Locks', 'Brows'): p = load(k); T, _ = tris(p.f); sc[k + '_v'] = (p.v * 1000).astype('f4'); sc[k + '_f'] = T.astype('i4')
assert out[-1][0] == 'Club'; (W / 'mesh.json').write_text(json.dumps([bones, out])); np.savez(W / 'sculpt.npz', **sc); n = {p[0]: len(p[2]) for p in out}; print('LOD0 body', sum(n.values()) - n['Club'], 'club', n['Club'], n); print('detailed', sum(len(sc[k]) for k in sc if k.endswith('_f')))
