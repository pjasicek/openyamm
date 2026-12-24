"""Real-mesh tests on every frame of every clip (no Blender): gate.py [clip ...]. Hands, sleeves with their black lining, cuirass, robe, shoes, cord, hair, neck, floor; wrist bend and
one-frame turns; shoulder stretch; planted feet. Depths in mm with the worst frame. Exit 1 if anything is over its limit."""
import sys; import numpy as np; import fast; from pose import Fig
G = Fig(); V, W, F, ix = G.V, G.W, G.F, G.ix; b = lambda a: np.array([p.split('.')[0] for p in a]); fb, vb = b(G.fp), b(G.vp); vL = np.char.endswith(G.vp.astype(str), '.L'); fL = np.char.endswith(G.fp.astype(str), '.L'); fm = np.array([str(x) for x in G.g['mats']])[G.g['mat']]; bad = 0
RIM = ('RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'); arm = {s: W[:, [ix[x] for x in G.N if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'Sleeve{s}'))]].sum(1) for s in 'LR'}
def border(f): u = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel()[f]; e = np.sort(np.concatenate([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); return np.isin(u, np.unique(q[c == 1])).any(1)
PL = F[np.isin(fb, ('Cuirass', *RIM))]; plO = border(PL); SK = F[fb == 'Skirt']; skO = border(SK) & (V[SK][:, :, 2].min(1) > .9); HD = F[np.isin(fb, ('Skin', 'Hair'))]; hdO = border(HD)
FREE = {s: np.flatnonzero((vb == 'Sleeve') & (vL == (s == 'L')) & (arm[s] > .97)) for s in 'LR'}; HV = {s: np.flatnonzero((vb == 'Hand') & (vL == (s == 'L')) & (W[:, [ix[x] for x in G.N if x.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) > .6)) for s in 'LR'}; SE = {s: fast.edges(F[(fb == 'Sleeve') & (fL == (s == 'L'))]) for s in 'LR'}; e0 = {s: np.linalg.norm(V[SE[s][:, 0]] - V[SE[s][:, 1]], axis=1) for s in 'LR'}
SHO = np.flatnonzero(vb == 'Shoe'); CO = np.flatnonzero(np.isin(vb, ('CordL', 'CordR', 'SkullL', 'SkullR')) & (V[:, 2] < .93)); HA = np.flatnonzero((vb == 'Hair') & (V[:, 2] < 1.50)); plF = PL[(np.cross(V[PL[:, 1]] - V[PL[:, 0]], V[PL[:, 2]] - V[PL[:, 0]]) * (V[PL].mean(1) - [0, -.037, 1.25]))[:, :2].sum(1) > 0]; NK = np.flatnonzero((vb == 'Skin') & (V[:, 2] > 1.478)); sole = (vb == 'Shoe') & (V[:, 2] < .03)
TUBE = np.isin(fb[np.isin(fb, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'))], ('RimNeck', 'RimArm'))      # closed rolls 6 mm thick: nearest to an edge the sign is a guess, and nothing can be deeper in them than they are thick
NECK = np.flatnonzero(vb == 'RimNeck'); NFACE = np.isin(fb[np.isin(fb, ('Cuirass', 'RimArm', 'RimNeck', 'RimWaist1', 'RimWaist2'))], ('RimNeck',)); assert len(NECK) == 96      # 24 rings of 4 points
def deep(P, X, f, op, R=.05):
    d, h = fast.nearest(P, X, f, R); i = np.maximum(h, 0); m = (h >= 0) & NFACE[i % len(NFACE)] if f is PL else np.zeros(len(P), bool)
    if m.any(): d = d.copy(); a = X[NECK].reshape(-1, 4, 3); r = np.linalg.norm(a - a.mean(1, keepdims=True), axis=2).mean(); a = a.mean(1); e = np.roll(a, -1, 0) - a; q = P[m][:, None] - a; t = np.clip((q * e).sum(2) / (e * e).sum(1), 0, 1); d[m] = np.linalg.norm(q - e * t[..., None], axis=2).min(1) - r      # the neck roll: true distance to its centre line
    return np.where((h >= 0) & ~op[i] & ~((f is PL) & (TUBE[i % len(TUBE)] & (d < -.014))), -d, -1)
def one(c):
    out = {}
    def rep(k, f, mm, lim, w=''):
        if mm > lim: out.setdefault(k, []).append((float(mm), f, w, lim))
    n = G.n(c); far = {}; P0 = None; slide = [0., 0.]
    for f in range(n):
        X = G.mesh(c, f); p = G.turned(c, f)[1]
        for s, o in (('L', 'R'), ('R', 'L')):
            rep(f'hand {s} in the plate', f, deep(X[HV[s]], X, PL, plO).max() * 1000, 1); rep(f'hand {s} in the robe', f, deep(X[HV[s]], X, SK, skO).max() * 1000, 1); rep(f'hand {s} in head or hair', f, deep(X[HV[s]], X, HD, hdO).max() * 1000, 1)
            q = X[FREE[s]]; e = deep(q, X, PL, plO); rep(f'sleeve {s} in the plate', f, e.max() * 1000, 4, int((e > .004).sum())); rep(f'sleeve {s} in the robe', f, deep(q, X, SK, skO).max() * 1000, 4); rep(f'sleeve {s} in head or hair', f, deep(q, X, HD, hdO).max() * 1000, 4)
            E = SE[s]; l = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / np.maximum(e0[s], .010); up = V[E].mean(1)[:, 2] > 1.15; rep(f'sleeve {s} stretched, x100', f, l[up].max() * 100, 250)
        A = p[ix['B_Pelvis']]; Y = X[SHO]; ctr = X[(vb == 'Skirt') & (V[:, 2] < .30)].mean(0); Q = Y * 0; k = len(Y)
        for s in 'LR': m = vL[SHO] == (s == 'L'); a, z = p[ix[f'B_{s}_Calf']], p[ix[f'B_{s}_Foot']]; t = np.clip((Y[m] - a) @ (z - a) / ((z - a) @ (z - a)), 0, 1); Q[m] = a + t[:, None] * (z - a)
        fl = fast.pierce(np.vstack([Y, Q]), np.c_[np.arange(k), np.arange(k) + k], X, SK); d = np.abs(fast.nearest(Y[fl], X, SK, .25)[0]) if fl.any() else np.zeros(1); rep('shoe through the robe', f, d.max() * 1000, 3, int(fl.sum()))
        rep('cord or skull in the robe', f, deep(X[CO], X, SK, skO).max() * 1000, 5); rep('cord or skull in the plate', f, deep(X[CO], X, PL, plO).max() * 1000, 2)
        e = deep(X[HA], X, PL, plO); q = (X[HA] - p[ix['B_Spine']]) @ (G.turned(c, f)[0][ix['B_Spine']] @ G.B[ix['B_Spine']].T) + G.p0[ix['B_Spine']]; e[(np.hypot(q[:, 0], q[:, 1] + .025) < .085) & (q[:, 2] > 1.36)] = -1; rep('hair in the plate', f, e.max() * 1000, 8, int((e > .008).sum())); rep('chin or neck in the plate', f, deep(X[NK], X, PL, plO).max() * 1000, 1)
        for part, lim in (('Sleeve', 3), ('Skirt', 4), ('Hand', 3), ('Shoe', 3), ('Hair', 6), ('Cuirass', 3), ('SkullL', 4), ('SkullR', 4), ('Skin', 4)): rep('floor ' + part, f, -X[vb == part][:, 2].min() * 1000, lim)
        S_ = X[sole]; P0 = S_ if P0 is None else P0
        if c in ('Standing', 'Attack', 'Cast', 'Hit', 'Fidget'): slide = [max(slide[i], float(np.linalg.norm((S_ - P0)[m][:, :2].mean(0)) * 1000)) for i, m in enumerate((vL[sole], ~vL[sole]))]
    Rm = G.c[c + '|R']; q = {}
    for s in 'LR': rel = Rm[:, ix[f'B_{s}_Forearm']].transpose(0, 2, 1) @ Rm[:, ix[f'B_{s}_Hand']]; bx = np.degrees(np.arccos(np.clip(rel[:, 0, 0], -1, 1))); side = np.degrees(np.arcsin(np.clip(rel[:, 1, 0], -1, 1))); st = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1))).max() if len(M) > 1 else 0; q[s] = f'wrist {s} bend {bx.max():.0f} sideways {np.abs(side).max():.0f} turn/frame {st(rel):.0f} in space {st(Rm[:, ix[f"B_{s}_Hand"]]):.0f}'
    text = [(f'== {c} ({n} frames) {q["L"]} | {q["R"]}' + (f' | feet slide mm {slide[0]:.1f} {slide[1]:.1f}' if max(slide) or c == 'Standing' else ''))]
    for k, v in out.items(): w = max(v); text.append(f'   {k}: {len(v)} frames, worst {w[0]:.0f} (limit {w[3]}) at f{w[1]} {w[2]}, frames {v[0][1]}..{v[-1][1]}')
    return '\n'.join(text), len(out)
import multiprocessing
with multiprocessing.get_context('fork').Pool(5) as pool:
    for t, k in pool.imap(one, [c for c in sys.argv[1:] or G.names if c != 'Dead']): print(t, flush=True); bad += k
print('GATE', f'{bad} over their limits' if bad else 'clean'); sys.exit(bool(bad))
