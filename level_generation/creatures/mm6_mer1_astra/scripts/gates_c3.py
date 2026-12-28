"""New gates of final review 2. gates_c3.py [glb] [club glb]: 1 grip error at quarter keys from the GLB as the game moves it (<= 6 mm while the club is held), 2 palms on the coat in Death 9 to 15 (<= 5 mm, never inside), 3 jaw against the coat in every key of every clip,
4 buckle against the coat in every clip, 5 corpse per part over the floor. 2 to 5 pose work/mesh.json with the matrices of the GLB."""
import sys; AG = sys.argv[1:]; sys.argv = sys.argv[:1]
from motion import *
from near import Tree
from fk import G
gp = AG[0] if AG else str(P / 'export/mm6_mer1.glb'); g = G('', gp); BP = np.array(list(pos.values())); ix = {k: i for i, k in enumerate(names)}; B_ = [g.n[i]['name'] for i in g.j['skins'][0]['joints']]; nm = ['B_' + k for k in names]; nm = [k if k in B_ else k[2:] for k in nm]
def mats(r, at=None): t, w = g.world(r, at); M = np.stack([w[k] for k in nm], 1).copy(); M[:, :, :3, :3] = np.einsum('ab,fnbc,cd->fnad', C, M[:, :, :3, :3], C.T); M[:, :, :3, 3] = M[:, :, :3, 3] @ C.T * 1000; return M
def posed(m): h = m.copy(); h[:, :3, 3] -= np.einsum('iab,ib->ia', h[:, :3, :3], BP); return skin(h)
bad = []
def out(name, ok, *a): print(('ok   ' if ok else 'FAIL ') + name, *a); bad.append(name) if not ok else None
# 1
q = np.arange(44 * 4 + 1) / 4; M = mats('Attack', q / 30); H, K = M[:, ix['R_Hand']], M[:, ix['Club']]; rel = np.linalg.inv(H) @ K; pts = np.array([[0, 0, z, 1.] for z in (-60, 0, 60)]); L = np.einsum('fab,pb->fpa', rel, pts)[:, :, :3]; ref = L[(q >= 7) & (q <= 36) & (q % 1 == 0)].mean(0); lo = np.minimum(q.astype(int), 43) * 4; a = (q % 1)[:, None, None]; way = L[lo] * (1 - a) + L[np.minimum(lo + 4, len(q) - 1)] * a; e = np.linalg.norm(L - way, axis=2).max(1); held = (q >= 3) & (q <= 40)
out('grip between the keys, mm, frames 3 to 40', e[held].max() <= 6, 'worst', e[held].max().round(2), 'at', q[held][e[held].argmax()]); e2 = np.linalg.norm(L - ref, axis=2).max(1); h2 = (q >= 7) & (q <= 36); print('     against the mean grip, frames 7 to 36: worst', e2[h2].max().round(2), 'at', q[h2][e2[h2].argmax()])
# 2
coat = F[np.isin(lab[F[:, 0]], ['Doublet', 'Belt', 'Robe', 'Binding'])]; tun = F[np.isin(lab[F[:, 0]], ['Doublet', 'Binding'])]; MD = mats('Death'); rows = []
for i in range(6, 19):
    w = posed(MD[i]) * .001; t = Tree(w, coat); r = []
    for s in 'RL': d = t.signed(w[lab == s + '_Palm']) * 1000; r.append(float(d[d > -40].min()))
    rows.append(r)
R_ = np.array(rows); k = slice(3, 10); print('     Death 6 to 18, hand to coat mm, right', R_[:, 0].round(1).tolist(), 'left', R_[:, 1].round(1).tolist()); out('palm on the coat, Death 9 to 15', (R_[k].min(1) <= 5).all() and R_[k].min() >= -.5, 'nearest palm at most', R_[k].min(1).max().round(1), 'deepest', R_[k].min().round(1))
# 3, 4
wn = np.array(names)[J[np.arange(len(V)), W.argmax(1)]]; jaw = np.flatnonzero((lab == 'Face') & (V[:, 1] < -75) & (V[:, 2] > 1478) & (V[:, 2] < 1560)); bk = np.flatnonzero(lab == 'Buckle'); T_ = tun
for r in ('Standing', 'Walk2', 'Jog', 'Fidget', 'Attack', 'Hit', 'Death', 'Dead'):
    M = mats(r); M = M[::3] if r == 'Standing' else M[:1] if r == 'Dead' else M; d = np.empty((len(M), 2))
    for i, m in enumerate(M):
        w = posed(m) * .001; t = Tree(w, T_)
        for j, s in enumerate((jaw, bk)): x = t.signed(w[s]) * 1000; x = np.where((x < -3) & ~t.inside(w[s]), 99, x); d[i, j] = x.min()
    for j, n in enumerate(('jaw against coat', 'buckle against coat')): c = d[:, j]; out(f'{n:20s} {r:9s}', c.min() >= -.5, 'nearest mm', c.min().round(1), 'frame', int(c.argmin()), 'frames inside', np.flatnonzero(c < -.5).tolist())
# 5
w = posed(mats('Dead')[0]); print('     corpse, lowest point over the floor mm', {k: float(w[lab == k, 2].min().round(1)) for k in ('Face', 'Cap', 'Doublet', 'Binding', 'Robe', 'Purse', 'Flap', 'R_Boot', 'L_Boot', 'R_Palm', 'L_Palm', 'R_Sleeve', 'L_Sleeve')}); z = {k: w[lab == k, 2].min() for k in ('Doublet', 'Purse', 'R_Boot', 'L_Boot', 'R_Palm', 'L_Palm')}; z['Head'] = min(w[lab == 'Face', 2].min(), w[lab == 'Cap', 2].min()); out('corpse on the floor', max(z.values()) <= 6 and min(z.values()) >= -2, {k: float(x.round(1)) for k, x in z.items()})
print('NEW GATES', 'FAIL ' + ', '.join(x.strip() for x in bad) if bad else 'no FAIL')
