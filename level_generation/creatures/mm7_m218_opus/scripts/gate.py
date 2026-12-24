"""Hands, spear, gear, cloth and feet on the real meshes in every frame of every clip. python gate.py [clip,..] [-v]; prints one line per test and clip, FAIL where a limit is broken. Exit 1 on any FAIL.
Body = the complete skin without the hidden holes (rig.py: BV, BF, BW); arms from the game mesh; spear = game mesh in the left hand."""
import sys
import fast
from motion import *
from film import SV, SF, spear_at, spear_frame
V, F, W, PT = r_['V'], r_['F'], r_['W'], np.array([str(x) for x in r_['parts']])[r_['part']]; BV, BF, BW = r_['BV'], r_['BF'], r_['BW']; own = np.array(N)[W.argmax(1)]; HR = H
c = dict(np.load(P / 'work/clips.npz')); args = [a for a in sys.argv[1:] if a[0] != '-']; clips = args[0].split(',') if args else [k[:-2] for k in c if k.endswith('|t')]; verb = '-v' in sys.argv; bad = 0
def posed(Vx, Wx, R, X): return np.einsum('vj,jab,vjb->va', Wx, R, Vx[:, None] - HR[None], optimize=True) + Wx @ X
def faces(m): return F[m[F].all(1)]
sk = PT == 'skin'; is_ = lambda *k: np.array([any(q in o for q in k) for o in own])
HAND = {s: sk & np.char.startswith(own, f'B_{s}_Hand') | sk & np.char.startswith(own, f'B_{s}_Finger') for s in 'LR'}; FORE = {s: is_(f'B_{s}_Forearm') & np.isin(PT, ['skin', 'bracers']) for s in 'LR'}; UP = {s: sk & is_(f'B_{s}_UpperArm') for s in 'LR'}
TORSO = BF[BV[BF][:, :, 2].min(1) > .12]; HEADF = faces(np.isin(PT, ['hair', 'twigs', 'stalks', 'band']) | (sk & (own == 'B_Head'))); E = fast.edges(F); VIS = sk[E].all(1) | (PT[E[:, 0]] == PT[E[:, 1]]); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); VIS &= (L0 > .008) & ~((np.abs(V[E[:, 0], 0]) < .04) & (V[E[:, 0], 2] > .78) & (V[E[:, 0], 2] < .90) & (PT[E[:, 0]] == 'skin'));      # the crotch is behind the loincloth
SE = fast.edges(SF)
SKF = faces(sk); inarm = np.array([('_L_' in o or '_R_' in o) and not any(q in o for q in ('Thigh', 'Calf', 'Foot', 'Toe', 'Clavicle')) for o in own])
def say(k, what, val, ok, note=''):
    global bad; bad += not ok
    if verb or not ok: print(f'{"  ok " if ok else " FAIL"} {k:7s} {what:34s} {val} {note}')
