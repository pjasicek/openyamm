"""Real-mesh tests on every frame of every clip (no Blender): gate.py [clip ...]. Hands, cuffs and arms against skirt, front cloth, top, head and hair; staff against the body; feet against
the skirt; front cloth against the skirt; skin through the top; locks in the chest; floor; wrists; planted feet; the staff's foot in Standing. Depths in mm with the worst frame. Exit 1 if anything is over its limit."""
import sys, multiprocessing; import numpy as np; import fast; from pose import Fig
G = Fig(); V, W, F, ix = G.V, G.W, G.F, G.ix; nb = G.nb; bs = lambda a: np.array([p.split('.')[0] for p in a]); fb, vb = bs(G.fp), bs(G.vp)[:nb]; vL = np.char.endswith(G.vp[:nb].astype(str), '.L'); full = np.arange(nb)
def border(f): X = np.vstack([V, G.sv + 99]); u = np.unique(X.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)
arm = {s: W[:, [ix[x] for x in G.N if G.under(ix[x], ix[f'B_{s}_UpperArm'])]].sum(1) for s in 'LR'}; aw = arm['L'] + arm['R']; low = {s: W[:, [ix[x] for x in G.N if G.under(ix[x], ix[f'B_{s}_Forearm'])]].sum(1) for s in 'LR'}
FR = ('Band', 'LongCream', 'ShortCream', 'ShortRed', 'Tab'); set_ = lambda m: (F[m], border(F[m])); SK, FC, TP, HD, CH = set_(fb == 'Skirt'), set_(np.isin(fb, FR)), set_(np.isin(fb, ('Top', 'Collar'))), set_(np.isin(fb, ('Hair', 'Skin')) & (np.r_[V[:, 2], np.zeros(len(G.sv))][F].min(1) > 1.55)), set_(np.isin(fb, ('Skin', 'Top')) & (np.r_[aw, np.ones(len(G.sv))][F].max(1) < .15))
HV = {s: np.flatnonzero((vb == 'Hand') & (vL == (s == 'L')) & (low[s] > .97)) for s in 'LR'}; AV = {s: np.flatnonzero(np.isin(vb, ('Skin', 'Cuff')) & (low[s] > .97)) for s in 'LR'}; FT = np.flatnonzero((vb == 'Foot') & (V[:, 1] > -.085)); FO = np.flatnonzero(np.isin(vb, FR) & (V[:, 2] < 1.02)); LK = np.flatnonzero((vb == 'Hair') & (V[:, 1] < -.05) & (V[:, 2] < 1.52)); sole = (vb == 'Foot') & (V[:, 2] < .03); ST = np.arange(len(G.sv)) + nb; shaft = ST[np.abs(G.sv[:, 1]) > .10]
BODY = np.vstack([SK[0], TP[0], HD[0]]); boO = np.r_[SK[1], TP[1], HD[1]]; EV = fast.edges(G.sf if hasattr(G, 'sf') else F[fb == 'Staff'])
def deep(P, X, fo, R=.06): d, h = fast.nearest(P, X, fo[0], R); return np.where((h >= 0) & ~fo[1][np.maximum(h, 0)], -d, -1)
IN = np.flatnonzero((vb == 'Skin') & (V[:, 2] < 1.50) & (V[:, 2] > 1.10)); X0 = G.mesh('Rest', 0); IN = IN[deep(X0[IN], X0, TP, .05) > .0015]      # skin the top covers at rest
def one(c):
    out = {}
    def rep(k, f, mm, lim, w=''):
        if mm > lim: out.setdefault(k, []).append((float(mm), f, str(w), lim))
    n = G.n(c); P0 = None; slide = [0., 0.]; S0 = None; sl = 0.
    for f in range(n):
        X = G.mesh(c, f); p = G.c[c + '|p'][f]
        for s in 'LR':
            rep(f'hand {s} in the skirt', f, deep(X[HV[s]], X, SK).max() * 1000, 1); rep(f'hand {s} in the front cloth', f, deep(X[HV[s]], X, FC, .012).max() * 1000, 1); rep(f'hand {s} in top or collar', f, deep(X[HV[s]], X, TP).max() * 1000, 1); rep(f'hand {s} in head or hair', f, deep(X[HV[s]], X, HD).max() * 1000, 1)
            rep(f'forearm {s} in the skirt', f, deep(X[AV[s]], X, SK).max() * 1000, 2); rep(f'forearm {s} in top or collar', f, deep(X[AV[s]], X, TP).max() * 1000, 3)
        Y = X[shaft]; rep('staff in the body', f, deep(Y, X, (BODY, boO)).max() * 1000, 1); fl = fast.pierce(X, EV, X, SK[0]); rep('staff edges through the skirt', f, fl.sum(), 0)
        d, h = fast.nearest(X[FT], X, SK[0], .25); e = np.where((h >= 0) & ~SK[1][np.maximum(h, 0)], d, -1); rep('foot or leg outside the skirt above its hem', f, e.max() * 1000, 4, int((e > .004).sum()))
        e = deep(X[FO], X, SK, .10); rep('front cloth in the skirt', f, e.max() * 1000, 2, int((e > .002).sum())); rep('locks in chest or top', f, deep(X[LK], X, CH, .02).max() * 1000, 3); d, h = fast.nearest(X[IN], X, TP[0], .05); e = np.where((h >= 0) & ~TP[1][np.maximum(h, 0)], d, 0); rep('skin through the top', f, e.max() * 1000, 1, V[IN[e.argmax()]].round(2).tolist())
        for part, lim in (('Skirt', 4), ('Hand', 3), ('Foot', 3), ('Hair', 5), ('Top', 4), ('Collar', 4), ('Skin', 4), ('Band', 5), ('LongCream', 5)): rep('floor ' + part, f, -X[:nb][vb == part][:, 2].min() * 1000, lim)
        rep('floor Staff', f, -X[ST][:, 2].min() * 1000, 3)
        S_ = X[:nb][sole]; P0 = S_ if P0 is None else P0; q = X[ST][G.sv[:, 1] < -1.29].mean(0); S0 = q if S0 is None else S0
        if c in ('Standing', 'Hit', 'Fidget'): slide = [max(slide[i], float(np.linalg.norm((S_ - P0)[m][:, :2].mean(0)) * 1000)) for i, m in enumerate((vL[sole], ~vL[sole]))]; sl = max(sl, float(np.linalg.norm(q - S0)) * 1000)
    kn = ''
    if c in ('Attack', 'Strike', 'Cast', 'Hit', 'Fidget', 'Standing'):      # seen from above: where the knee points against where the foot points
        P_, R_ = G.c[c + '|p'], G.c[c + '|R']
        for s in 'LR':
            H, K_, A_ = (P_[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); u = A_ - H; u /= np.linalg.norm(u, axis=1)[:, None]; k = K_ - H; k = k - (k * u).sum(1)[:, None] * u; ft = (R_[:, ix[f'B_{s}_Foot']] @ G.B[ix[f'B_{s}_Foot']].T) @ [0, -1., 0]; d = np.degrees(np.arctan2(k[:, 0], -k[:, 1]) - np.arctan2(ft[:, 0], -ft[:, 1])); d = (d + 180) % 360 - 180; kn += f' {s} {d.min():.0f}..{d.max():.0f}'
            if np.ptp(d) > 6 or np.abs(d).max() > 20: out.setdefault('knee off the foot, degrees', []).append((float(np.abs(d).max()), int(np.abs(d).argmax()), s, 20))
        kn = ' | knee against foot, degrees' + kn
    Rm = G.c[c + '|R']; q = {}; st = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1)))
    for s in 'LR':
        r0 = G.B[ix[f'B_{s}_Forearm']].T @ G.B[ix[f'B_{s}_Hand']]; rel = Rm[:, ix[f'B_{s}_Forearm']].transpose(0, 2, 1) @ Rm[:, ix[f'B_{s}_Hand']]; bx = np.degrees(np.arccos(np.clip(rel[:, 0, 0], -1, 1))); side = np.degrees(np.arcsin(np.clip(np.einsum('fa,fa->f', Rm[:, ix[f'B_{s}_Hand']][:, :, 1], Rm[:, ix[f'B_{s}_Forearm']][:, :, 0]), -1, 1))); a, b = st(rel), st(Rm[:, ix[f'B_{s}_Hand']]); q[s] = f'wrist {s} bend {bx.max():.0f} sideways {np.abs(side).max():.0f} turn/frame {a.max():.0f} (f{a.argmax()}) in space {b.max():.0f} (f{b.argmax()})'
    text = [f'== {c} ({n} frames) {q["L"]} | {q["R"]}' + (f' | feet slide mm {slide[0]:.1f} {slide[1]:.1f}, staff foot {sl:.1f}' if c in ('Standing', 'Hit', 'Fidget') else '') + kn]
    for k, v in out.items(): w = max(v); text.append(f'   {k}: {len(v)} frames, worst {w[0]:.0f} (limit {w[3]}) at f{w[1]} {w[2]}, frames {v[0][1]}..{v[-1][1]}')
    return '\n'.join(text), len(out)
if __name__ == '__main__':
    bad = 0
    with multiprocessing.get_context('fork').Pool(5) as pool:
        for t, k in pool.imap(one, [c for c in sys.argv[1:] or G.names if c != 'Dead']): print(t, flush=True); bad += k
    print('GATE', f'{bad} over their limits' if bad else 'clean'); sys.exit(bool(bad))
