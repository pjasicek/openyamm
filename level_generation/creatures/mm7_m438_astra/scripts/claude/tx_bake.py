"""tx_bake.py [set ...]: normals, material weights and occlusion from the detailed meshes, group by group (a part never catches its neighbour), at twice the final size.
work/f2/bake_<set>.npz: nrm (tangent, green up), mat (number), hit share printed, ao (cosine rays, 60 mm, on the detailed figure so that folds and cracks shade themselves)."""
from tx import *
H = np.load(F2 / 'hi.npz'); SK = np.load(F2 / 'skin_hi.npz')
def high(g):
    if g == 'Splinters': g = 'Stump splinters'
    if g in ('Skin', 'Hand'): return SK['v'] / 1000, SK['f'].astype(int), SK['mat'].astype(int)
    v, f, m = (H[f'{g}|{x}'] for x in 'vfm')
    if g == 'Trousers': v2, f2, m2 = (H[f'Threads|{x}'] for x in 'vfm'); f = np.vstack([f, f2 + len(v)]); v = np.vstack([v, v2]); m = np.r_[m, m2]
    return v, f.astype(int), m.astype(int)
def allhigh(club):
    ks = sorted({k.split('|')[0] for k in H.files}); C_ = ('ElbowSkin', 'LooseHand', 'Elbow', 'Elbow splinters'); V, F, o = [], [], 0
    for k in ks:
        if (k in C_) == club: V.append(H[k + '|v']); F.append(H[k + '|f'] + o); o += len(V[-1])
    if not club: V.append(SK['v'] / 1000); F.append(SK['f'] + o)
    return Tree(np.vstack(V), np.vstack(F))
def bake(name):
    size = dict(Body=4096, Head=2048, Club=2048)[name]; s = Sheet(name, size); nh = s.n.copy(); mt = np.full(len(s.i), 3); ph = s.p.copy(); print(name, len(s.i), 'texels, atlas', s.own.mean().round(4), flush=True)
    for g, (parts, e) in GROUPS.items():
        k = np.flatnonzero(np.isin(s.part, parts))
        if not len(k): continue
        v, f, m = high(g); T = Tree(v, f); d, i, _ = T.ray(s.p[k] + s.n[k] * e, -s.n[k], 2 * e); ok = i >= 0; i = np.where(ok, i, 0); q = s.p[k] + s.n[k] * e - s.n[k] * np.nan_to_num(d)[:, None]; tn = T.fn[i]; ok &= (tn * s.n[k]).sum(1) > .15; hit = ok.mean()
        if (~ok).any(): r = np.flatnonzero(~ok); d2, i2, q2, _, n2 = T.near(s.p[k[r]], .03); g2 = (i2 >= 0) & ((n2 * s.n[k[r]]).sum(1) > .1); i[r] = np.where(g2, i2, 0); q[r] = np.where(g2[:, None], q2, s.p[k[r]]); ok[r] = g2
        a, b, c = (v[f[i, j]] for j in range(3)); u1, u2, u3 = b - a, c - a, q - a; d00, d01, d11 = (u1 * u1).sum(1), (u1 * u2).sum(1), (u2 * u2).sum(1); d20, d21 = (u3 * u1).sum(1), (u3 * u2).sum(1); den = np.maximum(d00 * d11 - d01 * d01, 1e-24); w1 = (d11 * d20 - d01 * d21) / den; w2 = (d00 * d21 - d01 * d20) / den; w = np.clip(np.c_[1 - w1 - w2, w1, w2], 0, 1); w /= w.sum(1)[:, None]
        nn = unit((T.vn[f[i]] * w[:, :, None]).sum(1)); nh[k[ok]] = nn[ok]; ph[k[ok]] = q[ok]; mt[k] = m[f[i, w.argmax(1)]]; print(f'  {g:16s} {len(k):8d} texels, straight hit {hit:.3f}, found {ok.mean():.4f}', flush=True)
    mt[s.part == 'Teeth'] = 8; mt[s.part == 'Eye'] = 9; mt[s.lin] = 5; nh[s.lin] = s.n[s.lin]; T, B = s.frame(); nh = np.where(((nh * s.n).sum(1) < .05)[:, None], unit(nh + s.n * .6), nh); tan = np.c_[(nh * T).sum(1), (nh * B).sum(1), np.maximum((nh * s.n).sum(1), .05)]; tan = unit(tan)
    tr = allhigh(name == 'Club'); sel = np.arange(0, len(s.i), 5); rng = np.random.default_rng(438); o = ph[sel] + s.n[sel] * .0012; sh = np.zeros(len(sel)); K_ = 28
    for _ in range(K_): d, _i, _h = tr.ray(o, unit(nh[sel] + unit(rng.normal(size=o.shape))), .07); sh += np.nan_to_num(d / .07, nan=1) ** .6
    t = cKDTree(ph[sel]); dd, j = t.query(ph, k=4, workers=8); w = 1 / (dd + 2e-4); ao = ((sh / K_)[j] * w).sum(1) / w.sum(1); np.savez(F2 / f'bake_{name}.npz', nrm=tan.astype('f4'), mat=mt.astype('u1'), ao=ao.astype('f4')); print(name, 'AO mean', ao.mean().round(3), {MAT[a]: int(c) for a, c in zip(*np.unique(mt, return_counts=True))}, flush=True)
def hollow():
    """the open side: the rim of the oval wound is flesh, its ragged edge clotted (same value as the cut in assemble.py)"""
    import solids
    s = Sheet('Body', 4096); z = dict(np.load(F2 / 'bake_Body.npz')); k = np.flatnonzero((s.part == 'Torso') & ~s.lin & (s.p[:, 0] < -.035) & (s.p[:, 2] > 1.03) & (s.p[:, 2] < 1.36)); q = s.p[k] * 1000; T, _r = solids.polar(q); z_ = q[:, 2]; a = noise(q, 1 / 26, 640, 2); b = noise(q, 1 / 9, 641, 2); e = solids.oval(T, z_) + .13 * noise(solids.flank_xyz(T, z_, solids.smooth_flank(T, z_)), 1 / 23, 620, 2); m = z['mat']; w = 1.12 + .05 * a + .03 * b; old = SK['mat'][cKDTree(SK['v']).query(q, workers=8)[1]]; old = np.where(e < 1.4, 3, old); m[k] = np.where(e < w - .05 - .05 * np.clip(b, 0, 1), 0, np.where(e < w, 2, old)); z['mat'] = m; np.savez(F2 / 'bake_Body.npz', **z); print('open side: flesh texels', int((m[k] == 0).sum()), 'edge', int((m[k] == 2).sum()))
if __name__ == '__main__':
    if sys.argv[1:] == ['hollow']: hollow(); sys.exit()
    for n in sys.argv[1:] or ['Head', 'Club', 'Body']: bake(n)
    if 'Body' in (sys.argv[1:] or ['Body']): hollow()
