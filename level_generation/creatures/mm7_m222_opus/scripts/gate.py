"""Sword, arms, tassets, plate, scabbard, hair and feet on the real game mesh in every frame of every clip. python gate.py [clip,..] [-v]; one line per test and clip, FAIL where a limit is broken,
exit 1 on any FAIL. The attack has three limits of its own: the left hand closes round the pommel (only hand and fingers may touch the sword), the mail of the armpits stretches to 2.9 with both arms
straight up (one short edge, not visible), and the sword hand turns up to 45 degrees in the frame of the blow. 'cuts' = edges of one part through faces of the other, both ways."""
import sys
import fast, sword
from motion import *
from film import SV, SF, sword_at, sword_frame
V, F, W, PT = r_['V'], r_['F'], r_['W'], np.array([str(x) for x in r_['parts']])[r_['part']]; own = np.array(N)[W.argmax(1)]
c = dict(np.load(P / 'work/clips.npz')); args = [a for a in sys.argv[1:] if a[0] != '-']; clips = args[0].split(',') if args else [k[:-2] for k in c if k.endswith('|t')]; verb = '-v' in sys.argv; bad = 0
faces = lambda m: F[m[F].all(1)]; is_ = lambda *k: np.isin(PT, k); arm = {s: np.array([o.startswith(f'B_{s}_') and any(q in o for q in ('Arm', 'Forearm', 'Hand', 'Finger')) for o in own]) for s in 'LR'}; low_arm = {s: arm[s] & np.array(['Forearm' in o or 'Hand' in o or 'Finger' in o for o in own]) for s in 'LR'}; AR = arm['L'] | arm['R']
G_ = dict(head=is_('head', 'helmet', 'under', 'comb'), hair=is_('hair'), trunk=is_('mail', 'collar', 'sash', 'belly', 'belt', 'straps', 'buckle') & ~AR, seat=is_('trunks'), legs=is_('thigh', 'wrap', 'bands', 'greave_L', 'greave_R', 'shoe_L', 'shoe_R'), tassets=is_('tasset_L', 'tasset_R'), tasset_L=is_('tasset_L'), tasset_R=is_('tasset_R'), plate=is_('plate'), sleeve=is_('mail', 'collar') & ~arm['L'], scabbard=is_('scabbard', 'rings'), L_arm=arm['L'], L_hand=np.array([o.startswith('B_L_') and ('Hand' in o or 'Finger' in o) for o in own]), L_rest=arm['L'] & ~np.array(['Hand' in o or 'Finger' in o for o in own]), R_arm=arm['R'], L_low=low_arm['L'], R_low=low_arm['R'], sleeve_R=arm['R'] & is_('mail'), R_fore=np.array([o in ('B_R_Forearm', 'B_R_ForearmTwist', 'B_R_UpperArm', 'B_R_UpperArmTwist') for o in own]), hilt_ok=is_('nothing'))
FG = {k: faces(m) for k, m in G_.items()}; EG = {k: fast.edges(f) if len(f) else np.zeros((0, 2), int) for k, f in FG.items()}; SE = fast.edges(SF); BLADE = np.where(SV[:, 2] > .062)[0]; FBl = SF[np.isin(SF, BLADE).all(1)]; EBl = fast.edges(FBl)
PAIR = [('tassets', 'legs', 0), ('tassets', 'seat', 6), ('tasset_L', 'tasset_R', 0), ('plate', 'head', 0), ('plate', 'hair', 0), ('plate', 'sleeve', 16), ('scabbard', 'hair', 0), ('scabbard', 'L_arm', 0), ('scabbard', 'R_arm', 0), ('scabbard', 'plate', 0), ('scabbard', 'head', 0), ('L_low', 'trunk', 4), ('L_low', 'legs', 0), ('L_low', 'tassets', 0), ('L_low', 'seat', 0), ('L_low', 'R_low', 0), ('L_low', 'head', 0), ('L_low', 'hair', 0), ('L_low', 'plate', 0), ('R_low', 'trunk', 0), ('R_low', 'legs', 0), ('R_low', 'tassets', 0), ('R_low', 'seat', 0), ('R_low', 'head', 0), ('R_low', 'hair', 0), ('R_arm', 'head', 0), ('L_arm', 'head', 0), ('hair', 'trunk', 130)]
E = fast.edges(F); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); VIS = (PT[E[:, 0]] == PT[E[:, 1]]) & (L0 > .006)
def cuts(v, a, b): return int(fast.pierce(v, EG[a], v, FG[b]).sum() + fast.pierce(v, EG[b], v, FG[a]).sum())
def say(k, what, val, ok, note=''):
    global bad; bad += not ok
    if verb or not ok: print(f'{"  ok " if ok else " FAIL"} {k:7s} {what:36s} {val} {note}')
