"""Real-mesh tests on every frame of every clip (no Blender): gate.py [clip ...]. Arms under their half of the mantle, body, collar, dress, front cloth, shoes, hands, rays, floor; wrist bend and
one-frame turns; planted feet. 'Through' = the line from the limb's own axis to its skin crosses the cloth, depth = distance back to the cloth. Depths in mm with the worst frame. Exit 1 if over a limit."""
import sys, multiprocessing; import numpy as np; import fast, contact; from contact import G, V, W, F, ix
b = lambda a: np.array([p.split('.')[0] for p in a]); fb, vb = b(G.fp), b(G.vp); vL = np.char.endswith(G.vp.astype(str), '.L'); foll = G.g['follow']; gR, gC, nz, nu = G.g['grid']; start = dict(zip(G.PT, G.g['start'])); idx = lambda *n: np.flatnonzero(np.isin(vb, n)); outer = (foll[F] == F).all(1)
MF = {s: F[(G.fp == f'Mantle.{s}') & outer] for s in 'LR'}; ROW = {s: (lambda i: (i // gC, i % gC))(MF[s] - start[f'Mantle.{s}']) for s in 'LR'}; edgeM = {s: ((ROW[s][0] >= gR - 1) | (ROW[s][1] == 0) | (ROW[s][1] == gC - 1)).any(1) for s in 'LR'}
SK = F[(fb == 'Skirt') & outer]; skE = ((SK - start['Skirt']) // nu >= nz - 1).any(1) | ((SK - start['Skirt']) // nu <= 0).any(1); FRV = np.flatnonzero(np.char.startswith(G.vp.astype(str), 'Front') & (foll == np.arange(len(V)))); SHO = idx('Shoe'); BO = idx('Bodice', 'Cord'); HEADF = F[np.isin(fb, ('Mask', 'Cap', 'Skin'))]; BOF = F[np.isin(fb, ('Bodice', 'Cord'))]; boZ = V[BOF][:, :, 2]; boE = (boZ.max(1) > boZ.max() - .02) | (boZ.min(1) < boZ.min() + .02); COL = idx('Collar'); sole = (vb == 'Shoe') & (V[:, 2] < .03)
hw = {s: W[:, [ix[x] for x in G.N if x.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}; HV = {s: np.flatnonzero((vb == 'Arm') & (vL == (s == 'L')) & (hw[s] > .6)) for s in 'LR'}; AV = {s: np.flatnonzero(np.isin(vb, ('Arm', 'Cuff')) & (vL == (s == 'L'))) for s in 'LR'}; RAYS = np.flatnonzero(np.char.startswith(vb.astype(str), 'Ray'))
def inside(P, X, f, op, R=.05): d, h = fast.nearest(P, X, f, R); return np.where((h >= 0) & ~op[np.maximum(h, 0)], -d, -1)
def through(Y, Q, X, f):
    """Skin points Y that lie outside cloth f as seen from their axis points Q."""
    k = len(Y); fl = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X, f); return (np.abs(fast.nearest(Y[fl], X, f, .25)[0]).max() * 1000, int(fl.sum())) if fl.any() else (0., 0)
def axis(Y, a, z): t = np.clip((Y - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1); return a + t[:, None] * (z - a)
COLF = F[fb == 'Collar']; RAYF = F[np.char.startswith(fb.astype(str), 'Ray')]; COE, HDE, SHE = fast.edges(COLF), fast.edges(HEADF), fast.edges(F[fb == 'Shoe']); HE = {s: (lambda e: e[np.isin(e, HV[s]).all(1)])(fast.edges(F[G.fp == f'Arm.{s}'])) for s in 'LR'}; ME = {s: (lambda e: e[(e - start[f'Mantle.{s}'] >= 2 * gC).all(1)])(fast.edges(MF[s])) for s in 'LR'}
def one(c, look=None):
    out = {}
    def rep(k, f, mm, lim, w=''):
        if mm > lim: out.setdefault(k, []).append((float(mm), f, w, lim))
    n = G.n(c); P0 = None; slide = [0., 0.]
    for f in range(n):
        X = G.mesh(c, f, look); R, p = G.turned(c, f, look); hung = {}
        for k, lim, d, *_ in contact.contacts(X, p): rep(k, f, d.max() * 1000, lim, int((d * 1000 > lim).sum()))
        for s in 'LR':
            H = X[HV[s]]; Q = contact.trunk(p, H); d, h = fast.nearest(H, X, contact.TR, .12); m = (h >= 0) & ~contact.crosses(H, Q, X, contact.TR); rep(f'hand {s} in body or dress', f, np.abs(d[m]).max(initial=0) * 1000, 1)
            for n_, f2 in (('head', HEADF), ('collar', COLF), ('rays', RAYF)): rep(f'hand {s} crosses the {n_}', f, int(fast.pierce(X, HE[s], X, f2).sum()), 0)
            rep(f'mantle {s} crosses the head', f, int(fast.pierce(X, ME[s], X, HEADF).sum()), 0)
        rep('shoe crosses the dress (edges)', f, int(fast.pierce(X, SHE, X, SK).sum()), 6); rep('collar crosses the head (edges)', f, int(fast.pierce(X, COE, X, HEADF).sum() + fast.pierce(X, HDE, X, COLF).sum()), 0)
        for part, lim in (('Arm', 3), ('Shoe', 3), ('Mask', 1), ('Cap', 1), ('Collar', 2), ('Skirt', 4), ('Bodice', 3), ('Mantle', 4)): rep('floor ' + part, f, -X[(vb == part)][:, 2].min() * 1000, lim)
        rep('floor rays', f, -X[RAYS][:, 2].min() * 1000, 1); S_ = X[sole]; P0 = S_ if P0 is None else P0
        if c in ('Standing', 'Attack', 'Cast', 'Hit', 'Fidget'): slide = [max(slide[i], float(np.linalg.norm((S_ - P0)[m][:, :2].mean(0)) * 1000)) for i, m in enumerate((vL[sole], ~vL[sole]))]
    Rm = G.c[c + '|R']; q = {}; st = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))).max() if len(M) > 1 else 0
    for s in 'LR': rel = Rm[:, ix[f'B_{s}_Forearm']].transpose(0, 2, 1) @ Rm[:, ix[f'B_{s}_Hand']]; bx = np.degrees(np.arccos(np.clip(rel[:, 0, 0], -1, 1))); side = np.degrees(np.arcsin(np.clip(rel[:, 1, 0], -1, 1))); q[s] = f'wrist {s} bend {bx.max():.0f} sideways {np.abs(side).max():.0f} turn/frame {st(rel):.0f}'
    text = [f'== {c} ({n} frames) {q["L"]} | {q["R"]}' + (f' | feet slide mm {slide[0]:.1f} {slide[1]:.1f}' if c in ('Standing', 'Attack', 'Cast', 'Hit', 'Fidget') else '')]
    for k, v in out.items(): w = max(v); text.append(f'   {k}: {len(v)} frames, worst {w[0]:.0f} (limit {w[3]}) at f{w[1]} {w[2]}, frames {v[0][1]}..{v[-1][1]}')
    return '\n'.join(text), len(out)
if __name__ == '__main__':
    bad = 0
    with multiprocessing.get_context('fork').Pool(5) as pool:
        for t, k in pool.imap(one, [c for c in sys.argv[1:] or G.names if c != 'Dead']): print(t, flush=True); bad += k
    print('GATE', f'{bad} over their limits' if bad else 'clean'); sys.exit(bool(bad))
