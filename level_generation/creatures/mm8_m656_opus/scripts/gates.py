"""Every frame of every clip on the real game mesh, without Blender: gates.py [clip ...]. Blade and guard against the body, sword hand and forearm against the body, shoulder plates against head, helmet and horns, legs through the skirt, scabbard,
floor, edge stretch per part, wrist, jumps, planted feet, head movement in gaits. Prints FAIL / LOOK / ok lines."""
import sys
from posed import *
from nb import Tree
c = dict(np.load(P / 'work/clips.npz')); names = sys.argv[1:] or sorted({k.split('|')[0] for k in c}); FP = np.array(PARTS)[part[FC[:, 0]]]; E = np.unique(np.sort(np.vstack([FC[:, [0, 1]], FC[:, [1, 2]], FC[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L0 > .004]; L0 = L0[L0 > .004]; EP = np.array(PARTS)[part[E[:, 0]]]
def F_(*k): return FC[np.isin(FP, k)]
def sub(T): u, i = np.unique(T, return_inverse=True); return u, i.reshape(-1, 3)
ARM = [f'{x}.R' for x in ('Hand', 'Cuff', 'Forearm', 'Elbow', 'Spikes', 'Crook', 'UpperArm', 'Shirt', 'Pauldron')]; BODY = [n for n in PARTS if n not in ARM and n not in ('LimbStuds', 'Studs', 'BeltPlates', 'Eye')]; ARML = [a.replace('.R', '.L') for a in ARM]
SB, SH, SAL, SSK = F_(*BODY), F_('Skin', 'Helmet', 'Horn.L', 'Horn.R', 'Socket.L', 'Socket.R', 'Hair', 'Locks', 'Moustache', 'Nasal'), F_('Hand.L', 'Cuff.L', 'Forearm.L'), F_('Tunic', 'Tabs')
SWV, SWF, _ = PROP['Sword']; SWT = np.array([t for q in SWF for t in ([q[:3]] if len(q) < 4 or q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]])]); SWE = np.unique(np.sort(np.vstack([SWT[:, [0, 1]], SWT[:, [1, 2]], SWT[:, [2, 0]]]), 1), axis=0); OUT = SWV[:, 1] > .045      # blade and guard only: the grip belongs in the fist
SWE = SWE[OUT[SWE].all(1)]; SCV = PROP['Scabbard'][0]
SSK = SSK[(np.hypot(V[SSK][:, :, 0], V[SSK][:, :, 1] - V[SSK][:, :, 1].mean()) > .05).all(1)]      # without the dark ceiling inside the skirt
def hits(X, T, a, b, NT=None):
    """Segments a-b through the surface: how many, and which triangles."""
    d = b - a; l = np.linalg.norm(d, axis=1); k = l > 1e-6; t, i, _ = T.rays(a[k], d[k] / l[k, None], l[k]); return i[i >= 0]
def edges_of(T): return np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
EH, EPL = edges_of(F_('Hand.R', 'Cuff.R', 'Forearm.R', 'Elbow.R', 'Spikes.R')), {s: edges_of(F_(f'Pauldron.{s}')) for s in 'LR'}; ELH = edges_of(SAL); SCF = PROP['Scabbard'][1]; SCT = np.array([t for q in SCF for t in ([q[:3]] if len(q) < 4 or q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]])]); SCE = edges_of(SCT); SCE = SCE[(PROP['Scabbard'][0][SCE][:, :, 1] < -.05).all(1)]; SLG = F_('Trousers.L', 'Trousers.R', 'Fur.L', 'Fur.R', 'Boot.L', 'Boot.R', 'Tunic', 'Tabs', 'Hand.L', 'Cuff.L'); SLN = FP[np.isin(FP, ('Trousers.L', 'Trousers.R', 'Fur.L', 'Fur.R', 'Boot.L', 'Boot.R', 'Tunic', 'Tabs', 'Hand.L', 'Cuff.L'))]; ug, ig = sub(SLG); LFT = F_('Trousers.L', 'Trousers.R'); LFE = edges_of(LFT); LFE = LFE[(V[LFE][:, :, 2] < .80).all(1)]
bad = 0; S1_ = ix['B_Spine1']
def say(ok, look, text):
    global bad; ok = bool(ok); bad += not ok and not look; print(('  ok   ' if ok else '  LOOK ' if look else '  FAIL ') + text)
