"""layers.py <level|0> <lod folder|-> [<lod folder> ...]: the wrap on a level, all frames of all clips: how deep the under layer stands in front of the outer one, and a leg in front of the cloth. Every corner of a level is a vertex of LOD0,
so the triangle lists (qem.py) over work/lod0.glb are the drawn mesh. Needs rays.so (rays.c). 10 samples a triangle of LOD1 to LOD3 (they are larger), a small one of LOD0 4."""
import ctypes, os, sys; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; A = sys.argv[1:]; sys.argv[1:] = ['none']; sys.path[:0] = [str(H.parent)]
from glblib import Glb; import cloth as CLO
UC = CLO.UC; NMS = [f'B_Skirt{"ABCDEFGHIJKL"[c]}{k + 1}' for c in range(CLO.C) for k in range(CLO.NP - 1)]; g = Glb(P / 'work/lod0.glb'); jn = [g.d['nodes'][j]['name'] for j in g.d['skins'][0]['joints']]; col = np.full(len(jn), -1)
for i, n in enumerate(jn):
    if n in NMS: col[i] = NMS.index(n) // (CLO.NP - 1)
pr = next(m for m in g.d['meshes'] if m['name'] == 'PeasantF3')['primitives']; X, N, J, W, F, off = [], [], [], [], [], [0]
for p in pr: a = p['attributes']; X.append(g.acc(a['POSITION'])); N.append(g.acc(a['NORMAL'])); J.append(g.acc(a['JOINTS_0']).astype(int)); w = g.acc(a['WEIGHTS_0']).astype(float); W.append(w / w.sum(1, keepdims=True)); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + off[-1]); off.append(off[-1] + len(X[-1]))
X, N, J, W, F0 = map(np.concatenate, (X, N, J, W, F)); nB = len(F[0]); gz = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in gz['parts']]); lab = np.concatenate([PN[np.load(P / f'work/frozen/geo_{q}.npz')['part']] for q in ('Body', 'Head')]).astype(str); lin = np.concatenate([np.load(P / f'work/frozen/geo_{q}.npz')['lin'] for q in ('Body', 'Head')]).astype(bool); fam = np.array([n.split('.')[0] for n in lab]); assert len(lab) == len(F0)
cw = np.where(col[J] >= 0, W, 0); s = cw.sum(1); U = (cw * UC[np.maximum(col[J], 0)]).sum(1) / np.maximum(s, 1e-9)
# outward direction of the cloth: mean normal of the drawn outside within 5 cm on the same layer; an edge has none of its own
of = (fam == 'Skirt') & ~lin & (lab != 'Skirt.edge'); fc = X[F0[of]].mean(1); fn = np.cross(X[F0[of]][:, 1] - X[F0[of]][:, 0], X[F0[of]][:, 2] - X[F0[of]][:, 0]); fu = U[F0[of]].mean(1); sv = np.unique(F0[fam == 'Skirt'])
for v in sv: w = np.exp(-((X[v] - fc) ** 2).sum(1) / .025 ** 2) * (np.abs(fu - U[v]) < .9); n_ = w @ fn; N[v] = n_ / max(np.linalg.norm(n_), 1e-12)
L = ctypes.CDLL(str(P / 'work/tmp/rays.so')).rays
def ray(o, d, tri, lim):
    o, d, tri = (np.ascontiguousarray(a, dtype=np.float64) for a in (o, d, tri)); n = len(o); t, k, uv = np.empty(n), np.empty(n, np.int32), np.empty((n, 2)); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); L(q(o), q(d), n, q(tri), len(tri), ctypes.c_double(lim), 1, q(t), q(k), q(uv)); return t
BC = {0: np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (1 / 3, 1 / 3, 1 / 3)])}; BF = np.array([(i / 6, j / 6, (6 - i - j) / 6) for i in range(7) for j in range(7 - i)]); lv = int(A[0]); bc = BC[0] if lv == 0 else BF
poses = [(an['name'], f, g.pose(g.frame(an['name'], f / 30))[0]) for an in g.d['animations'] if an['name'] != 'Dead' for f in range(int(round(g.end(an['name']) * 30)) + 1)]
for D in A[1:]:
    if lv: q = np.load(Path(D) / f'LOD{lv}.npz'); T = q[q.files[0]]; F = T[:, 1:4] + np.array(off)[T[:, 0]][:, None]; src = T[:, 4] + nB * (T[:, 0] == 1)
    else: F, src = F0, np.arange(len(F0))
    fa, li = fam[src], lin[src]; sk = fa == 'Skirt'; u = U[F].mean(1); low = X[F][:, :, 1].max(1) < .93; out = F[sk & (u < 1.4) & low]; inn = F[sk & ~li & (u > 5.75) & low]; leg = F[fa == 'Leg']; cl = F[sk & ~li]
    r = {}; XD = X.copy(); fu_ = Path(D) / f'LOD{lv}_under.npz'
    if fu_.exists(): XD[:len(np.load(fu_)['d'])] += np.load(fu_)['d']
    def smp(f): return np.repeat(f, len(bc), 0), np.tile(bc, (len(f), 1))
    II, IB = smp(inn); SI, SB = smp(cl)
    for c, f, S in poses:
        M = np.einsum('vk,vkab->vab', W, S[J][:, :, :3]); V = np.einsum('vab,vb->va', M[:, :, :3], XD) + M[:, :, 3]; G = np.einsum('vab,vb->va', M[:, :, :3], N)
        def go(I, B, tri, sg, lim): x = (V[I] * B[..., None]).sum(1); n = (G[I] * B[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); t = ray(x, sg * n, V[tri], lim); return 1000 * max(t.max(), 0), 100 * (t > .002).mean()
        a, b = go(II, IB, out, -1, .025 if c == 'Death' else .06), go(SI, SB, leg, 1, .085); r.setdefault(c, []).append((*a, *b, f))
    print(f'LOD{lv} {D}: skirt {len(cl)} tris, under layer {len(inn)}, over {len(out)}')
    for c, v in r.items(): v = np.array(v); i, j = v[:, 0].argmax(), v[:, 2].argmax(); print(f'   {c:9s} layers crossed: worst {v[i, 0]:5.1f} mm (frame {int(v[i, 4])}), samples over 2 mm {v[:, 1].mean():5.2f} %  | leg before the cloth: worst {v[j, 2]:5.1f} mm (frame {int(v[j, 4])}), samples {v[:, 3].mean():5.2f} %')
