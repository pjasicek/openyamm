"""Step 7a: tuck.py -> work/tuck.npy: small shifts (sleeve at most 14, arm 24 mm, positions only, the UVs stay) that keep the sleeve under the shoulder plate and the arm under the sleeve in the poses
of the clips. Solved in the posed body and taken back through each vertex's own bone blend. Run with lod_repair_claude/venv/bin/python."""
import sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'lod_repair_claude/scripts')); from transfer_textures import closest_on_triangles, normalize
g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, F, W = g['v'].astype(float), g['f'], g['w'].astype(float); NM = [str(x) for x in g['parts']]; PT = g['part']; FP = PT[F[:, 0]]; T = np.zeros_like(V)
POSE = [('Standing', 0), ('Standing', 40), ('Walk2', 5), ('Walk2', 16), ('Running', 2), ('Running', 10), ('Attack', 4), ('Attack', 8), ('Attack', 14), ('Attack', 20), ('Attack', 30), ('Hit', 6), ('Fidget', 30)]
def bones(k, f): f = min(f, len(c[k + '|R']) - 1); R = c[k + '|R'][f] @ g['R'].transpose(0, 2, 1); return R, c[k + '|p'][f] - np.einsum('jab,jb->ja', R, g['pos'])
B = [bones(*x) for x in POSE]; blend = lambda i, v: (np.einsum('vj,jab->vab', W[v], B[i][0]), W[v] @ B[i][1])
def outer(n):
    o = np.flatnonzero(FP == NM.index(n)); v0 = np.flatnonzero(PT == NM.index(n))[0]; return o[(F[o] - v0).max(1) < 16 * 6]             # rows 0 to 5: the seen side
def tuck(vs, cover, gap, reach, name, lap=.012, lim=.014):
    X0 = V[vs]; near = cKDTree(X0).query(X0, k=8)[1]; vc = np.unique(F[cover]); ix = np.searchsorted(vc, F[cover]); base = T[vs].copy(); worst = []
    for it in range(14):
        D = np.zeros((len(vs), 3)); n_ = np.zeros(len(vs)); worst = []
        for i in range(len(POSE)):
            A, t = blend(i, vs); Y = np.einsum('vab,vb->va', A, V[vs] + T[vs]) + t; Ac, tc = blend(i, vc); Z = np.einsum('vab,vb->va', Ac, V[vc] + T[vc]) + tc; q = Z[ix]; nr = normalize(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])); j = cKDTree(q.mean(1)).query(Y, k=12)[1]; d, b = closest_on_triangles(Y, q[j, 0], q[j, 1], q[j, 2]); h = d.argmin(1); k = np.arange(len(Y)); j, b = j[k, h], b[k, h]; x = (b[:, :, None] * q[j]).sum(1); s = ((Y - x) * nr[j]).sum(1); side = np.linalg.norm(Y - x - s[:, None] * nr[j], axis=1); bad = (s > -gap) & (s < reach) & (side < lap)
            worst.append(int((bad & (s > 0)).sum())); m = -(s + gap)[:, None] * nr[j] * bad[:, None]; e = np.linalg.solve(A, m[:, :, None])[:, :, 0]; big = np.linalg.norm(e, axis=1) > np.linalg.norm(D, axis=1); D[big] = e[big]
        if it == 0: print(name, 'outside before', worst)
        T[vs] += .6 * D; T[vs] = .6 * T[vs] + .4 * T[vs][near].mean(1); l = np.linalg.norm(T[vs], axis=1); T[vs] *= np.minimum(1, lim / np.maximum(l, 1e-9))[:, None]
    print(name, 'outside after ', worst, 'moved', int((l > .001).sum()), 'of', len(vs), 'max mm', round(float(l.max()) * 1000, 1))
M = np.flatnonzero(PT == NM.index('Mail'))
def sleeve(s): o = np.flatnonzero(FP == NM.index('Mail')); q = V[F[o]]; f = normalize(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])); J = [str(x) for x in g['names']]; sh, el = g['pos'][J.index(f'B_{s}_UpperArm')], g['pos'][J.index(f'B_{s}_Forearm')]; ax = normalize(el - sh); m = q.mean(1); r = m - sh - np.outer((m - sh) @ ax, ax); return o[(m[:, 0] * (1 if s == 'L' else -1) > .15) & ((r * f).sum(1) > 0)]
for s, sg in (('L', 1), ('R', -1)):
    tuck(M[V[M][:, 0] * sg > .12], outer('Pauldron.' + s), .003, .030, 'sleeve under plate ' + s); tuck(np.flatnonzero(PT == NM.index('Arm.' + s)), sleeve(s), .007, .034, 'arm under sleeve ' + s, .004, .024)
r = np.flatnonzero(PT == NM.index('Helm_rim'))[:20]; T[r, 2] -= .024 * np.clip((.03 - V[r, 1]) / .08, 0, 1)      # the rim's hidden inner edge goes down into the forehead: from below one saw the sky between them
# the mouth was an open slit, through which one saw the sky behind the head: the lower lip's inner edge rises behind the upper lip's edge
sk = F[FP == NM.index('Skin')]; U, inv = np.unique(V.round(6), axis=0, return_inverse=True); inv = inv.ravel(); e = np.sort(np.concatenate([inv[sk][:, [0, 1]], inv[sk][:, [1, 2]], inv[sk][:, [2, 0]]]), 1); e, n = np.unique(e, axis=0, return_counts=True); op = np.unique(e[n == 1]); op = op[(np.abs(U[op, 0]) < .0265) & (U[op, 1] < -.1) & (U[op, 2] > 1.0905) & (U[op, 2] < 1.0990)]
yu = np.interp(np.abs(U[op, 0]), (0, .0076, .0118, .0157, .0209, .0231), (-.1189, -.1185, -.117, -.1159, -.1131, -.1110)); up = op[(U[op, 1] < yu + .0009) & (U[op, 2] > 1.0975)]; lo = np.setdiff1d(op, up); up = up[np.argsort(U[up, 0])]
for i in lo:
    goal = np.array([U[i, 0], np.interp(U[i, 0], U[up, 0], U[up, 1]) + .0012, np.interp(U[i, 0], U[up, 0], U[up, 2]) + .0022]); T[inv == i] = goal - U[i]
print('mouth: upper', len(up), 'lower', len(lo), 'max mm', round(1000 * max(np.linalg.norm(T[inv == i], axis=1).max() for i in lo), 1), 'head weight alike', bool(np.ptp(W[np.isin(inv, op)].argmax(1)) == 0))
np.save(P / 'work/tuck.npy', T)
