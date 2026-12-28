"""check.py <glb> [clip ...]: per clip, over every key: lowest point of boots, hands, club and rest; how deep the club, the hands and the bracers go into the body; hand to head; wrist, elbow; planted feet; angular speeds of the blow.
Depth: vertices of the moving part against samples of the body's surface (signed by the surface normal), millimetres."""
from ren import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
g = Fig(sys.argv[1]); parts = np.array([str(p) for p in g.parts]); nv = len(g.v); F = g.F; bas = np.array([p[1:] if p[:1] in 'RL' and p[1:2].islower() else p for p in parts]); side = np.array([p[0] if b != p else '' for p, b in zip(parts, bas)])
rng = np.random.default_rng(3); BODY_ = dict(head=['face', 'nose', 'hook', 'ear', 'nape'], beard=['beard', 'lock', 'tache'], trunk=['vest', 'edge', 'shirt', 'belt'], legs=['leg', 'cuff', 'boot', 'seat'], arm=['sleeve', 'armhole', 'brace'])
SETS = {}
for k, q in BODY_.items():
    f = F[np.isin(bas[F[:, 0]], q)]; a, b, c = np.vstack([g.v, g.cv])[f].transpose(1, 0, 2); ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); i = rng.choice(len(f), 9000, p=ar / ar.sum()); w = rng.dirichlet((1, 1, 1), 9000); SETS[k] = (f[i], w)
def depth(X, k, pts, excl=None):
    f, w = SETS[k]; t = X[f]; s = np.einsum('na,nab->nb', w, t); n = unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
    if excl is not None: m = ~np.isin(side[f[:, 0]], [excl]); s, n = s[m], n[m]
    d, i = cKDTree(s).query(pts); v = ((pts - s[i]) * n[i]).sum(1); lat = np.linalg.norm(pts - s[i] - v[:, None] * n[i], axis=1); ok = lat < .012; return max(0., -(v[ok].min()) * 1000) if ok.any() else 0.
