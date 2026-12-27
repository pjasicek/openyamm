"""Every frame of every clip on the real game mesh, without Blender: gates.py [clip ...]. Blade and guard against the body, both hands and forearms against the body, helmet, crest and beard against plate, sleeves and collar,
knee plates against the other leg, floor, edge stretch per part, wrist, jumps, planted feet. Prints FAIL / LOOK / ok lines. R = the sword's side (his left in the game)."""
import sys
from posed import *
from nb import Tree
c = dict(np.load(P / 'work/clips.npz')); names = sys.argv[1:] or sorted({k.split('|')[0] for k in c}); PN = np.array(PARTS); FP = PN[part[FC[:, 0]]]; E = np.unique(np.sort(np.vstack([FC[:, [0, 1]], FC[:, [1, 2]], FC[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L0 > .004]; L0 = L0[L0 > .004]; EP = PN[part[E[:, 0]]]
F_ = lambda *k: FC[np.isin(FP, k)]
def edges_of(T): return np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
def hits(X, T, e, x):
    """Edges e of the points x through the triangles T of X: which triangles."""
    u, i = np.unique(T, return_inverse=True); a, b = x[e[:, 0]], x[e[:, 1]]; d = b - a; l = np.linalg.norm(d, axis=1); k = l > 1e-6; r = Tree(X[u], i.reshape(-1, 3)).rays(a[k], d[k] / l[k, None], l[k])[1]; return r[r >= 0]
SWV, SWF, _ = PROP['Sword']; SWT = np.array([t for q in SWF for t in ([q[:3]] if len(q) < 4 or q[3] < 0 else [q[[0, 1, 2]], q[[0, 2, 3]]])]); SWE = edges_of(SWT); SWE = SWE[(SWV[SWE][:, :, 1] > .050).all(1)]
HEADP = ['Dome', 'Band', 'Prongs', 'Cheek.L', 'Cheek.R', 'Guard', 'Rail', 'Crest', 'Beard', 'Moustache', 'Skin']; AR, AL = (['Hand.' + s, 'Forearm.' + s, 'Sleeve.' + s] for s in 'RL'); ALL = [n for n in PARTS if not n.startswith('Eye')]; no = lambda *k: [n for n in ALL if n not in k]
TESTS = [('sword', 'blade or guard through the body', None, no(*AR)), ('own', 'blade or guard through his own arm', None, ['Forearm.R', 'Sleeve.R']), ('arm', 'sword hand or forearm through the body', ['Hand.R', 'Forearm.R'], no(*AR)), ('left', 'free hand or forearm through the body', ['Hand.L', 'Forearm.L'], no(*AL)), ('head', 'crest, neck guard, cheeks or beard through plate, sleeves or collar', ['Crest', 'Rail', 'Guard', 'Cheek.L', 'Cheek.R', 'Beard'], ['Cuirass', 'Sleeve.L', 'Sleeve.R', 'Collar']), ('knee', 'knee plate or ring through the other leg', None, None)]
def headdepth(x):
    """How deep (mm) vertices of crest, rail, neck guard, cheeks or beard lie in plate, collar or sleeves, where an edge really goes through."""
    o = 0.
    for d in ('Cuirass', 'Collar', 'Sleeve'):
        T = F_(*[z for z in PARTS if z.startswith(d)]); u, i = np.unique(T, return_inverse=True); t = Tree(x[u], i.reshape(-1, 3)); e = ED['head']; a, b = x[e[:, 0]], x[e[:, 1]]; l = np.linalg.norm(b - a, axis=1); k = t.rays(a, (b - a) / l[:, None], l)[1]
        if (k >= 0).any(): vs = np.unique(e[k >= 0]); q, j, _ = t.near(x[vs]); o = max(o, float(-((x[vs] - q) * t.N[j]).sum(1).min()) * 1e3)
    return o
if __name__ == '__main__':
    bad = 0; S1_ = ix['B_Spine1']; ED = {k: edges_of(F_(*a)) for k, _, a, _ in TESTS if a}; TR = {k: F_(*b) for k, _, _, b in TESTS if b}; TN = {k: FP[np.isin(FP, b)] for k, _, _, b in TESTS if b}
    def say(ok, look, text):
        global bad; ok = bool(ok); bad += not ok and not look; print(('  ok   ' if ok else '  LOOK ' if look else '  FAIL ') + text)
    for n in names:
        R, p = c[n + '|R'], c[n + '|p']; N = len(R); X = skin(R, p); print(f'== {n} {N} frames, {(N - 1) / 30:.2f} s')
        for k, txt, a, b in TESTS:
            L = []
            for f in range(N if n != 'Dead' else 1):
                x = X[f]
                if k == 'knee': i = np.r_[hits(x, F_('Legs', 'Boot.L', 'Ring.L', 'Knee.L')[(V[F_('Legs', 'Boot.L', 'Ring.L', 'Knee.L')][:, :, 0] > .01).all(1)], edges_of(F_('Knee.R', 'Ring.R', 'Boot.R')), x), hits(x, F_('Legs', 'Boot.R', 'Ring.R', 'Knee.R')[(V[F_('Legs', 'Boot.R', 'Ring.R', 'Knee.R')][:, :, 0] < -.01).all(1)], edges_of(F_('Knee.L', 'Ring.L', 'Boot.L')), x)]; w = ()
                else: s = SWV @ R[f, ix['Sword']].T + p[f, ix['Sword']]; i = hits(x, TR[k], SWE if a is None else ED[k], s if a is None else x); w = sorted({str(z) for z in TN[k][i]})
                if len(i): L.append((f, len(i), *w))
            if k == 'head':                                # contact is allowed up to a depth the eye does not see: 8 mm in Attack, Hit, Death and Dead, 3 mm in the rest (lead, 2026-12-24)
                lim = 8 if n in ('Attack', 'Hit', 'Death', 'Dead') else 3; q_ = [(z, headdepth(X[z[0]])) for z in L]; deep = max((q for _, q in q_), default=0.); L = [z for z, q in q_ if q > lim]; txt = f'{txt}, deeper than {lim} mm (deepest {deep:.1f})'
            L.sort(); say(not L, False, txt + (f': {len(L)} frames {L[0][0]}..{L[-1][0]}, worst {max(L, key=lambda z: z[1])}' if L else ': none'))
        d = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; q = np.unravel_index(d.argmax(), d.shape); pm = {str(k): round(float(d[:, EP == k].max()), 2) for k in np.unique(EP)}; pm = {k: v for k, v in sorted(pm.items(), key=lambda z: -z[1]) if v > 1.5}; say(d.max() <= 2.5, False, f'stretch: worst edge {d.max():.2f} ({EP[q[1]]} frame {q[0]}), by part {pm}')
        z = X[..., 2].min(1); sz = np.einsum('nij,vj->nvi', R[:, ix['Sword']], SWV)[..., 2].min(1) + p[:, ix['Sword'], 2]; say(min(z.min(), sz.min()) > -.004, False, f'floor: body {z.min() * 1000:.0f}, sword {sz.min() * 1000:.0f} mm; highest lowest point {z.max() * 1000:.0f}')
        if n == 'Dead': q = {k: round(float(X[0][np.isin(PN[part], v)][:, 2].min()) * 1000) for k, v in dict(back=('Cuirass',), hips=('Belt', 'Waist', 'Legs'), head=('Guard', 'Crest', 'Rail'), hand_L=('Hand.L', 'Forearm.L'), hand_R=('Hand.R', 'Forearm.R'), leg_L=('Boot.L', 'Ring.L', 'Sole.L'), leg_R=('Boot.R', 'Ring.R', 'Sole.R')).items()}; q['sword'] = round(float(sz[0]) * 1000); say(max(q.values()) < 22, False, f'the dead body rests on the floor, lowest mm: {q}; trunk middle {p[0, S1_, 2]:.3f}')
        ht = R[:, ix['B_R_Hand']]; fo = R[:, ix['B_R_Forearm']]; y = np.einsum('nji,nj->ni', ht, fo[:, :, 0]); side = np.degrees(np.arctan2(-y[:, 1], y[:, 0])); flex = np.degrees(np.arctan2(-y[:, 2], y[:, 0])); say(np.abs(side).max() < 25.5 and np.abs(flex).max() < 36, n != 'Attack', f'sword wrist: sideways {side.min():.0f}..{side.max():.0f} (f{np.abs(side).argmax()}), palm/back {flex.min():.0f}..{flex.max():.0f} deg (f{np.abs(flex).argmax()})')
        if N > 1:
            js = [i for i, m in enumerate(NM) if 'Finger' not in m]; ang = np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1][:, js].reshape(-1, 3, 3), R[1:][:, js].reshape(-1, 3, 3))).magnitude()).reshape(N - 1, len(js)); q = np.unravel_index(ang.argmax(), ang.shape); big = np.abs(np.diff(ang, axis=0)) if N > 2 else ang; b = np.unravel_index(big.argmax(), big.shape); say(ang.max() <= 35, True, f'jumps: {ang.max():.0f} deg/frame at {NM[js[q[1]]]} f{q[0]}; largest change of speed {big.max():.0f} at {NM[js[b[1]]]} f{b[0]}')
            o = {}
            for s in 'LR':
                xs = X[:, isp('Sole.' + s)]; lo = xs[..., 2].min(1) < .004; mv = np.linalg.norm(np.diff(xs.mean(1)[:, :2], axis=0), axis=1); o[s] = (round(float(lo.mean()), 2), round(float(mv[lo[1:] & lo[:-1]].max(initial=0) * 1000)), round(float(mv[lo[1:] & lo[:-1]].sum() * 1000)))
            print('       feet down: share, largest step and sum mm', o)
    print('GATES', 'FAILED ' + str(bad) if bad else 'passed')
