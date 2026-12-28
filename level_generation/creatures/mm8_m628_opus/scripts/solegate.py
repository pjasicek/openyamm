"""Follows one sole point at a time with the travel of the rows added: solegate.py <glb> [Walk=1.36 Run=2.34]. For each foot and each stretch on the ground: way of the heel point while the toes come down, of the toe point from flat to toe-off, mm; the last frame against the first; a foot on the ground (any sole point under 6 mm) must hold one of the two. Fails over 10 mm."""
import sys, numpy as np, pygltflib
g = pygltflib.GLTF2().load(sys.argv[1]); b = g.binary_blob(); ST = dict(Walk=1.36, Run=2.34, **{}); ST.update({k: float(v) for k, v in (a.split('=') for a in sys.argv[2:])}); K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}; T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
def acc(i): a = g.accessors[i]; v = g.bufferViews[a.bufferView]; n = K[a.type]; t = np.dtype(T[a.componentType]); return np.ndarray((a.count, n), t, b, (v.byteOffset or 0) + (a.byteOffset or 0), (v.byteStride or t.itemsize * n, t.itemsize)).astype(float)
def mat(q): x, y, z, w = (q / np.linalg.norm(q, axis=1, keepdims=True)).T; return np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w), 2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w), 2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], 1).reshape(-1, 3, 3)
par = {c: i for i, n in enumerate(g.nodes) for c in (n.children or [])}; sk = g.skins[0]; IB = acc(sk.inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1); nm = [g.nodes[j].name for j in sk.joints]
P, J, W = (np.concatenate(x) for x in zip(*[(acc(p.attributes.POSITION), acc(p.attributes.JOINTS_0).astype(int), acc(p.attributes.WEIGHTS_0)) for p in g.meshes[0].primitives])); bad = 0
for an in g.animations:
    if an.name not in ST: continue
    ch = {(c.target.node, c.target.path): acc(an.samplers[c.sampler].output) for c in an.channels}; n = max(len(v) for v in ch.values()); M = {}
    def w(i):
        if i not in M:
            m = np.repeat(np.eye(4)[None], n, 0); q = ch.get((i, 'rotation'), np.array([g.nodes[i].rotation or [0, 0, 0, 1.]])); t = ch.get((i, 'translation'), np.array([g.nodes[i].translation or [0, 0, 0.]])); m[:, :3, :3] = mat(q); m[:, :3, 3] = t; M[i] = w(par[i]) @ m if i in par else m
        return M[i]
    A = np.stack([w(j) for j in sk.joints], 1) @ IB
    for s in 'LR':
        k = [nm.index(f'B_{s}_Foot'), nm.index(f'B_{s}_Toe0')]; m = np.nonzero((np.isin(J, k) * W).sum(1) > .98)[0]; X = np.einsum('vk,nvkab,vb->nva', W[m], A[:, J[m]][..., :3, :], np.c_[P[m], np.ones(len(m))]); r = P[m]; sole = r[:, 1] < .012; X, r = X[:, sole], r[sole]; ye = X[..., 1]; z = X[..., 2] + np.arange(n)[:, None] * ST[an.name] / (n - 1)
        toe = np.argsort(-(r[:, 2] - .01 * r[:, 1]))[len(r) // 8]; fl = ye.min(); heel = np.argmin(r[:, 2] + 4 * np.maximum(r[:, 1] - .006, 0)); on = ye.min(1) < fl + .006; out = []
        cyc = lambda i: np.r_[on[:-1], on[:-1]][i]; st = next((i for i in range(n - 1) if not on[i] and cyc(i + 1)), 0) + 1; seq = []; i = st
        while cyc(i) and len(seq) < n: seq.append(i); i += 1
        way = lambda pt, fr: [z[i % (n - 1), pt] + (i // (n - 1)) * ST[an.name] for i in fr]; hf = [i for i in seq if ye[i % (n - 1), heel] < fl + .006]; tf = [i for i in seq if ye[i % (n - 1), toe] < fl + .006]; a, c = (np.ptp(way(q, f)) * 1000 if len(f) > 1 else 0. for q, f in ((heel, hf), (toe, tf))); hold = all(i in hf or i in tf for i in seq); ok = max(a, c) < 10 and hold; bad += not ok
        print(f'{an.name:5s} {s}: ground f{seq[0]}..{seq[-1]} ({len(seq)}), heel point holds {len(hf)} frames, way {a:.1f} mm; toe point {len(tf)} frames, way {c:.1f} mm; carried by one of them {hold}; last against first frame {np.abs(X[-1] - X[0]).max() * 1000:.2f} mm', 'ok' if ok else 'OVER')
sys.exit(bad > 0)