def ang(a, b): return np.degrees(np.arccos(np.clip((unit(a) * unit(b)).sum(-1), -1, 1)))
deg = lambda R: np.degrees(Ro.from_matrix(R[1:] @ R[:-1].transpose(0, 2, 1)).magnitude())
for clip in sys.argv[2:] or g.clips():
    t, W = g.world(clip); dt = t[1] - t[0]; low = {k: [] for k in ('boot', 'hand', 'club', 'rest')}; dep = {}; hh = []; tip = []; it = np.linalg.norm(g.cv, axis=1).argmax(); foot = {'R': [], 'L': []}
    for i in range(len(t)):
        M = {k: m[i] for k, m in W.items()}; X, N = g.pose(M); y = X[:, 1] * 1000; bo = np.isin(bas, ['boot', 'sole']); ha = np.isin(bas, ['palm', 'brace', 'digit0', 'digit1', 'digit2', 'digit3', 'digit4']); cl = bas == 'club'; [low[k].append(y[m].min()) for k, m in (('boot', bo), ('hand', ha), ('club', cl), ('rest', ~(bo | ha | cl)))]; tip.append(X[nv + it]); head = X[np.isin(bas, ['face', 'nose', 'hook'])]
        for S in 'RL': foot[S].append(y[(bas == 'sole') & (side == S)].min())
        for S in 'RL':
            h = X[(np.isin(bas, ['palm', 'digit0', 'digit1', 'digit2', 'digit3', 'digit4'])) & (side == S)]; br = X[(bas == 'brace') & (side == S)]; hh.append((cKDTree(head).query(h)[0].min() * 1000, i, S))
            for k in ('head', 'beard', 'trunk', 'legs'): dep[f'{S}hand>{k}'] = max(dep.get(f'{S}hand>{k}', (0, 0)), (depth(X, k, h), i)); dep[f'{S}brace>{k}'] = max(dep.get(f'{S}brace>{k}', (0, 0)), (depth(X, k, br), i))
        for k in SETS: dep[f'club>{k}'] = max(dep.get(f'club>{k}', (0, 0)), (depth(X, k, X[cl], 'R' if k == 'arm' else None), i))
    tip = np.array(tip) * 1000; print(f'== {clip} {t[-1]:.3f} s {len(t)} keys'); print('  lowest mm', {k: (round(min(v), 1), int(np.argmin(v))) for k, v in low.items()}, 'boots highest low', round(max(low['boot']), 1)); print('  depth mm (key)', {k: (round(v[0], 1), v[1]) for k, v in dep.items() if v[0] > 1.5}); m = min(hh); print('  hand to head cm', round(m[0] / 10, 1), 'key', m[1], m[2])
    for S in 'RL':
        b = f'B_{S}_'; wr = ang(W[b + 'Hand'][:, :3, 3] - W[b + 'Forearm'][:, :3, 3], -W[b + 'Hand'][:, :3, 1]); el = ang(W[b + 'Forearm'][:, :3, 3] - W[b + 'UpperArm'][:, :3, 3], W[b + 'Hand'][:, :3, 3] - W[b + 'Forearm'][:, :3, 3]); f = W[b + 'Foot'][:, :3, 3] * 1000; tj = W[b + 'Toe0'][:, :3, 3] * 1000; pl = np.array(foot[S]) < 4; mv = np.linalg.norm(np.diff(tj[:, [0, 2]], axis=0), axis=1); pp = pl[1:] & pl[:-1]; kn = W[b + 'Calf'][:, :3, 3] * 1000; print(f'  {S} wrist max {wr.max():.0f} at {wr.argmax()}, elbow bend {el.min():.0f}..{el.max():.0f}, planted keys {pl.sum()}, largest toe step while planted {mv[pp].max() if pp.any() else 0:.1f} mm/key, sole {min(foot[S]):.1f}..{max(foot[S]):.1f}')
    j = {k: deg(W[k][:, :3, :3]) for k in g.names}; big = sorted(((v.max(), k, int(v.argmax()) + 1) for k, v in j.items() if 'Finger' not in k), reverse=True)[:6]; print('  fastest joints deg/key', [(k, round(v), i) for v, k, i in big])
    if clip == 'Attack':
        b = 'B_R_'; wr = ang(W[b + 'Hand'][:, :3, 3] - W[b + 'Forearm'][:, :3, 3], -W[b + 'Hand'][:, :3, 1]); print('  wrist per key', wr.round().astype(int).tolist())
        e = dict(hips=deg(W['B_Pelvis'][:, :3, :3]) / dt, chest=deg(W['B_Spine2'][:, :3, :3]) / dt, upper=deg(W['B_R_UpperArm'][:, :3, :3]) / dt, fore=deg(W['B_R_Forearm'][:, :3, :3]) / dt); sp = np.linalg.norm(np.diff(tip, axis=0), axis=1) / dt / 1000; print('  peaks (key, deg/s)', {k: (int(v[8:26].argmax()) + 9, round(v[8:26].max())) for k, v in e.items()}, 'tip', int(sp[8:26].argmax()) + 9, round(sp[8:26].max(), 1), 'm/s'); h = 20; print('  hit: tip', tip[h].round(), 'hand', (W['B_R_Hand'][h, :3, 3] * 1000).round(), 'lean of chest', round(ang(W['B_Spine2'][h, :3, 1], np.array([0, 1., 0])).item(), 1)); hip = W['B_Pelvis'][:, :3, 3] * 1000; print('  hips z', hip[::3, 2].round().tolist(), 'y', hip[::3, 1].round().tolist())
        d = W['Sword'][:, :3, 1]; print('  club elevation/bearing', [(k, round(float(np.degrees(np.arctan2(q[1], np.hypot(q[0], q[2]))))), round(float(np.degrees(np.arctan2(q[0], q[2]))))) for k, q in enumerate(d) if k < 18 or k > 30 and k % 2]); 0 and print('  tip', [(k, *q.round().astype(int).tolist()) for k, q in enumerate(tip) if k <= 26]); 0 and print('  hand', [(k, *(W['B_R_Hand'][k, :3, 3] * 1000).round().astype(int).tolist()) for k in range(0, 18)])
