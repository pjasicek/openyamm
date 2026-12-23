"""vis.py: how open every LOD0 triangle is to the outside, over all clips -> work/vis.npz (cen = rest centroid, open = share of rays that leave, side = +1 outer / -1 lining of the
cloth). The reduced levels are built from the triangles one can see: hidden ones (inside of the belt, under the rings) gave them dark texture patches and stray skin."""
exec(open(__file__.replace('vis.py', 'helpers.py')).read()); g = np.load(P / 'work/rig.npz'); mc = np.load(P / 'work/mesh_clips.npz'); F, V = g['f'], g['v']
FR = dict(Standing=(0, 60), Walk=(0, 8, 16, 24), Run=(0, 6, 12, 18), Sprint=(0, 6, 12), Attack=(3, 7, 10, 13, 18, 24), Hit=(5, 10, 15), Fidget=(12, 24, 36), Death=(8, 14, 18, 22, 27, 36)); k = np.arange(48) + .5; ph = np.arccos(1 - 2 * k / 48); th = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); BC = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float); BC /= BC.sum(1)[:, None]
hit = np.zeros(len(F)); tot = np.zeros(len(F))
for c, fs in FR.items():
    for f in fs:
        X = mc[c][f].astype(float); tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); T = X[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = unit(n); S = np.einsum('kc,tcj->tkj', BC, T) + n[:, None] * 3e-4; dot = n @ D.T
        for i in range(len(F)):
            for d in np.flatnonzero(dot[i] > .12):
                v = Vector(D[d])
                for s in S[i]:
                    tot[i] += 1
                    if tr.ray_cast(Vector(s), v)[2] is None: hit[i] += 1
    print(c, flush=True)
PT = np.array([str(x) for x in g['parts']])[g['part']][F[:, 0]]; T = V[F]; n = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); C = T.mean(1); side = np.ones(len(F), int)
for part in ('Tunic', 'Skirt', 'Apron', 'Scarf'):
    i = np.flatnonzero(PT == part); tr = BVHTree.FromPolygons(V.tolist(), F[i].tolist())
    for a in i:                                            # a lining triangle: its own part lies close behind it, further from the trunk
        o = tr.ray_cast(Vector(C[a] - n[a] * 4e-4), Vector(-n[a]), .03); r = C[a] - np.array([0, .035, 0]) if part != 'Apron' else np.array([0, -1., 0])
        if o[2] is not None and n[a][:2] @ r[:2] < 0: side[a] = -1
op = hit / np.maximum(tot, 1); np.savez(P / 'work/vis.npz', cen=C, open=op, side=side)
for q in sorted({x.split('.')[0].split('_')[0].rstrip('0123456789') for x in PT}): m = np.array([x.split('.')[0].split('_')[0].rstrip('0123456789') == q for x in PT]); print(q, int(m.sum()), 'never seen', int((op[m] == 0).sum()), 'under 1 %', int((op[m] < .01).sum()), 'under 3 %', int((op[m] < .03).sum()), 'lining', int((side[m] < 0).sum()))
