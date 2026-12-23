"""bow_lods.py <bow.glb> <out.glb> <recipe LOD1> <LOD2> <LOD3>: other far levels for the rigid bow, put together from pieces that exist: a recipe is limb,grip,rings and each is the level it is taken from (0-3; q = LOD0's limb by the texture-aware collapse qem.py as far as its
seams allow, every corner a vertex of LOD0; qN = to about N triangles; mN = that level 3 piece by meshlab's textured collapse to N triangles). LOD0, material and pictures stay. qem.py reads skinned models, so it gets a working copy with one unmoving joint."""
import copy, subprocess, sys, numpy as np; from pathlib import Path; from glblib import Glb
S = Path(__file__).resolve().parent; W = S.parents[1] / 'work/reduce/build/bow'; W.mkdir(parents=True, exist_ok=True); src, out, *n = sys.argv[1:]
g = Glb(src); w = Glb(src); d = w.d; p = d['meshes'][0]['primitives'][0]; X = w.acc(p['attributes']['POSITION']).astype(float); F = w.acc(p['indices']).reshape(-1, 3).astype(int); k = len(X)
d['meshes'] = [d['meshes'][0]]; d['meshes'][0].pop('extras', None); d['meshes'][0]['name'] = 'Bow'; p['attributes']['JOINTS_0'] = w.add(np.zeros((k, 4), 'u1'), 'VEC4', 5121); p['attributes']['WEIGHTS_0'] = w.add(np.tile(np.array([1, 0, 0, 0], 'f4'), (k, 1)), 'VEC4', 5126)
i = next(i for i, x in enumerate(d['nodes']) if x.get('mesh') == 0); d['nodes'].append(dict(name='J')); d['skins'] = [dict(joints=[len(d['nodes']) - 1], inverseBindMatrices=w.add(np.eye(4, dtype='f4').reshape(1, 16), 'MAT4', 5126))]; d['nodes'][i]['skin'] = 0; d['animations'] = []; w.write(W / 'skinned.glb')
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
AT = ('POSITION', 'NORMAL', 'TEXCOORD_0')
def pieces(V, F):
    u, inv = np.unique(np.round(V[0], 5), axis=0, return_inverse=True); G = inv.ravel()[F]; e = np.concatenate([G[:, [0, 1]], G[:, [1, 2]]]); lab = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(u),) * 2))[1][G[:, 0]]; o = np.empty(len(F), 'U4')
    for c in np.unique(lab): z = V[0][F[lab == c]][:, :, 2]; o[lab == c] = 'ring' if np.ptp(z) < .006 else 'grip' if abs(z).max() < .072 else 'limb'
    return o
def level(l): r = g.d['meshes'][l]['primitives'][0]; return [g.acc(r['attributes'][a]) for a in AT], g.acc(r['indices']).reshape(-1, 3).astype(int)
L = [level(l) for l in range(4)]; K = [pieces(*x) for x in L]
def limb(t):
    f = W / f'limb{t}.npz'; z = np.zeros(len(F), bool); np.savez(W / 'w.npz', w=np.ones(len(F)), drop=K[0] != 'limb', lock=z, free=z); subprocess.run([sys.executable, '-W', 'ignore', '-B', str(S / 'qem.py'), str(W / 'skinned.glb'), 'Bow', str(f), str(t), '--weights', str(W / 'w.npz')], check=True, stdout=subprocess.DEVNULL); return np.load(f)[f'tris_{t}'][:, 1:4]
def meshlab(V, f, t):
    import pymeshlab as ml; v, j = np.unique(f, return_inverse=True); s_ = ml.MeshSet(); s_.add_mesh(ml.Mesh(V[0][v].astype(float), j.reshape(-1, 3), v_normals_matrix=V[1][v].astype(float), v_tex_coords_matrix=V[2][v].astype(float))); s_.compute_texcoord_transfer_vertex_to_wedge(); s_.meshing_merge_close_vertices(threshold=ml.PureValue(1e-5)); s_.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=t, extratcoordw=1., preservenormal=True)
    m = s_.current_mesh(); f = m.face_matrix(); P = m.vertex_matrix()[f].reshape(-1, 3); uv = m.wedge_tex_coord_matrix(); from scipy.spatial import cKDTree; X0 = V[0]; return [P.astype('f4'), V[1][cKDTree(X0).query(P)[1]], uv.astype('f4')], np.arange(len(P)).reshape(-1, 3)
for l, rec in zip((1, 2, 3), n):
    A = [[], [], []]; I = []; o = 0
    for name, w_ in zip(('limb', 'grip', 'ring'), rec.split(',')):
        if w_[0] == 'q': V, f = L[0][0], limb(int(w_[1:] or 1))
        elif w_[0] == 'm': V, f = meshlab(L[3][0], L[3][1][K[3] == name], int(w_[1:]))
        elif w_ == '-': continue
        else: V, f = L[int(w_)][0], L[int(w_)][1][K[int(w_)] == name]
        v, j = np.unique(f, return_inverse=True); [A[i].append(V[i][v]) for i in range(3)]; I.append(j.reshape(-1, 3) + o); o += len(v); print(f'LOD{l} {name} from {w_}: {len(f)}')
    r = g.d['meshes'][l]['primitives'][0]; r['attributes'] = {a: g.add(np.concatenate(A[i]), 'VEC2' if i == 2 else 'VEC3', 5126, i == 0) for i, a in enumerate(AT)}; I = np.concatenate(I); r['indices'] = g.add(I.reshape(-1, 1), 'SCALAR', 5123); print(f'LOD{l}', len(I), 'triangles', o, 'vertices')
sys.path[:0] = [str(S.parents[2] / 'lod_repair_claude/scripts'), str(S.parents[4] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb; z = compact(g.d, g.B); write_glb(Path(out), g.d, bytes(z))
