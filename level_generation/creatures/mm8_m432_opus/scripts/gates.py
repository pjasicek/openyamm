"""Every frame of every clip on the real game mesh, without Blender: gates.py [clip ...]. Blade, guard and pommel against body and both arms, both forearms and hands against body and each other, shoulder plates against head, hair, breastplate and
their own arms, floor, edge stretch per part, both wrists, both fists on the grip, jumps, planted feet, head movement in gaits. Prints FAIL / LOOK / ok lines."""
import sys
from posed import *
from nb import Tree
c = dict(np.load(P / 'work/clips.npz')); names = sys.argv[1:] or sorted({k.split('|')[0] for k in c}); PN = np.array(PARTS); FP = PN[part[FC[:, 0]]]; ed = lambda T: np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); E = ed(FC); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L0 > .004]; L0 = L0[L0 > .004]; EP = PN[part[E[:, 0]]]
F_ = lambda *k: FC[np.isin(FP, k)]; SHELL = lambda T: F_(*T)[~np.isin(MAT[np.isin(FP, T)], ('lining',))] if len(T) == 1 and T[0].startswith('Pauldron') else F_(*T); SMALL = ('Eye.L', 'Eye.R', 'Bosses', 'LimbStuds', 'Rings', 'Buckle')      # an arm against its own plate: the outside counts, the lining over it is never seen
def hits(x, T, a, b): u, i = np.unique(T, return_inverse=True); t = Tree(x[u], i.reshape(-1, 3)); d = b - a; l = np.linalg.norm(d, axis=1); k = l > 1e-6; r = t.rays(a[k], d[k] / l[k, None], l[k])[1]; return r[r >= 0]
SWV, SWF, _ = PROP['Sword']; SWT = np.array([t for q in SWF for t in ([q[:3]] if len(q) < 4 or q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]])]); SWE = ed(SWT); OUT = (SWV[:, 1] > .040) | (SWV[:, 1] < -.185); SWE = SWE[OUT[SWE].all(1)]; SWE = np.vstack([SWE, [[SWV[:, 1].argmax(), np.abs(SWV[:, 1] - .07).argmin()]]])      # blade, guard, pommel: the grip belongs in the fists; and one line down the blade
ARMS = {s: [f'{x}.{s}' for x in ('Hand', 'Fore', 'Couter', 'Arm', 'Pauldron')] for s in 'LR'}; ALL = [n for n in PARTS if n not in SMALL]; BODY = [n for n in ALL if n not in ARMS['L'] + ARMS['R']]; HEAD = ('Skin', 'Hair', 'Moustache', 'Brows')
TEST = {'blade, guard or pommel through anything': (None, ALL)}
for s, o in (('R', 'L'), ('L', 'R')): TEST[f'forearm and hand {s} through body or the other arm'] = (ed(F_(f'Hand.{s}', f'Fore.{s}')), BODY + ARMS[o])
for s in 'LR': TEST[f'plate {s} in head or hair'] = (ed(F_(f'Pauldron.{s}')), HEAD); TEST[f'plate {s} through its own arm'] = (ed(F_(f'Arm.{s}', f'Couter.{s}')), [f'Pauldron.{s}']); TEST[f'upper arm {s} below the bands through the breastplate'] = (ed(F_(f'Couter.{s}', f'Fore.{s}')), ['Breast', 'Girdle'])
HEADE = ed(F_('Moustache', 'Collar')); TEST['collar through hair'] = (ed(F_('Collar')), ['Hair'])
base = {}; X0 = V
for k, (e, T) in TEST.items(): base[k] = 0 if e is None else len(hits(X0, SHELL(T), X0[e[:, 0]], X0[e[:, 1]]))
bad = 0; S1_ = ix['B_Spine1']
def say(ok, look, text):
    global bad; ok = bool(ok); bad += not ok and not look; print(('  ok   ' if ok else '  LOOK ' if look else '  FAIL ') + text)
