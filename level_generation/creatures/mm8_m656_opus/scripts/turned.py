"""Three more checks of the finished clips, without Blender. turned.py [head] [see] [blow]
head: the game turns neck and head towards the party (30 deg sideways, 15 up or down, neck and head share it): blade, guard, sword hand and shoulder plates against head, helmet, horns and hair on every second frame, and the stretch at the neck.
see: rays from 14 directions; a ray that meets a back face first and no front face within 25 mm looks through the model (the game draws front faces only).
blow: how far and how fast the blade point goes in the attack; the contact is the fastest forward moment of the point in front of him."""
import sys
from posed import *
from nb import Tree
c = np.load(P / 'work/clips.npz'); what = sys.argv[1:] or ['head', 'see', 'blow']; PN = np.array(PARTS); FP = PN[part[FC[:, 0]]]; HEAD = ('Skin', 'Helmet', 'Crest', 'Horn.L', 'Horn.R', 'Socket.L', 'Socket.R', 'Hair', 'Locks', 'Moustache', 'Nasal')
def edges_of(T): return np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
def props(n): v, f, _ = PROP[n]; return v, np.array([t for q in f for t in ([q[:3]] if len(q) < 4 or q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]])])
SV, ST = props('Sword'); SE = edges_of(ST); SE = SE[(SV[SE][:, :, 1] > .045).all(1)]; bad = 0
def below(j): o = [j]; [o.append(k) for k in range(NJ) if par[k] in o]; return o
def hit(X, T, e, x): u, i = np.unique(T, return_inverse=True); t = Tree(X[u], i.reshape(-1, 3)); a, b = x[e[:, 0]], x[e[:, 1]]; d = b - a; l = np.linalg.norm(d, axis=1); k = l > 1e-6; r = t.rays(a[k], d[k] / l[k, None], l[k])[1]; return r[r >= 0]
def turn(R, p, yaw, pitch):                                # both joints take half of the rotation, each about its own place (facing is -y, model metres)
    v = (Ro.from_rotvec([0, 0, yaw]) * Ro.from_rotvec([-pitch, 0, 0])).as_rotvec() / 2; q = Ro.from_rotvec(v).as_matrix(); R, p = R.copy(), p.copy()
    for n in ('B_Neck', 'B_Head'): j = below(ix[n]); o = p[ix[n]].copy(); R[j] = q @ R[j]; p[j] = o + (p[j] - o) @ q.T
    return R, p
if 'head' in what:
    HF = FC[np.isin(FP, HEAD)]; HT = FP[np.isin(FP, HEAD)]; EA = edges_of(FC[np.isin(FP, ('Hand.R', 'Cuff.R', 'Forearm.R', 'Elbow.R', 'Spikes.R'))]); PE = {s: edges_of(FC[np.isin(FP, (f'Pauldron.{s}',))]) for s in 'LR'}; E = edges_of(FC[np.isin(FP, ('Skin', 'Collar', 'Hair', 'Locks'))]); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L0 > .004]; L0 = L0[L0 > .004]
    HO = FC[(FP == 'Hair') | (FP == 'Locks') & (V[FC][:, :, 2].min(1) < 1.385)]; nr = np.cross(V[HO[:, 1]] - V[HO[:, 0]], V[HO[:, 2]] - V[HO[:, 0]]); ra = V[HO].mean(1) - [0, -.026, 0]; HO = HO[(nr * ra * [1, 1, 0]).sum(1) > .5 * np.linalg.norm(nr, axis=1) * np.hypot(ra[:, 0], ra[:, 1])]; CE = edges_of(FC[FP == 'Collar'])      # the outside of the hair: the collar must stay under it
    for n in ('Standing', 'Walking', 'Running', 'Attack', 'Fidget'):
        r = {}; w = 0
        for f in range(0, len(c[n + '|R']), 3):
            for y, t in ((30, 0), (-30, 0), (30, 15), (-30, 15), (30, -15), (-30, -15), (0, 15), (0, -15)):
                R, p = turn(c[n + '|R'][f], c[n + '|p'][f], *np.radians([y, t])); X = skin(R[None], p[None])[0]; w = max(w, (np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0).max())
                hc = hit(X, HO, CE, X); len(hc) and r.setdefault('collar through hair', []).append((len(hc), f, y, t, 'Hair'))
                for k, i in (('blade', hit(X, HF, SE, SV @ R[ix['Sword']].T + p[ix['Sword']])), ('sword arm', hit(X, HF, EA, X)), ('plate L', hit(X, HF, PE['L'], X)), ('plate R', hit(X, HF, PE['R'], X))):
                    if len(i): r.setdefault(k, []).append((len(i), f, y, t, *sorted(set(HT[i]))))
        bad += len(r); print(('  FAIL ' if r else '  ok   ') + f'head turned, {n}: neck stretch {w:.2f} ' + '; '.join(f'{k} {len(v)} times, worst {max(v)[1:]}' for k, v in r.items()))
