"""Motion gate on the final mesh, every frame of every clip: hands, forearms, rings, fins and cloth against the body, floor, feet slide, start and end pose, jumps, blow.
blender -b -P gate.py -- [clip ...]"""
exec(open(__file__.replace('gate.py', 'helpers.py')).read()); CLIPDIR = next((x[4:] for x in sys.argv if x.startswith('dir=')), 'work'); sys.argv = [x for x in sys.argv if not x.startswith('dir=')]; g = np.load(P / 'work/rig.npz'); c = np.load(P / CLIPDIR / "clips.npz"); mc = np.load(P / CLIPDIR / "mesh_clips.npz"); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = np.array([str(x) for x in g['parts']])[g['part']]; F, W, pos = g['f'], g['w'], g['pos']; fp = PT[F[:, 0]]; base = np.array([x.split('.')[0].split('_')[0] for x in fp])
js = lambda s, *k: W[:, [i for i, n in enumerate(N) if n.startswith(f'B_{s}_') and any(q in n for q in k)]].sum(1); tri = lambda m, lo: m[F].min(1) > lo
S = {}
for s in 'LR':
    hd, arm = js(s, 'Hand', 'Finger', 'Thumb'), js(s, 'Hand', 'Finger', 'Thumb', 'Forearm', 'UpperArm'); S['hand ' + s] = tri(hd, .8); S['forearm ' + s] = tri(js(s, 'Forearm', 'Hand'), .85) & ~S['hand ' + s] & np.isin(base, ['Skin']); S['armband ' + s] = np.isin(base, ['Rings', 'Ruff']) & np.array([x.endswith('.' + s) for x in fp]); S['arm ' + s] = tri(arm, .5); S['fin ' + s] = np.isin(base, ['Fin', 'FinSpine', 'FinRib']) & np.array([x.endswith('.' + s) for x in fp]) & (tri(js(s, 'Fin1', 'Fin2'), .7)); S['leg ' + s] = tri(js(s, 'Thigh', 'Calf', 'Foot', 'Toe'), .7) & np.isin(base, ['Skin']); S['fringe ' + s] = np.isin(base, ['Fringe', 'Cord']) & np.array([x.endswith('.' + s) for x in fp])
armA = S['arm L'] | S['arm R'] | S['armband L'] | S['armband R']; torso = ~armA & ~np.isin(base, ['Fringe', 'Cord', 'Fin', 'FinSpine', 'FinRib'])
def tree(X, m): u, i = np.unique(F[m], return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), .03)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m * 1000
PAIR = []
for s, o in ('LR', 'RL'): PAIR += [(f'hand {s}', 'torso', torso), (f'hand {s}', 'other arm', S['arm ' + o] | S['armband ' + o]), (f'forearm {s}', 'torso', torso), (f'hand {s}', 'fin', S['fin ' + s] | S['fin ' + o]), (f'fin {s}', 'body', (torso & ~np.isin(base, ['Head', 'Eye', 'Fang', 'Tooth'])) | armA), (f'armband {s}', 'fin/head', S['fin ' + s] | np.isin(base, ['Head'])), (f'leg {s}', 'skirt/apron', np.isin(base, ['Skirt', 'Apron'])), (f'leg {s}', 'other leg', S['leg ' + o] | S['fringe ' + o])]
step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1)))
clips = [x for x in ARG if '=' not in x] or [k for k in ('Standing', 'Walk', 'Run', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death')]; stand = mc['Standing'][0]
for k in clips:
    X, R, p = mc[k], c[k + '|R'], c[k + '|p']; n = len(X); out = {}
    for f in range(n):
        T = {}
        for a, b, m in PAIR:
            ta = T.setdefault(a, tree(X[f], S[a])); tb = T.setdefault(a + b, tree(X[f], m)); o = tb.overlap(ta)
            if o: mi = np.flatnonzero(m); d = depth(tb, X[f][np.unique(F[S[a]])]); out.setdefault(f'{a} in {b}', []).append((f, len(o), d, {str(base[mi[i]]) for i, _ in o}))
    s0, s1 = (np.linalg.norm(X[i] - stand, axis=1).max() * 1000 for i in (0, -1)); jump = max((np.max(step(R[:, i])), N[i]) for i in range(len(N))) if n > 1 else (0, ''); fl = X[..., 2].min(1) * 1000; ft = [ix['B_L_Foot'], ix['B_R_Foot']]; sl = np.linalg.norm((p[:, ft] - p[:1, ft])[..., :2], axis=2).max() * 1000
    print(f'== {k} ({n} f): from the stand mm {s0:.0f} at the start, {s1:.0f} at the end; lowest point {fl.min():.0f} mm (frame {fl.argmin()}); feet move {sl:.0f} mm; biggest turn {jump[0]:.0f} deg/frame {jump[1]}')
    for q, L in out.items(): w = max(L, key=lambda z: z[2]); print(f'   {q}: {len(L)} f ({L[0][0]}..{L[-1][0]}), worst frame {w[0]}: {w[1]} pairs, {w[2]:.0f} mm, {sorted(set().union(*[z[3] for z in L]))}')