print('at rest', {k: v for k, v in base.items() if v}); HL, HR, SWD = (ix[x] for x in ('B_L_Hand', 'B_R_Hand', 'Sword')); import hold
for n in names:
    R, p = c[n + '|R'], c[n + '|p']; N = len(R); X = skin(R, p); print(f'== {n} {N} frames, {(N - 1) / 30:.2f} s')
    if n != 'Dead':
        for k, (e, T) in TEST.items():
            Tf = SHELL(T); Tn = FP[np.isin(FP, T)] if len(Tf) == np.isin(FP, T).sum() else np.full(len(Tf), T[0]); r = []
            for f in range(N):
                x = X[f]; s = SWV @ R[f, SWD].T + p[f, SWD]; i = hits(x, Tf, *((s[SWE[:, 0]], s[SWE[:, 1]]) if e is None else (x[e[:, 0]], x[e[:, 1]])))
                if len(i) > base[k]: r.append((f, len(i), *sorted(str(z) for z in set(Tn[i]))))
            say(not r, base[k] > 0, k + (f': {len(r)} frames {r[0][0]}..{r[-1][0]}, worst {max(r, key=lambda z: z[1])}' + (f' (rest {base[k]})' if base[k] else '') if r else ': none'))
    d = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; q = np.unravel_index(d.argmax(), d.shape); pm = {str(k): round(float(d[:, EP == k].max()), 2) for k in np.unique(EP)}; pm = {k: v for k, v in sorted(pm.items(), key=lambda z: -z[1]) if v > 1.5}; say(d.max() <= 2.5, False, f'stretch: worst edge {d.max():.2f} ({EP[q[1]]} frame {q[0]}), by part {pm}')
    z = X[..., 2].min(1); sz = np.einsum('nij,vj->nvi', R[:, SWD], SWV)[..., 2].min(1) + p[:, SWD, 2]; say(min(z.min(), sz.min()) > -.004, False, f'floor: body {z.min() * 1000:.0f}, sword {sz.min() * 1000:.0f} mm; highest lowest point {z.max() * 1000:.0f}')
    if n == 'Dead': q = {k: round(float(X[0][np.isin(PN[part], v)][:, 2].min()) * 1000) for k, v in dict(trunk=('Breast', 'Pauldron.R'), hips=('Girdle', 'Legs'), head=('Skin', 'Hair', 'Moustache'), hand_L=('Hand.L', 'Fore.L'), hand_R=('Hand.R', 'Fore.R'), leg_L=('Boot.L', 'Sole.L'), leg_R=('Boot.R', 'Sole.R')).items()}; q['sword'] = round(float(sz[0]) * 1000); say(max(v for k, v in q.items() if k != 'head') < 26 and q['head'] < 120, False, f'the dead body rests on the floor, the head on his own arm, lowest mm: {q}; trunk middle {p[0, S1_, 2]:.3f}'); s = SWV @ R[0, SWD].T + p[0, SWD]; i = hits(X[0], FC, s[SWE[:, 0]], s[SWE[:, 1]]); say(not len(i), False, f'sword clear of the body: {len(i)} hits')
    if n in ('Dead',): continue
    for s, H, K_ in (('R', HR, 0), ('L', HL, 1)):
        y = np.einsum('nji,nj->ni', R[:, H], R[:, ix[f'B_{s}_Forearm']][:, :, 0]); side, flex = np.degrees(np.arctan2(-y[:, 1], y[:, 0])), np.degrees(np.arctan2(-y[:, 2], y[:, 0])); m = int((np.abs(side) > 25).sum()); say(np.abs(side).max() < 40 and np.abs(flex).max() < 45 and (np.abs(side) > 27).sum() < 4, True, f'wrist {s}: sideways {side.min():.0f}..{side.max():.0f} ({m} frames over 25), palm/back {flex.min():.0f}..{flex.max():.0f} deg')
    gap = np.linalg.norm(p[:, HL] + hold.ein(R[:, HL], hold.O_L) - p[:, SWD] - R[:, SWD][:, :, 1] * hold.LEFT, axis=1) * 1000; gr = np.linalg.norm(p[:, HR] + hold.ein(R[:, HR], hold.O_R) - p[:, SWD], axis=1) * 1000; say(max(gap.max(), gr.max()) < 2 or n in ('Cast', 'Death'), False, f'fists off the grip: right {gr.max():.1f}, left {gap.max():.1f} mm')
    for s in 'LR': l = [np.linalg.norm(p[:, ix[f'B_{s}_{b}']] - p[:, ix[f'B_{s}_{a}']], axis=1) for a, b in (('UpperArm', 'Forearm'), ('Forearm', 'Hand'))]; pr = np.einsum('ni,ni->n', np.cross(-R[:, ix[f'B_{s}_UpperArm']][:, :, 0], -R[:, ix[f'B_{s}_Forearm']][:, :, 0]), R[:, ix[f'B_{s}_UpperArm']][:, :, 1]); say(max(np.ptp(x) for x in l) < 1e-4 and pr.max() < .02, False, f'arm {s}: length changes {max(np.ptp(x) for x in l) * 1000:.2f} mm, elbow bends one way (bend {np.degrees(np.arcsin(np.clip(-pr, -1, 1))).min():.0f} deg at least)')
    if N > 1:
        ang = np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1].reshape(-1, 3, 3), R[1:].reshape(-1, 3, 3))).magnitude()).reshape(N - 1, NJ); q = np.unravel_index(ang.argmax(), ang.shape); big = np.abs(np.diff(ang, axis=0)); b = np.unravel_index(big.argmax(), big.shape); say(ang.max() <= 35, True, f'jumps: {ang.max():.0f} deg/frame at {NM[q[1]]} f{q[0]}; largest change of speed {big.max():.0f} at {NM[b[1]]} f{b[0]}')
        o = {}
        for s in 'LR': m = isp('Sole.' + s); xs = X[:, m]; lo = xs[..., 2].min(1) < .004; mv = np.linalg.norm(np.diff(xs.mean(1)[:, :2], axis=0), axis=1); o[s] = (round(float(lo.mean()), 2), round(float(mv[lo[1:] & lo[:-1]].max(initial=0) * 1000)), round(float(mv[lo[1:] & lo[:-1]].sum() * 1000)))
        print('       feet down: share, largest step and sum mm', o)
        if n in ('Walking', 'Running', 'Sprint'): h = p[:, ix['B_Head']]; H = h[:, 2].mean(); print(f'       head: up {np.ptp(h[:, 2]) / H * 100:.1f} %, side {np.ptp(h[:, 0]) / H * 100:.1f} %')
print('GATES', 'FAILED ' + str(bad) if bad else 'passed')
