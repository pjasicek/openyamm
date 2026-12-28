"""Every frame of every clip on the real game mesh: gates.py [clip ...]. Arms against body, head and cloth; shoulder caps, beard and head cloth against the collar; aprons against the legs; leg against leg; stretch, floor, wrist, jumps, planted feet."""
import sys
from posed import *
from nb import Tree
c = dict(np.load(__import__('os').environ.get('CLIPS', P / 'work/clips.npz'))); names = [] if __name__ != '__main__' else [a for a in sys.argv[1:]] or [k for k in ('Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')]; PN = np.array(PARTS); FP = PN[part[FC[:, 0]]]
def edges_of(T): return np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
E = edges_of(FC); L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L0 > .004]; L0 = L0[L0 > .004]; EP = PN[part[E[:, 0]]]
like = lambda *k: [n for n in PARTS if n.startswith(k)]; F_ = lambda ks: FC[np.isin(FP, ks)]
def outer(T, x=V):
    """the collar's outer sheet alone: beside a folded inner one a point high above the collar counted as deep in it (52 mm, 27 Dec)"""
    from hang import CU, OT
    k = {tuple(sorted(q)) for q in CU[OT].tolist()}; return T[[tuple(sorted(q)) in k for q in T.tolist()]]
def through(x, a, b):
    """Edges of parts a through the faces of parts b, and how deep (mm) the points of a then lie behind b."""
    T, e = F_(b), edges_of(F_(a)); u, i = np.unique(T, return_inverse=True); t = Tree(x[u], i.reshape(-1, 3)); p, q = x[e[:, 0]], x[e[:, 1]]; l = np.linalg.norm(q - p, axis=1); k = l > 1e-6; e, p, q, l = e[k], p[k], q[k], l[k]; r = t.rays(p, (q - p) / l[:, None], l)[1] >= 0
    if not r.any(): return 0, 0.
    vs = np.unique(e[r]); n, j, d = t.near(x[vs]); h = -((x[vs] - n) * t.N[j]).sum(1)
    if list(b) == ['Collar']:                               # both sheets and the outer one alone must say so
        u, i = np.unique(OUTER, return_inverse=True); t2 = Tree(x[u], i.reshape(-1, 3)); n2, j2, _ = t2.near(x[vs]); h = np.minimum(h, np.maximum(-((x[vs] - n2) * t2.N[j2]).sum(1), 0))
    return int(r.sum()), float(np.where(h >= .8 * d, h, 0).max()) * 1e3      # a point past the rim of an open sheet is beside it, not behind it
OUTER = outer(F_(['Collar'])); AR = {s: like('Hand.' + s, 'Forearm.' + s, 'Bracer.' + s) for s in 'LR'}; HEADS = like('Head', 'Crown', 'Horn', 'Socket', 'Beard'); print(PARTS)
TESTS = [(f'{s} hand or forearm in body, head, legs, collar', AR[s], [n for n in PARTS if n not in AR[s] and not n.startswith(('UpperArm.' + s, 'Elbow.' + s, 'ShoulderCap.' + s, 'Stud'))], 3) for s in 'LR'] + [(f'{s} shoulder in the collar', like('ShoulderCap.' + s, 'UpperArm.' + s), ['Collar'], 6) for s in 'LR'] + [('beard in the collar', ['Beard'], ['Collar'], 4), ('head cloth in the collar', ['HeadCloth'], ['Collar'], 12), ('head cloth in the shoulders', ['HeadCloth'], like('ShoulderCap', 'UpperArm'), 6), ('aprons in the legs', like('Apron'), like('Thigh', 'Shin', 'Kneecap', 'Knee'), 6), ('left leg in the right', like('Thigh.L', 'Shin.L', 'Knee.L', 'Kneecap.L', 'Anklet.L', 'Foot.L'), like('Thigh.R', 'Shin.R', 'Knee.R', 'Kneecap.R', 'Anklet.R', 'Foot.R'), 3)]
bad = 0
for n in names:
    R, p = c[n + '|R'], c[n + '|p']; N = 1 if n == 'Dead' else len(R); X = skin(R[:N], p[:N]); print(f'== {n} {N} frames')
    for txt, a, b, lim in TESTS:
        L = [(f, *through(X[f], a, b)) for f in range(N)]; w = max(L, key=lambda z: z[2]); k = [z[0] for z in L if z[2] > lim]; bad += bool(k); print('  %s %s: contact in %d frames, deepest %.0f mm at f%d%s' % ('FAIL' if k else 'ok  ', txt, sum(z[1] > 0 for z in L), w[2], w[0], f', deeper than {lim} mm in {len(k)} frames {k[0]}..{k[-1]}' if k else ''))
    d = np.linalg.norm(X[:, E[:, 0]] - X[:, E[:, 1]], axis=2) / L0; q = np.unravel_index(d.argmax(), d.shape); print('  %s stretch %.2f (%s f%d)' % ('ok  ' if d.max() < 2.5 else 'FAIL', d.max(), EP[q[1]], q[0]), {str(k): round(float(d[:, EP == k].max()), 2) for k in np.unique(EP) if d[:, EP == k].max() > 1.5}); z = X[..., 2].min(1); print('  %s floor: lowest %.0f mm, highest lowest %.0f; wrist bend L %.0f R %.0f' % ('ok  ' if z.min() > -.005 else 'FAIL', z.min() * 1e3, z.max() * 1e3, bend(R, 'L').max(), bend(R, 'R').max()))
    if n == 'Dead': print('   lowest mm', {k: round(float(X[0][isp(k)][:, 2].min() * 1000)) for k in ('Trunk', 'Collar', 'HeadCloth', 'Crown', 'Pelvis', 'ApronBack', 'Hand.L', 'Hand.R', 'Forearm.L', 'Forearm.R', 'Foot.L', 'Foot.R', 'Thigh.L', 'Thigh.R')})
    if N > 1:
        js = [i for i, m in enumerate(NM) if 'Finger' not in m]; ang = np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1][:, js].reshape(-1, 3, 3), R[1:][:, js].reshape(-1, 3, 3))).magnitude()).reshape(len(R) - 1, len(js)); top = np.argsort(-ang.max(0))[:5]; print('   fastest joints deg/frame', {NM[js[i]]: (round(float(ang[:, i].max())), int(ang[:, i].argmax())) for i in top}); o = {}
        for s in 'LR': xs = X[:, isp('Foot.' + s)]; lo = xs[..., 2].min(1) < .004; mv = np.linalg.norm(np.diff(xs.mean(1)[:, :2], axis=0), axis=1); o[s] = (round(float(lo.mean()), 2), round(float(mv[lo[1:] & lo[:-1]].max(initial=0) * 1000)))
        print('   feet down share, largest step mm', o)
print('GATES', f'{bad} FAILED' if bad else 'passed')
