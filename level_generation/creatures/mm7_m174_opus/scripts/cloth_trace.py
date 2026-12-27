"""cloth_trace.py [-v] [cloth|clips=<name in work/, without .npz>] [clip ...]: how the cloth moves, all clips (the lead's motion_trace/cloth_motion.py, on this project's grids, 25 Dec).
Mantle halves against the chest, skirt and front cloth against the hips, mm per 1/30 s: median, 95 % and most; the share of points that turn back from one frame to the next; frames in which a point is faster than
1.5 times the faster of elbow and wrist (but at least 15 mm). Skirt: the sharpest bend along a pleat against the stand, and how far the front lies behind the line belt to front knee. -v prints every frame."""
import sys, os; import numpy as np; from pose import Fig
A = sys.argv[1:] if __name__ == '__main__' else []; VERB = '-v' in A; src = next((a[6:] for a in A if a.startswith('clips=')), 'clips'); RAW = 'cloth' in A; want = [a for a in A if a not in ('-v', 'cloth') and '=' not in a]
G = Fig(os.environ.get('RIG', 'rig'), src); gR, gC, nz, nu = (int(x) for x in G.g['grid']); st = dict(zip(G.PT, G.g['start'])); own = G.g['follow'] == np.arange(len(G.V))
SET = {'MantleL': st['Mantle.L'] + np.arange(gR * gC), 'MantleR': st['Mantle.R'] + np.arange(gR * gC), 'Skirt': st['Skirt'] + np.arange(nz * nu), 'Front': np.concatenate([st[n] + np.arange((G.vp == n).sum() // 2) for n in G.PT if n.startswith('Front')])}; BASE = {'MantleL': 'B_Chest', 'MantleR': 'B_Chest', 'Skirt': 'B_Pelvis', 'Front': 'B_Pelvis'}
import importlib
def points(c):
    if RAW:
        import sim; X = np.load(sim.P / f'work/{os.environ.get("CLOTH", ".")}/cloth_{c}.npy').astype(float); loc = -np.ones(len(G.V), int); loc[sim.ALL] = np.arange(len(sim.ALL)); return {k: X[:, loc[i]] for k, i in SET.items()}
    i = np.concatenate(list(SET.values())); W, V = G.W[i], G.V[i]; R, p = G.c[c + '|R'], G.c[c + '|p']; M = np.einsum('njab,jcb->njac', R, G.B); t = p - np.einsum('njab,jb->nja', M, G.p0); X = np.einsum('vj,njab,vb->nva', W, M, V, optimize=True) + np.einsum('vj,nja->nva', W, t, optimize=True); o = np.cumsum([0] + [len(x) for x in SET.values()]); return {k: X[:, o[a]:o[a + 1]] for a, k in enumerate(SET)}
def local(c, X, b): R = G.c[c + '|R'][:, G.ix[b]]; p = G.c[c + '|p'][:, G.ix[b]]; return np.einsum('nba,nvb->nva', R, X - p[:, None])
CRE = None
def bend(S):
    """Angle between the pieces above and below each point along a pleat, degrees, (frames, rows-2, columns); rows doubled in height so that a short row counts no more than a long one."""
    Y = S.reshape(len(S), nz, nu, 3); d = np.diff(Y, axis=1); d /= np.linalg.norm(d, axis=3, keepdims=True); return np.degrees(np.arccos(np.clip((d[:, 1:] * d[:, :-1]).sum(3), -1, 1)))
def trace(c):
    X = points(c); lines = []; per = {}
    for k in SET:
        L = local(c, X[k], BASE[k]) * 1000; d = np.diff(L, axis=0); s = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = np.r_[0, ((dot < -.3 * s[1:] * s[:-1]) & (np.minimum(s[1:], s[:-1]) > 4)).mean(1) * 100] if len(s) > 1 else np.zeros(len(s))
        ref = np.zeros(len(s))
        if k.startswith('Mantle'): q = np.stack([local(c, G.c[c + '|p'][:, [G.ix[f'B_{k[-1]}_{j}']]], 'B_Chest')[:, 0] for j in ('Forearm', 'Hand')]) * 1000; ref = np.linalg.norm(np.diff(q, axis=1), axis=2).max(0)
        over = s.max(1) > np.maximum(1.5 * ref, 15) if k.startswith('Mantle') else np.zeros(len(s), bool); acc = np.linalg.norm(np.diff(d, axis=0), axis=2); per[k] = (s, rev, ref, over)
        lines.append(f'{c:9s}{k:8s} speed median {np.median(s, 1).max():4.0f}  95% {np.percentile(s, 95, 1).max():4.0f}  most {s.max():4.0f} f{s.max(1).argmax() + 1}   turn back, worst {rev.max():3.0f} % f{rev.argmax() + 1}, mean {rev.mean():4.1f} %   change of speed 95 % {np.percentile(acc, 95) if len(acc) else 0:4.1f}' + (f'   arm most {ref.max():3.0f}; faster than 1.5 arm: {over.sum()} of {len(s)}' if k.startswith('Mantle') else ''))
    B0 = bend(G.V[SET['Skirt']][None])[0]; b = bend(X['Skirt']) - B0; f, r, u = np.unravel_index(b.argmax(), b.shape); S = X['Skirt'].reshape(-1, nz, nu, 3); fr = G.V[SET['Skirt']].reshape(nz, nu, 3)[-1]; fr = np.flatnonzero((fr[:, 1] < -.1) & (np.abs(fr[:, 0]) < .20)); cave = []
    for n in range(len(S)):
        kn = [G.c[c + '|p'][n, G.ix[f'B_{s}_Calf']] for s in 'LR']; k_ = min(kn, key=lambda x: x[1]) + [0, -.07, 0]; top = S[n, 1, fr].mean(0); z = S[n][:, fr, 2]; y = S[n][:, fr, 1]; t = np.clip((top[2] - z) / (top[2] - k_[2]), 0, 1); m = z > k_[2]; cave.append(np.where(m, y - (top[1] + (k_[1] - top[1]) * t), -9).max())
    cave = np.array(cave) * 1000
    if c not in ('Death', 'Dead'): lines.append(f'{c:9s}Skirt   sharpest bend beyond the stand {b.max():3.0f} deg (f{f}, row {r + 1}, column {u}), 99 % {np.percentile(b, 99):3.0f}, points over 20 deg {(b > 20).mean() * 100:4.1f} %   front behind the line belt to knee, most {cave.max():4.0f} mm f{cave.argmax()}')
    return lines, per, cave, b
if __name__ == '__main__':
    for c in want or [x for x in G.names if x not in ('Dead', 'Rest')]:
        l, per, cave, b = trace(c); print('\n'.join(l), flush=True)
        if VERB:
            for k, (s, rev, ref, over) in per.items():
                print(' ', k); [print(f'    f{i + 1:<3d}{(i + 1) / 30:5.2f}s median {np.median(s[i]):5.0f} most {s[i].max():5.0f} back {rev[i]:3.0f} % | arm {ref[i]:4.0f}', '<' if over[i] else '') for i in range(len(s))]
