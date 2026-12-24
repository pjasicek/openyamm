"""The motion check in numbers, on the game mesh at every frame of every clip: hands and sleeves against body, head and the other arm; cape and hair against legs, body and floor; wrists; jumps; planted feet; starts and ends. gates.py [clips]"""
import sys
from anim import *
from anim import _arm
d = np.load(P / 'work/clips.npz'); ALL = sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}); names = sys.argv[1:] or ALL; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]
HEADF = F[np.isin(BASE[F[:, 0]], ('Head',))]; SKIRT = np.nonzero((PT == 'Tunic') & (r.V[:, 2] < .87) & (_arm < .3))[0]; LEGF = F[np.isin(BASE[F[:, 0]], ('Leggings', 'Boot', 'Heel', 'Band'))]; LEGV = np.nonzero((BASE == 'Leggings') | (BASE == 'Boot'))[0]
CV, HRV, CPV = (np.nonzero(np.isin(BASE, b))[0] for b in (('Cape',), ('Hair', 'Locks'), ('Capelet',))); TUNF = F[(PT[F[:, 0]] == 'Tunic')]; CLOF = F[np.isin(BASE[F[:, 0]], ('Capelet',))]; LOWH = HRV[r.V[HRV][:, 2] < 1.40]
def dep(X, idx, f, lim=.05):
    dd, i, q, _, n = Tree(X, f).near(X[idx], lim); so = ((X[idx] - q) * n).sum(1); return np.where((i < 0) | (so > 0), 0, dd)
for c in names:
    R, p = d[c + '|R'], d[c + '|p']; V = r.skin(R, p); n = len(V); w = {}
    def add(k, m, f): m = round(1000 * float(m), 1); w[k] = max(w.get(k, (0, 0, 0)), (m, f, 0))
    for f in range(n):
        X = V[f]
        for s in 'LR':
            for g, fc in (('body', CORE), ('head', HEADF)): add(f'hand{s}/{g}', dep(X, HV[s], fc).max(), f); add(f'sleeve{s}/{g}', dep(X, FORE[s], fc).max(), f)
        add('armL/armR', dep(X, HV['L'], FA['R']).max(), f); q = dep(X, CV, LEGF, .06); add('cape in legs', q.max(), f); w['cape in legs n'] = max(w.get('cape in legs n', (0, 0)), (int((q > .004).sum()), f)); q = dep(X, CV, TUNF, .06); w['cape in tunic n'] = max(w.get('cape in tunic n', (0, 0)), (int((q > .006).sum()), f)); add('hair in capelet', dep(X, LOWH, CLOF, .03).max(), f); add('legs through skirt', dep(X, SKIRT, LEGF, .04).max(), f)
    print(f'== {c} {n} frames; mm deep @frame:', {k: v[:2] for k, v in w.items() if v[0] > 0}); z = V[..., 2]
    print('   floor, lowest mm: body', *(lambda a: (round(1000 * float(a.min()), 1), '@', int(a.argmin())))(z[:, SOLID].min(1)), 'cape', *(lambda a: (round(1000 * float(a.min()), 1), '@', int(a.argmin())))(z[:, CV].min(1)), 'hair', round(1000 * float(z[:, HRV].min()), 1), '; highest low point', round(1000 * float(z[:, SOLID].min(1).max()), 1))
    rel = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); T_ = rel[:-1].transpose(0, 1, 3, 2) @ rel[1:]; al = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); ch = np.array([x.startswith(('B_Cape', 'B_Hair', 'B_Flap')) for x in NM]); o = []
    for m in (~ch, ch): a_ = np.where(m[None], al, 0); k = np.unravel_index(a_.argmax(), a_.shape); o += [round(float(a_.max()), 1), NM[k[1]], int(k[0])]
    b = {s: bend_of(R, s) for s in 'LR'}; print('   largest joint step deg', o, '; wrist back', {s: (round(float(v[0].min())), round(float(v[0].max()))) for s, v in b.items()}, 'side', {s: (round(float(v[1].min())), round(float(v[1].max()))) for s, v in b.items()})
    if c in ('Standing', 'Cast', 'Hit', 'Fidget'): print('   feet slide mm', {s: round(1000 * max(float(np.linalg.norm(p[:, ix[f'B_{s}_{x}']] - p[0, ix[f'B_{s}_{x}']], axis=1).max()) for x in ('Foot', 'Toe0')), 1) for s in 'LR'})
    if c not in ('Walking', 'Jog', 'Dead'): e = lambda q: round(1000 * float(np.linalg.norm(V[q] - r.skin(R0[None], p0[None])[0], axis=1).max()), 2); print('   start / end against Standing mm', e(0), '-' if c == 'Death' else e(-1))
    if c in ('Walking', 'Jog', 'Standing'): print('   loop mm', round(1000 * float(np.linalg.norm(V[0] - V[-1], axis=1).max()), 2))
    if c == 'Dead': tp_ = r.W.argmax(1); print('   lying, lowest point of each part mm', {NM[b][2:]: int(round(1000 * float(V[-1][tp_ == b, 2].min()))) for b in range(len(NM)) if 'Finger' not in NM[b] and (tp_ == b).any()})
