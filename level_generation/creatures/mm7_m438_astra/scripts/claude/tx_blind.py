"""tx_blind.py: finds what the painted pictures of the body sheet do not show well (armpits, crotch, folds behind a rim): triangles with more than 40 % of their texels under .35, gathered into pieces that look one way (45 degrees).
Writes work/f2/blind.npz (triangles, turn that brings each piece to the front); tx_sets.py makes the set `blind` from it. Run after tx_project.py of all other sets; then the closed waist inside the trousers is left out; tx_views, tx_codex, tx_project for `blind`."""
from tx_sets import *
def main(least=1.6e-4, most=30):
    s = Sheet('Body', 2048); best = np.zeros(len(s.i))
    for n, S in SETS.items():
        if S['sheet'] == 'Body' and n != 'blind': w = np.load(PT / f'proj_{n}.npz'); best[w['idx']] = np.maximum(best[w['idx']], w['best'])
    m = s.m; f = m['f'].astype(int); lin = np.load(F2 / 'lining.npy'); t = s.fid[s.i]; al = np.bincount(t, minlength=len(f)); no = np.bincount(t, best < .35, len(f)) / np.maximum(al, 1); a, b, c = (m['v'][f[:, j]] for j in range(3)); cr = np.cross(b - a, c - a); area = np.linalg.norm(cr, axis=1) / 2; fn = unit(cr); p = m['part'][f]
    ok = (al > 0) & (no > .4) & ~lin & ~((p == 'Torso').all(1) & (m['v'][f][:, :, 2].mean(1) < 1.005)) & np.isin(p, ('Torso', 'Skull', 'L arm', 'R arm') + LEG + HANDP + ('L foot', 'R foot', 'L heel', 'R heel', 'L toes', 'R toes')).all(1); print('unseen surface', round(area[ok].sum() * 1e4, 1), 'cm2 in', ok.sum(), 'triangles')
    q = np.unique(np.round(m['v'] * 1e5), axis=0, return_inverse=True)[1].ravel()[f]; E = {}
    for i in np.flatnonzero(ok):
        for x, y in ((0, 1), (1, 2), (2, 0)): E.setdefault(tuple(sorted((q[i, x], q[i, y]))), []).append(i)
    nb = {i: set() for i in np.flatnonzero(ok)}
    for l in E.values():
        for i in l: nb[i].update(l)
    left = set(nb); out = []
    while left:
        i = max(left, key=lambda k: area[k]); piece = {i}; go = [i]; left.discard(i); lab = np.isin(p[i, 0], LEG)
        while go:
            k = go.pop()
            for j in nb[k]:
                if j in left and fn[j] @ fn[i] > .70 and np.isin(p[j, 0], LEG) == lab: piece.add(j); left.discard(j); go.append(j)
        out.append(np.array(sorted(piece)))
    out = sorted(out, key=lambda x: -area[x].sum()); out = [x for x in out if area[x].sum() > least][:most]; D = {}
    for i, x in enumerate(out):
        n = unit((fn[x] * area[x][:, None]).sum(0)[None])[0]; y = -n; u = np.array([0, 0, 1.]) if abs(n[2]) < .9 else np.array([0, 1., 0]); xx = unit(np.cross(y, u)[None])[0]; D[f't{i}'] = x; D[f'R{i}'] = np.stack([xx, y, np.cross(xx, y)]); c_ = m['v'][f[x]].mean((0, 1)); print(i, p[x[0], 0], 'at', (c_ * 1000).round().astype(int).tolist(), round(area[x].sum() * 1e4, 1), 'cm2')
    np.savez(F2 / 'blind.npz', **D); print(len(out), 'pieces,', round(sum(area[x].sum() for x in out) * 1e4, 1), 'cm2')
if __name__ == '__main__': main()
