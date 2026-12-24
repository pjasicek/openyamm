"""One-shots start and end in the stand, planted feet stay, loops close, nothing under the floor, largest turn of a joint per frame."""
from anim import *
d = np.load(P / 'work/clips.npz'); S = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]; SV = {s: np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0] for s in 'LR'}; B = np.nonzero(~np.char.startswith(PT, 'X.'))[0]
for c in sorted({k.split('|')[0] for k in d.files}):
    R, p = d[c + '|R'], d[c + '|p']; X = r.skin(R, p); e = lambda f, T=S: round(1000 * float(np.linalg.norm(X[f] - T, axis=1).max()), 2); o = [c]
    if c in ('Attack', 'Hit', 'Fidget', 'Death'): o += ['start/end off the stand mm', e(0), e(-1) if c != 'Death' else '-']
    elif c != 'Dead': o += ['loop gap mm', e(0, X[-1])]
    if c in ('Attack', 'Hit', 'Fidget', 'Standing'): o += ['foot slide mm', {s: round(1000 * float(np.linalg.norm(X[:, SV[s]] - X[:1, SV[s]], axis=2).max()), 1) for s in 'LR'}]
    if c == 'Attack': o += ['right foot while planted back (0.24-0.66 s)', round(1000 * float(np.linalg.norm(X[8:20, SV['R']] - X[8:9, SV['R']], axis=2).max()), 1)]
    z = X[:, B, 2].min(1); zx = X[:, np.char.startswith(PT, 'X.Crossbow'), 2].min(1); rel = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); q = rel[:-1].transpose(0, 1, 3, 2) @ rel[1:]; al = np.degrees(np.arccos(np.clip((np.trace(q, axis1=2, axis2=3) - 1) / 2, -1, 1))); al[:, [i for i, n in enumerate(NM) if any(x in n for x in ('Sash', 'Hair', 'Scarf', 'Quiver'))]] = 0; k = np.unravel_index(al.argmax(), al.shape); print(*o, '| lowest mm', round(1000 * float(z.min()), 1), '@', int(z.argmin()), 'crossbow', round(1000 * float(zx.min()), 1), '| joint', round(float(al.max())), 'deg/frame', NM[k[1]], '@', int(k[0]))
