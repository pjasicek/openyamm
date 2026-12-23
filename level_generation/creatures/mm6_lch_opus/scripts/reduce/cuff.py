#!/usr/bin/env python3
"""cuff.py <glb> [part prefix ...] : per far level and part: triangles, mean baked colour over the faces, share of faces whose normal looks inwards (against the nearest outer face of LOD0), mean angle between vertex normals and that face."""
import io, sys; from pathlib import Path; sys.argv, names = sys.argv[:2], tuple(sys.argv[2:] or ('Cuff', 'Boot', 'Sole', 'Plug.boot')); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from contextlib import redirect_stdout
with redirect_stdout(io.StringIO()): from glbio import *; hide = shell.inner()
from PIL import Image
Fs = shell.F[~hide]; Ps = shell.PN[~hide]; nrm = lambda T: (lambda n: n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12))(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); Ns, Cs = nrm(X[Fs]), X[Fs].mean(1)
def tex(m):
    v = d['bufferViews'][d['images'][d['textures'][d['materials'][m]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView']]; return np.asarray(Image.open(io.BytesIO(bytes(b[v.get('byteOffset', 0):][:v['byteLength']]))).convert('RGB')).astype(float)
B = np.random.default_rng(1).dirichlet([1, 1, 1], 60)
for L in ('', '_LOD2', '_LOD3'):
    for p in M['Lich' + L]['primitives'][:1]:
        A = p['attributes']; pos, uv, nv = acc(A['POSITION']).astype(float), acc(A['TEXCOORD_0']).astype(float), acc(A['NORMAL']).astype(float); F = acc(p['indices']).reshape(-1, 3).astype(int); I = tex(p['material']); T = pos[F]; n = nrm(T); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
        nm = shell.PN[tree_c.query(T.mean(1))[1]] if L == '' and (tree_c := cKDTree(shell.CEN)) else parts(pos, F)
        for x in names:
            k = np.flatnonzero([q.startswith(x) for q in nm])
            if not len(k): continue
            q = np.einsum('bk,fkc->fbc', B, uv[F[k]]) % 1; c = I[(q[..., 1] * I.shape[0]).astype(int).clip(0, I.shape[0] - 1), (q[..., 0] * I.shape[1]).astype(int).clip(0, I.shape[1] - 1)] @ [.299, .587, .114]; face = c.mean(1); j = np.char.startswith(Ps.astype(str), x); t = cKDTree(Cs[j]); near = Ns[j][t.query(T[k].mean(1))[1]]; inw = (n[k] * near).sum(1) < 0; ang = np.degrees(np.arccos(np.clip((nv[F[k]] * n[k][:, None]).sum(2), -1, 1)))
            s = lambda m: f'{int(m.sum()):4d} tris {ar[k][m].sum() * 1e4:6.0f} cm2 colour {np.average(face[m], weights=ar[k][m]) if m.any() else 0:5.1f} darkest quarter {np.percentile(face[m], 25) if m.any() else 0:5.1f} normal off {ang[m].mean() if m.any() else 0:4.0f}'
            print(f'{L or "LOD0":6s} {x:10s} outward {s(~inw)} | inward {s(inw)}')
