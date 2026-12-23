"""far_rd.py <config.json> <source.glb> <level 2|3> <choice.json> <out.glb>: one far level of the dwarf from the triangles that rd.py chose (../../../mm7_m170_opus/scripts/reduce/). Texture as in far.py (its unwrap() and bake() are loaded from there: one set per level,
every texel reads its own part of LOD0), but the vertex normals are fitted to LOD0's shading first (least squares per part), then the normal map is made against them. All other levels stay byte for byte; the shadow of the level stays until build_shadow.py."""
import copy, json, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; SH = P.parent / 'mm7_m170_opus/scripts/reduce'; conf, src, level, choice, out = sys.argv[1:6]; level = int(level); lv = level - 2; size = (1024, 512)[lv]
sys.path.insert(0, str(SH)); import rd
from scipy.sparse import coo_matrix, identity
from scipy.sparse.linalg import spsolve
cfg = json.loads(Path(conf).read_text()); rig = rd.Rig(cfg, src); lad = np.load(P / 'work/reduce/rd/ladders.npz'); pick = json.loads(Path(choice).read_text())
text = (P / 'scripts/far.py').read_text(); text = text[:text.index('\nOUTD = ')]; sys.argv = ['far.py', src, out]; G = {'__file__': str(P / 'scripts/far.py'), '__name__': 'far'}; exec(compile(text, str(P / 'scripts/far.py'), 'exec'), G)
V, F, CN, W, FP, NM, PT, C, CF, L0, MESH, doc, binary, normalize = (G[k] for k in ('V', 'F', 'CN', 'W', 'FP', 'NM', 'PT', 'C', 'CF', 'L0', 'MESH', 'doc', 'binary', 'normalize')); from scipy.spatial import cKDTree
f, pid = [], []; Y = rig.X @ C      # the GLB's axes back to the model's
for x, n in pick.items():
    if not n: continue
    q = lad[f'{x}|{n}']; todo = np.ones(len(q), bool)
    for p, name in enumerate(NM):
        if rd.group_of(cfg, name) != x: continue
        v = np.flatnonzero(PT == p); d, i = cKDTree(V[v]).query(Y[q].reshape(-1, 3)); ok = (d.reshape(-1, 3) < 1e-4).all(1) & todo; f.append(v[i].reshape(-1, 3)[ok]); pid.append(np.full(int(ok.sum()), p)); todo &= ~ok
    assert not todo.any(), (x, todo.sum())
f, pid = np.vstack(f), np.concatenate(pid); X = V[f]; fn = normalize(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])); nrm = np.zeros((len(f), 3, 3))
for i, t in enumerate(f):      # LOD0's own soft normals at that point, only from faces that look the same way (far.py)
    for k, v in enumerate(t): c = np.array([CN[a, b] for a, b in CF[v]]).reshape(-1, 3); c = c[c @ fn[i] > .25]; m = c.sum(0) if len(c) else fn[i]; nrm[i, k] = m / np.linalg.norm(m)
rng = np.random.default_rng(1); keep = .05
def sample(t, n): w = np.linalg.norm(np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]), axis=1); k = rng.choice(len(t), n, p=w / w.sum()); r = np.sqrt(rng.random(n)); s = rng.random(n); c = np.c_[1 - r, r * (1 - s), r * s]; return k, c, np.einsum('nk,nkd->nd', c, V[t[k]]), normalize(np.cross(V[t[k, 1]] - V[t[k, 0]], V[t[k, 2]] - V[t[k, 0]]))
tot = [0, 0]
for p in np.unique(pid):
    own = np.flatnonzero(FP == p); m = np.flatnonzero(pid == p); key, slot = np.unique(np.c_[f[m].ravel(), np.round(nrm[m].reshape(-1, 3), 3)], axis=0, return_inverse=True); slot = slot.reshape(-1, 3); first = normalize(key[:, 1:]); k0, c0, x0, n0 = sample(F[own], min(40000, 25 * len(own))); k1, c1, x1, n1 = sample(f[m], min(150000, 120 * len(m) + 500)); d, j = cKDTree(np.c_[x1, .02 * n1]).query(np.c_[x0, .02 * n0]); ok = d < .04
    want = normalize(np.einsum('nk,nkd->nd', c0, CN[own[k0]]))[ok]; t, c = k1[j[ok]], c1[j[ok]]; n, K = len(t), len(key); M = coo_matrix((c.ravel(), (np.repeat(np.arange(n), 3), slot[t].ravel())), shape=(n, K)).tocsr(); A = (M.T @ M + keep * n / K * identity(K)).tocsc(); fit = normalize(np.c_[tuple(spsolve(A, M.T @ want[:, z] + keep * n / K * first[:, z]) for z in range(3))])
    err = lambda z: float(np.degrees(np.arccos(np.clip((normalize(M @ z) * want).sum(1), -1, 1))).mean()); a, b = err(first), err(fit); tot[0] += a * len(own); tot[1] += b * len(own); new = fit[slot]; bad = (new * fn[m][:, None]).sum(-1) < .1; new[bad] = nrm[m][bad]; nrm[m] = new
print(f'LOD{level}: {len(f)} triangles, shading error of the vertex normals {tot[0] / len(F):.1f} -> {tot[1] / len(F):.1f} deg')
uv = G['unwrap'](f, pid, size); tex = G['bake'](f, pid, uv, nrm, size); acc = G['acc']; from PIL import Image
W4 = np.argsort(-W, 1)[:, :4]; WV = np.take_along_axis(W, W4, 1).astype('f4'); WV[WV < .004] = 0; WV /= WV.sum(1)[:, None]; W4 = np.where(WV > 0, W4, 0)
key, inv = np.unique(np.c_[f.ravel(), np.round(nrm.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2), 6)], axis=0, return_inverse=True); vi = key[:, 0].astype(int); at = dict(POSITION=acc((V[vi] @ C.T).astype('f4'), 5126, 'VEC3', True), NORMAL=acc((normalize(key[:, 1:4]) @ C.T).astype('f4'), 5126, 'VEC3'), TEXCOORD_0=acc(key[:, 4:6].astype('f4'), 5126, 'VEC2'), JOINTS_0=acc(W4[vi].astype('u1'), 5121, 'VEC4'), WEIGHTS_0=acc(WV[vi], 5126, 'VEC4')); idx = acc(inv.reshape(-1).astype('<u2'), 5123, 'SCALAR')
D = P / 'work/reduce/tex'; D.mkdir(exist_ok=True); mesh = doc['meshes'][MESH[f'M190_LOD{level}']]; pr = mesh['primitives'][0]; assert len(mesh['primitives']) == 1; mats = [m['material'] for m in pr['extensions']['KHR_materials_variants']['mappings']]; now = G['material_maps'](doc['materials'][pr['material']])
for k, m in tex.items():      # the level's own images get new content; materials, names and tiers stay
    q = D / f'{Path(out).stem}_{k}.png'; Image.fromarray(m, 'RGBA' if k == 'mask' else 'RGB').save(q); b = q.read_bytes(); binary.extend(b'\0' * (-len(binary) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(binary), byteLength=len(b))); binary.extend(b); im = doc['images'][doc['textures'][now[k]]['source']]; assert im['name'] == f'm190_lod{level}_{k}', im['name']; im['bufferView'] = len(doc['bufferViews']) - 1
mesh['primitives'] = [dict(pr, attributes=at, indices=idx)]
G['write_glb'](Path(out), doc, bytearray(G['compact'](doc, bytes(binary)))); print('WROTE', out, Path(out).stat().st_size)
