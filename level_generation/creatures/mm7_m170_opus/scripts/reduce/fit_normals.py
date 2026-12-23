"""fit_normals.py <config.json> <before.glb> <new.glb> <out.glb> [level [keep]]: the reduced parts of LOD0 (level 0), or every part of a far level that lost triangles, get the vertex normals whose blend over the bigger triangles comes closest to the old surface's shading (least squares; "keep" = pull towards the vertex's old normal, default .05).
A vertex left from the bottom of a fold otherwise darkens the whole new triangle."""
import json, sys, numpy as np
from pathlib import Path
from scipy.sparse import coo_matrix, vstack, identity
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); from glb import Glb; import rd
conf, before, new, out = sys.argv[1:5]; level = int(sys.argv[5]) if len(sys.argv) > 5 else 0; keep = float(sys.argv[6]) if len(sys.argv) > 6 else .05; cfg = json.loads(Path(conf).read_text()); a, b = Glb(before), Glb(new); rig = rd.Rig(cfg, before); rng = np.random.default_rng(1)
node = lambda g: next(n for n in g.d['nodes'] if n.get('name') == cfg['node'] and 'mesh' in n); A = a.d['meshes'][node(a)['mesh']]['primitives']; top = b.d['meshes'][node(b)['mesh']]; B = (b.d['meshes'][top['extras']['openyamm_lods'][level - 1]] if level else top)['primitives']; raw = bytearray(Path(new).read_bytes()); start = raw.index(bytes(b.b[:64])) if len(b.b) else 0
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def sample(P, F, n):
    w = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); f = rng.choice(len(F), n, p=w / w.sum()); r = np.sqrt(rng.random(n)); s = rng.random(n); c = np.c_[1 - r, r * (1 - s), r * s]; return f, c, np.einsum('nk,nkd->nd', c, P[F[f]])
for k, (p, q) in enumerate(zip(A, B)):
    P0, N0, U0 = (a.acc(p['attributes'][s]).astype(float) for s in ('POSITION', 'NORMAL', 'TEXCOORD_0')); at = q['attributes']; P1, N1, U1 = (b.acc(at[s]).astype(float) for s in ('POSITION', 'NORMAL', 'TEXCOORD_0')); F1 = b.acc(q['indices']).reshape(-1, 3).astype(int); keepn = N1.copy()
    fn = lambda P, F: unit(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); lab = np.full(len(F1), '', object); best = np.full(len(F1), -9.); names = cfg['reduce0'] if not level else sorted(set(rig.L[rig.prim == k].tolist()))
    for x in names:      # the part of a triangle: all three corners are vertices of the part, and the part's normals there look the same way (a lining shares its places with the cloth)
        v = np.unique(rig.FO[(rig.L == x) & (rig.prim == k)])
        if not len(v): continue
        n = np.zeros((len(P1), 3)); d, i = cKDTree(P0[v]).query(P1); n = N0[v][i]; hit = (d[F1] < 2e-4).all(1); g = np.where(hit, np.einsum('fcd,fd->f', n[F1], fn(P1, F1)) / 3, -9); m = g > best; lab[m] = x; best[m] = g[m]
    print('triangles without a part', int((best < -1).sum()))
    for x in names:
        f0 = rig.FO[(rig.L == x) & (rig.prim == k)]; f1 = F1[lab == x]
        if not len(f0) or not len(f1) or len(f1) == len(f0): continue
        used = np.unique(f1); _, g = np.unique(np.round(np.c_[P1[used] * 1e4, N1[used] * 100]), axis=0, return_inverse=True); g = g.ravel(); slot = np.zeros(len(P1), int); slot[used] = g; shared = np.isin(used, np.unique(F1[lab != x])); m = g.max() + 1; first = np.zeros((m, 3)); first[g] = N1[used]
        s0, c0, x0 = sample(P0, f0, min(40000, 25 * len(f0))); s1, c1, x1 = sample(P1, f1, min(150000, 120 * len(f1) + 500)); W = .02; d, j = cKDTree(np.c_[x1, W * fn(P1, f1)[s1]]).query(np.c_[x0, W * fn(P0, f0)[s0]]); ok = d < .04
        want = unit(np.einsum('nk,nkd->nd', c0, N0[f0[s0]]))[ok]; t, c = s1[j[ok]], c1[j[ok]]; n = len(t); M = coo_matrix((c.ravel(), (np.repeat(np.arange(n), 3), slot[f1[t]].ravel())), shape=(n, m)).tocsr(); H = (M.T @ M + keep * n / m * identity(m)).tocsc(); fit = unit(np.c_[tuple(spsolve(H, M.T @ want[:, z] + keep * n / m * first[:, z]) for z in range(3))])
        err = lambda V: np.degrees(np.arccos(np.clip((unit(M @ V) * want).sum(1), -1, 1))); e0, e1 = err(first), err(fit); print(f'{x:8s} vertices {m:5d} shading error mean {e0.mean():5.1f} -> {e1.mean():5.1f} deg, p95 {np.percentile(e0, 95):5.1f} -> {np.percentile(e1, 95):5.1f}'); keepn[used[~shared]] = fit[g][~shared]
    ac = b.d['accessors'][at['NORMAL']]; v = b.d['bufferViews'][ac['bufferView']]; assert ac['componentType'] == 5126 and v.get('byteStride', 12) == 12; o = start + v.get('byteOffset', 0) + ac.get('byteOffset', 0); assert np.abs(np.frombuffer(raw, '<f4', len(N1) * 3, o).reshape(-1, 3) - N1).max() < 1e-6; raw[o:o + len(N1) * 12] = keepn.astype('<f4').tobytes()
Path(out).write_bytes(raw); print('wrote', out)