for n in names:
    R, p = c[n + '|R'], c[n + '|p']; N = len(R); X = skin(R, p); print(f'== {n} {N} frames, {(N - 1) / 30:.2f} s'); r = {k: [] for k in ('sword', 'arm', 'left', 'plateL', 'plateR', 'leg', 'scab')}; ub, ib = sub(SB); uh, ih = sub(SH); uk, ik_ = sub(SSK); mp = {}
    BT = FP[np.isin(FP, BODY)]; ARMF = F_(*ARM[2:]); ua, ia = sub(ARMF)
    for f in range(N):
        x = X[f]; tb = Tree(x[ub], ib); th = Tree(x[uh], ih); s = SWV @ R[f, ix['Sword']].T + p[f, ix['Sword']]
        i = hits(x, tb, s[SWE[:, 0]], s[SWE[:, 1]]); ax = hits(x, tb, *(R[f, ix['Sword']] @ np.array([[0, y, 0]]).T + p[f, ix['Sword']][:, None] for y in (.05, .78)) if False else (np.array([p[f, ix['Sword']] + R[f, ix['Sword']][:, 1] * .05]), np.array([p[f, ix['Sword']] + R[f, ix['Sword']][:, 1] * .78]))); i = np.r_[i, ax]; j = hits(x, Tree(x[ua], ia), s[SWE[:, 0]], s[SWE[:, 1]])
        if len(i): r['sword'].append((f, len(i), *sorted(str(z) for z in set(BT[i]))))
        if len(j): r['sword'].append((f, len(j), 'own arm'))
        i = hits(x, tb, x[EH[:, 0]], x[EH[:, 1]]);
        if len(i): r['arm'].append((f, len(i), *sorted(str(z) for z in set(BT[i]))))
        nb_ = ~np.isin(BT, ARML); un, in_ = sub(SB[nb_]); i = hits(x, Tree(x[un], in_), x[ELH[:, 0]], x[ELH[:, 1]])
        if len(i): r['left'].append((f, len(i), *sorted(str(z) for z in set(BT[nb_][i]))))
        s = SCV @ R[f, ix['Scabbard']].T + p[f, ix['Scabbard']]; i = hits(x, Tree(x[ug], ig), s[SCE[:, 0]], s[SCE[:, 1]])
        if len(i): r['scab'].append((f, len(i), *sorted(str(z) for z in set(SLN[i]))))
        i = hits(x, Tree(x[uk], ik_), x[LFE[:, 0]], x[LFE[:, 1]])
        if len(i): r['leg'].append((f, len(i)))
        for q in 'LR':
            i = hits(x, th, x[EPL[q][:, 0]], x[EPL[q][:, 1]])
            if len(i): r['plate' + q].append((f, len(i), *sorted(str(z) for z in set(FP[np.isin(FP, ('Skin', 'Helmet', 'Horn.L', 'Horn.R', 'Socket.L', 'Socket.R', 'Hair', 'Locks', 'Moustache', 'Nasal'))][i]))))
    for k, t in (('sword', 'blade or guard through the body'), ('arm', 'sword arm through the body'), ('left', 'left hand or forearm through the body'), ('plateL', 'left plate in head or hair'), ('plateR', 'right plate in head or hair'), ('scab', 'scabbard through leg, skirt or hand'), ('leg', 'thigh through skirt or tabs')):
        L = r[k]; say(not L, False, t + (f': {len(L)} frames {L[0][0]}..{L[-1][0]}, worst {max(L, key=lambda z: z[1])}' if L else ': none'))
    d = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; w = np.percentile(d, 99.5, axis=1).max(); q = np.unravel_index(d.argmax(), d.shape); pm = {str(k): round(float(d[:, EP == k].max()), 2) for k in np.unique(EP)}; pm = {k: v for k, v in sorted(pm.items(), key=lambda z: -z[1]) if v > 1.5}; say(d.max() <= 2.5, False, f'stretch: worst edge {d.max():.2f} ({EP[q[1]]} frame {q[0]}), by part {pm}')
    z = X[..., 2].min(1); sz = np.einsum('nij,vj->nvi', R[:, ix['Sword']], SWV)[..., 2].min(1) + p[:, ix['Sword'], 2]; cz = np.einsum('nij,vj->nvi', R[:, ix['Scabbard']], SCV)[..., 2].min(1) + p[:, ix['Scabbard'], 2]; say(min(z.min(), sz.min(), cz.min()) > -.004, False, f'floor: body {z.min() * 1000:.0f}, sword {sz.min() * 1000:.0f}, scabbard {cz.min() * 1000:.0f} mm; highest lowest point {z.max() * 1000:.0f}')
    if n == 'Dead': q = {k: round(float(X[0][np.isin(np.array(PARTS)[part], v)][:, 2].min()) * 1000) for k, v in dict(trunk=('Tunic', 'Collar', 'Pauldron.R', 'Pauldron.L'), hips=('Tunic', 'Tabs', 'Belt'), head=('Skin', 'Helmet', 'Moustache', 'Nasal', 'Crest', 'Horn.L', 'Horn.R'), hand_L=('Hand.L', 'Cuff.L'), hand_R=('Hand.R', 'Cuff.R'), leg_L=('Boot.L', 'Trousers.L', 'Fur.L'), leg_R=('Boot.R', 'Trousers.R', 'Fur.R')).items()}; q['sword'] = round(float(sz[0]) * 1000); say(max(q.values()) < 22, False, f'the dead body rests on the floor, lowest mm: {q}; trunk middle {p[0, S1_, 2]:.3f}')
    ht = R[:, ix['B_R_Hand']]; fo = R[:, ix['B_R_Forearm']]; y = np.einsum('nji,nj->ni', ht, fo[:, :, 0]); side = np.degrees(np.arctan2(-y[:, 1], y[:, 0])); flex = np.degrees(np.arctan2(-y[:, 2], y[:, 0])); say(np.abs(side).max() < 27 and np.abs(flex).max() < 35, True, f'wrist: sideways {side.min():.0f}..{side.max():.0f}, palm/back {flex.min():.0f}..{flex.max():.0f} deg')
    if N > 1:
        ang = np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1].reshape(-1, 3, 3), R[1:].reshape(-1, 3, 3))).magnitude()).reshape(N - 1, NJ); q = np.unravel_index(ang.argmax(), ang.shape); big = np.abs(np.diff(ang, axis=0)); b = np.unravel_index(big.argmax(), big.shape); say(ang.max() <= 35, True, f'jumps: {ang.max():.0f} deg/frame at {NM[q[1]]} f{q[0]}; largest change of speed {big.max():.0f} at {NM[b[1]]} f{b[0]}')
        o = {}
        for s in 'LR':
            m = isp('Sole.' + s); xs = X[:, m]; lo = xs[..., 2].min(1) < .004; mv = np.linalg.norm(np.diff(xs.mean(1)[:, :2], axis=0), axis=1); o[s] = (round(float(lo.mean()), 2), round(float(mv[lo[1:] & lo[:-1]].max(initial=0) * 1000)), round(float(mv[lo[1:] & lo[:-1]].sum() * 1000)))
        print('       feet down: share, largest step and sum mm', o)
        if n in ('Walking', 'Running', 'Sprint'): h = p[:, ix['B_Head']]; H = h[:, 2].mean(); print(f'       head: up {np.ptp(h[:, 2]) / H * 100:.1f} %, side {np.ptp(h[:, 0]) / H * 100:.1f} %')
print('GATES', 'FAILED ' + str(bad) if bad else 'passed')