if 'see' in what:
    tot = {}; rays = 0
    for n in sorted({k.split('|')[0] for k in c.files}):
        N = len(c[n + '|R']) - 1
        for f in ([N // 4, 3 * N // 4] if n in ('Standing', 'Walking', 'Running', 'Sprint') else sorted({round(N * k) for k in ((1,) if n == 'Dead' else (.2, .35, .5, .65, .8, 1))})):
            X = skin(c[n + '|R'][f:f + 1], c[n + '|p'][f:f + 1])[0]; t = Tree(X, FC)
            for az, el in [(a, e) for e in (-25, 15) for a in range(0, 360, 60)] + [(0, -60), (0, 60)]:
                z, e = np.radians([az, el]); D = -np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); u = unit(np.cross(D, Z)); w = np.cross(u, D); U, Y = X @ u, X @ w; gx, gy = np.meshgrid(np.arange(U.min(), U.max(), .012), np.arange(Y.min(), Y.max(), .012)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * w + D * ((X @ D).min() - .1); rays += len(O)
                a, i, _ = t.rays(O, D, 9.); k = (i >= 0); k[k] = t.N[i[k]] @ D > 0; O, a, i = O[k], a[k], i[k]; d = a.copy(); ok = np.zeros(len(O), bool); live = np.ones(len(O), bool)
                for _ in range(8):
                    if not live.any(): break
                    b, j, _ = t.rays(O[live] + D * (d[live] + 1e-5)[:, None], D, .025); q = np.where(live)[0]; got = (j >= 0) & (d[q] + b - a[q] < .025); fr_ = got & (t.N[np.maximum(j, 0)] @ D < 0); ok[q[fr_]] = True; d[q[got]] += b[got] + 1e-5; live[q[~got | fr_]] = False
                for x in np.where(~ok)[0]: s = tot.setdefault(FP[i[x]], [0, {}, []]); s[0] += 1; s[1][f'{n} f{f}'] = s[1].get(f'{n} f{f}', 0) + 1; s[2].append(V[FC[i[x]]].mean(0))
    print(f'  see through: {rays} rays, {sum(x[0] for x in tot.values())} holes')
    for k, s in sorted(tot.items(), key=lambda x: -x[1][0]): print(f'    {k:12s} {s[0]:5d} rest place {np.median(s[2], 0).round(2)} spread {np.std(s[2], 0).round(2)}', dict(sorted(s[1].items(), key=lambda x: -x[1])[:5]))
if 'blow' in what:
    R, p = c['Attack|R'], c['Attack|p']; tip = p[:, ix['Sword']] + R[:, ix['Sword']][:, :, 1] * .78; mid = p[:, ix['Sword']] + R[:, ix['Sword']][:, :, 1] * .5; T = np.arange(len(R)) / 30; v = np.gradient(tip, T, axis=0); sp = np.linalg.norm(v, axis=1)
    for f in range(0, len(R)): print(f'  {T[f]:.2f} s tip x {tip[f, 0]:+.2f} forward {-tip[f, 1]:+.2f} up {tip[f, 2]:.2f} speed {sp[f]:.1f} m/s') if .3 < T[f] < 1.05 else None
print('TURNED', 'FAILED' if bad else 'passed')