for k in clips:
    t, R, X = c[k + '|t'], c[k + '|R'], c[k + '|p']; n = len(t); A = {}; low = []; feet = []; tip = []; lows = []
    def worst(name, v, f, sm=max): A[name] = sm(A.get(name, (v, f)), (v, f))
    for f in range(n):
        v, b = posed(V, W, R[f], X[f]), posed(BV, BW, R[f], X[f]); G, M = spear_frame(c, k, f); s = spear_at(G, M); tip.append(G + M @ [0, 0, .905 + .10]); v_ = np.where(np.isin(PT, ['stick', 'strap']), v[:, 2] + .008, v[:, 2]); low.append(v_.min()); worst('lowest part', -v_.min(), f'{f} {PT[v_.argmin()]} {own[v_.argmin()]}'); lows.append(s[:, 2].min())
        d = fast.inside(s, b, TORSO, BF, .05)[0]; worst('spear in body mm', -1000 * d.min(), f); x = fast.pierce(s, SE, b, TORSO).sum(); worst('spear edges through body', x, f)
        for q in 'LR': worst(f'spear in {q} arm mm', -1000 * np.min(fast.nearest(s, v, faces(FORE[q] | UP[q]), .03)[0]), f)
        worst('spear in head, twigs mm', fast.pierce(s, SE, v, HEADF).sum(), f)
        for q in 'LR':
            h = HAND[q]; worst(f'{q} hand in body mm', -1000 * fast.inside(v[h], b, TORSO, BF, .05)[0].min(), f); worst(f'{q} forearm in body mm', -1000 * fast.inside(v[FORE[q]], b, TORSO, BF, .05)[0].min(), f); o = 'R' if q == 'L' else 'L'; worst(f'{q} hand in other arm mm', -1000 * fast.nearest(v[h], v, faces(HAND[o] | FORE[o]), .03)[0].min(), f); g = np.isin(PT, ['sheath', 'knife', 'belt', 'cloth']); worst(f'{q} hand through gear', fast.pierce(v, fast.edges(faces(h | FORE[q])), v, faces(g)).sum(), f)
        for g, lim in (('belt', 0), ('strap', 0), ('stick', 0), ('sheath', 0), ('knife', 0), ('cloth', 0)): m = PT == g; m = m & (np.cumsum(m) <= 93) if g == 'strap' else m & (np.cumsum(m) <= 196) if g == 'cloth' and (k == 'dead' or k == 'death' and f > 20) else m; dd = fast.nearest(v[m], b, BF, .05)[0]; base = 0; worst(f'{g} under skin mm', -1000 * dd.min(), f); worst(f'{g} vertices under', int((dd < -.001).sum()), f)
        qs = np.linalg.norm(v[E[VIS, 0]] - v[E[VIS, 1]], axis=1) / L0[VIS]; i_ = E[VIS][qs.argmax()]; worst('stretch', float(qs.max()), f'{f} {PT[i_[0]]} {own[i_[0]]} {own[i_[1]]} {V[i_[0]].round(2)}')
        feet.append([v[(sk) & np.char.startswith(own, f'B_{q}_') & (V[:, 2] < .03)] for q in 'LR'])
    if 'death' not in k:
        for a, lim in (('spear in body mm', 0), ('spear edges through body', 0), ('spear in L arm mm', 1), ('spear in R arm mm', 1), ('spear in head, twigs mm', 0), ('L hand in body mm', 0), ('R hand in body mm', 0), ('L forearm in body mm', 2), ('R forearm in body mm', 2), ('L hand in other arm mm', 1), ('R hand in other arm mm', 1), ('L hand through gear', 0), ('R hand through gear', 0)): say(k, a, round(float(A[a][0]), 1), A[a][0] <= lim, f'at frame {A[a][1]}')
    for g in ('belt', 'strap', 'stick', 'sheath', 'knife', 'cloth'): say(k, g + ' under skin mm', round(float(A[g + ' under skin mm'][0]), 1), A[g + ' under skin mm'][0] <= 1.5, f'{A[g + " vertices under"][0]} vertices, frame {A[g + " under skin mm"][1]}')
    say(k, 'stretch', round(A['stretch'][0], 2), A['stretch'][0] <= 2.5, f'at frame {A["stretch"][1]}'); say(k, 'floor, body mm', round(1000 * min(low), 1), min(low) > -.004, f'at frame {A["lowest part"][1]}'); say(k, 'floor, spear mm', round(1000 * min(lows), 1), min(lows) > -.002, f'at frame {int(np.argmin(lows))}')
    L = R.copy()
    for j in range(1, len(N)): L[:, j] = np.einsum('nji,njk->nik', R[:, PA[j]], R[:, j])
    fps = (n - 1) / t[-1] / 30; dj = np.degrees(np.arccos(np.clip((np.einsum('njab,njab->nj', L[1:], L[:-1]) - 1) / 2, -1, 1))) * fps; w = np.unravel_index(dj.argmax(), dj.shape); say(k, 'jump degrees a 30 fps frame', round(float(dj.max()), 1), dj.max() <= (35 if w[1] < N.index('LoinF0') else 45), f'{N[w[1]]} at frame {w[0]}')
    if k == 'dead': continue
    acc = np.abs(np.diff(dj, axis=0)); w = np.unravel_index(acc.argmax(), acc.shape); say(k, 'jerk (change of that)', round(float(acc.max()), 1), acc.max() <= (22 if w[1] < N.index('LoinF0') else 32), f'{N[w[1]]} at frame {w[0]}')
    if k in ('walk', 'run', 'sprint'): e = np.abs(R[0] - R[-1]).max(), np.abs(X[0] - X[-1]).max(); say(k, 'loop ends', f'{e[0]:.4f} {1000 * e[1]:.2f} mm', max(e) < 1e-3)
    elif 'stand|t' in c and k != 'stand': S = c['stand|p'][0]; e0, e1 = np.linalg.norm(X[0] - S, axis=1).max(), np.linalg.norm(X[-1] - S, axis=1).max(); nl = [i for i, x in enumerate(N) if not x.startswith('Loin')]; say(k, 'first and last pose against stand', f'{1000 * np.linalg.norm(X[0] - S, axis=1)[nl].max():.1f} {1000 * np.linalg.norm(X[-1] - S, axis=1)[nl].max():.1f} mm', (np.linalg.norm(X[0] - S, axis=1)[nl].max() < .004) and (k == 'death' or np.linalg.norm(X[-1] - S, axis=1)[nl].max() < .004))
    if k in ('stand', 'hit', 'fidget', 'attack'):
        for i, q in enumerate('LR'):
            Y = np.array([x[i] for x in feet]); on = Y[..., 2].min(1) < .012; sl = np.linalg.norm(np.diff(Y[..., :2].mean(1), axis=0), axis=1)[on[1:] & on[:-1]]; say(k, f'{q} foot slides mm a frame', round(1000 * float(sl.max()), 1), sl.max() < .004)
    tp = np.array(tip); sp = np.linalg.norm(np.diff(tp, axis=0), axis=1) * (n - 1) / t[-1]
    if k == 'attack': b = int(tp[:, 1].argmin()); print('      attack: blade furthest forward at', round(float(t[b]), 2), 's,', tp[b].round(2), 'top speed', round(float(sp.max()), 1), 'm/s at', round(float(t[sp.argmax()]), 2), 's'); m_ = sp[max(b - 5, 0):b].max(); say(k, 'thrust faster than the rest m/s', f'{m_:.1f} against {np.delete(sp, np.s_[max(b - 5, 0):b]).max():.1f}', m_ > np.delete(sp, np.s_[max(b - 5, 0):b]).max())
print('gate:', 'FAILED ' + str(bad) if bad else 'passed', clips); sys.exit(bool(bad))
