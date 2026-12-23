"""slim_chest.py: the hidden skin of the trunk is sunk under the tunic so that it shows through in no frame of any clip and in no coarse LOD. From work/before_chest/ (after slim_back.py)
into work/rig.npz and work/geo_Body.npz. UVs, weights, topology and every skin vertex one can see stay."""
exec(open(__file__.replace('slim_chest.py', 'helpers.py')).read()); S0 = P / 'work/before_chest'; g = dict(np.load(S0 / 'rig.npz')); mc = np.load(S0 / 'mesh_clips.npz'); c = np.load(S0 / 'clips.npz'); F, V, W, pos = g['f'], g['v'].astype(float), g['w'], g['pos']; PT = np.array([str(x) for x in g['parts']])[g['part']]
T = F[PT[F[:, 0]] == 'Tunic']; sk = np.flatnonzero((PT == 'Skin') & (V[:, 2] > .93) & (V[:, 2] < 1.42)); n = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(n, F[:, k], fn) for k in range(3)]
key, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); s = np.zeros((len(key), 3)); np.add.at(s, inv, n * (PT == 'Skin')[:, None]); n = unit(s[inv])      # split vertices move together
def under(X, N_):
    """distance from each trunk vertex outwards to the tunic (m); nan where no cloth lies over it; negative where it is already outside"""
    tr = BVHTree.FromPolygons(X.tolist(), T.tolist()); o = np.full(len(sk), np.nan)
    for i, v in enumerate(sk):
        a = tr.ray_cast(Vector(X[v] - N_[i] * .03), Vector(N_[i]), .09)
        if a[2] is not None:
            last = a[3]
            for _ in range(5):
                a = tr.ray_cast(Vector(X[v] - N_[i] * .03 + N_[i] * (last + 1e-4)), Vector(N_[i]), .09 - last)
                if a[2] is None: break
                last += a[3] + 1e-4
            o[i] = last - .03
    return o
rest = under(V, n[sk]); cov = ~np.isnan(rest); print('trunk skin', len(sk), 'covered', cov.sum(), 'gap at rest mm', np.percentile(rest[cov] * 1000, (0, 10, 50, 90)).round(1))
ring = {}; [ring.setdefault(inv[a], set()).update(inv[t]) for t in F[PT[F[:, 0]] == 'Skin'] for a in t]; edge = {inv[v] for v, q in zip(sk, cov) if not q}; lv = {k: 0 for k in edge}; fr = edge                # rings from the visible skin
for d in range(1, 4): fr = {b for a in fr for b in ring.get(a, ()) if b not in lv}; lv.update({k: d for k in fr})
need = np.zeros(len(sk)); where = {}
for k in ('Standing', 'Walk', 'Run', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    M = mc[k]; R = c[k + '|R']; w0 = 0
    for f in range(0, len(M), 12 if k == 'Standing' else 2 if len(M) > 24 else 1) if k != 'Death' else [*range(0, 36, 2), 36]:
        N_ = unit(np.einsum('vj,jab,vb->va', W[sk], R[f], n[sk])); u = under(M[f].astype(float), N_); q = np.where(np.isnan(u) | ~cov, 0, np.maximum(0, .004 - u)); need = np.maximum(need, q); w0 = max(w0, int((q > .004).sum()))
    where[k] = w0
print('vertices outside the tunic, worst frame', where, 'deepest mm', (need.max() * 1000).round(1))
free = np.array([lv.get(inv[v], 4) for v in sk]); d = np.where(cov, np.maximum(need, np.clip(.014 - rest, 0, .014)), 0); d = np.minimum(d, .034) * np.where(free == 0, 0, np.where(free == 1, .6, 1.)); full = np.zeros(len(key)); np.maximum.at(full, inv[sk], d)
for _ in range(2): full = np.array([max(full[a], .5 * np.mean([full[b] for b in ring[a]])) if a in ring and lv.get(a, 4) > 0 and full[a] > 0 else full[a] for a in range(len(full))])
mv = np.zeros_like(V); mv[sk] = -n[sk] * full[inv[sk]][:, None]; print('moved', int((full > 5e-4).sum()), 'most mm', (full.max() * 1000).round(1)); g['v'] = (V + mv).astype(g['v'].dtype)
q = dict(np.load(S0 / 'geo_Body.npz')); kd = KDTree(len(V)); [kd.insert(x, i) for i, x in enumerate(V)]; kd.balance(); m = np.array([(lambda r: (mv[r[1]], r[2]))(kd.find(x)) if PT[0] is not None else 0 for x in q['v']], dtype=object); dist = np.array([x[1] for x in m]); skin = np.array([str(x) == 'Skin' for x in g['parts']])[q['part']]; q['v'] = (q['v'] + np.array([x[0] for x in m]) * skin[:, None]).astype(q['v'].dtype); print('geo match mm', dist.max() * 1000)
for f, dct in (('rig.npz', g), ('geo_Body.npz', q)): np.savez(P / 'work/tmp' / f, **dct); (P / 'work/tmp' / f).replace(P / 'work' / f)