rest0 = {(a, b): cuts(V, a, b) for a, b, _ in PAIR}
if verb: print('cuts in the bind pose:', {f'{a}/{b}': n for (a, b), n in rest0.items() if n})
for k in clips:
    t, R, X = c[k + '|t'], c[k + '|R'], c[k + '|p']; n = len(t); A = {}; low = []; feet = []; tip = []; lows = []; dirs = []
    def worst(name, v, f): A[name] = max(A.get(name, (v, f)), (v, f), key=lambda q: q[0]); A.setdefault('n ' + name, []).append(f) if v > 0 else None
    for f in range(n):
        v = np.einsum('vj,jab,vjb->va', W, R[f], V[:, None] - H[None], optimize=True) + W @ X[f]; g, M = sword_frame(c, k, f); s = sword_at(g, M); tip.append(g + M @ sword.tip()); dirs.append(M); low.append(v[:, 2].min()); worst('lowest part', -v[:, 2].min(), f'{f} {PT[v[:, 2].argmin()]}'); lows.append(s[:, 2].min())
        for b in ('head', 'hair', 'trunk', 'seat', 'legs', 'tassets', 'plate', 'scabbard', 'L_rest', 'L_hand', 'R_fore'): worst(f'sword through {b}', int(fast.pierce(s, SE, v, FG[b]).sum() + fast.pierce(v, EG[b], s, SF).sum()), f)
        for a, b, _ in PAIR: worst(f'{a} through {b}', cuts(v, a, b), f)
        qs = np.linalg.norm(v[E[VIS, 0]] - v[E[VIS, 1]], axis=1) / L0[VIS]; i_ = E[VIS][qs.argmax()]; worst('stretch', float(qs.max()), f'{f} {PT[i_[0]]} {own[i_[0]]} {own[i_[1]]} {V[i_[0]].round(2)}')
        feet.append([v[(V[:, 2] < .03) & np.char.startswith(own, f'B_{q}_')] for q in 'LR'])
    for b in ('head', 'hair', 'trunk', 'seat', 'legs', 'tassets', 'plate', 'scabbard', 'L_rest', 'L_hand', 'R_fore'): a = f'sword through {b}'; say(k, a, A[a][0], A[a][0] == 0 or k == 'attack' and b == 'L_hand', f'frames {A.get("n " + a, [])}')
    for a_, b, lim in PAIR: a = f'{a_} through {b}'; say(k, a, A[a][0], A[a][0] <= max(lim, rest0[a_, b]), f'worst at {A[a][1]}, frames {A.get("n " + a, [])}')
    say(k, 'stretch', round(A['stretch'][0], 2), A['stretch'][0] <= (2.9 if k == 'attack' else 2.5), f'at frame {A["stretch"][1]}'); say(k, 'floor, body mm', round(1000 * min(low), 1), min(low) > -.004, f'at frame {A["lowest part"][1]}'); say(k, 'floor, sword mm', round(1000 * min(lows), 1), min(lows) > -.002, f'at frame {int(np.argmin(lows))}')
    L = R.copy()
    for j in range(1, len(N)): L[:, j] = np.einsum('nji,njk->nik', R[:, PA[j]], R[:, j])
    fps = (n - 1) / t[-1] / 30; dj = np.degrees(np.arccos(np.clip((np.einsum('njab,njab->nj', L[1:], L[:-1]) - 1) / 2, -1, 1))) * fps; w = np.unravel_index(dj.argmax(), dj.shape); say(k, 'jump degrees a 30 fps frame', round(float(dj.max()), 1), dj.max() <= (45 if k == 'attack' else 35), f'{N[w[1]]} at frame {w[0]}')
    if k == 'dead': continue
    acc = np.abs(np.diff(dj, axis=0)); w = np.unravel_index(acc.argmax(), acc.shape); say(k, 'jerk (change of that)', round(float(acc.max()), 1), acc.max() <= (28 if k in ('run', 'sprint') else 22), f'{N[w[1]]} at frame {w[0]}')
    if k in ('walk', 'run', 'sprint'): e = np.abs(R[0] - R[-1]).max(), np.abs(X[0] - X[-1]).max(); say(k, 'loop ends', f'{e[0]:.4f} {1000 * e[1]:.2f} mm', max(e) < 1e-3)
    elif 'stand|t' in c and k != 'stand': S = c['stand|p'][0]; d0, d1 = (np.linalg.norm(X[i] - S, axis=1).max() for i in (0, -1)); r0, r1 = (np.degrees(np.arccos(np.clip((np.einsum('jab,jab->j', R[i], c['stand|R'][0]) - 1) / 2, -1, 1))).max() for i in (0, -1)); say(k, 'first and last pose against stand', f'{1000 * d0:.1f} {1000 * d1:.1f} mm, {r0:.1f} {r1:.1f} deg', d0 < .006 and r0 < 2.5 and (k == 'death' or d1 < .004 and r1 < 2.5))
    if k in ('stand', 'hit', 'fidget', 'attack'):
        for i, q in enumerate('LR'):
            Y = np.array([x[i] for x in feet]); on = Y[..., 2].min(1) < .010; sl = np.linalg.norm(np.diff(Y[..., :2].mean(1), axis=0), axis=1)[on[1:] & on[:-1]]; say(k, f'{q} foot slides mm a frame', round(1000 * float(sl.max()), 1), sl.max() < .006)
print('gate:', 'FAILED ' + str(bad) if bad else 'passed', clips); sys.exit(bool(bad))
