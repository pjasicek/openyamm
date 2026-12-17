"""Head-fix lane: tier A's new hair and ears (hf_hair.py + hf_ears.py, laid out by hf_uv.py) as a part npz for
scripts/attach_parts.py (outer surface only: the hair is a closed solid, the ears are Meshy's two-sided ear surfaces).

Run with the lod_repair venv (pymeshlab):
    lod_repair_claude/venv/bin/python hf_hair_part.py <hairears_w npz> <uv_hair npz> <body glb> <out npz>
        [--lods 0.5,0.25,0.12] [--head-y 1.42] [--blend 0.06] [--crease 60]
1. LOD0: the laid-out mesh as it is (triangle order of hairears_w.npz).
2. LOD1-3: texture-preserving quadric decimation of LOD0 (wedge UVs, through an OBJ), to the given shares of LOD0.
3. Normals per corner: the faces round the corner's position within --crease degrees of the corner's face (the hair's
   rim edges and the hairline stay crisp, the crown smooth); vertices split by position, UV and normal.
4. Skin: above --head-y the head alone; below, the inverse-distance blend of the 8 nearest body vertices' weights over
   the head, neck, spine2 and clavicles (the curtain rests on the collar and the back), smoothed; 4 influences.
   Rim triangles (kind 2) take the outer surface UVs and, at LOD0, its normals (see below).
   (as work/heads/hair/build_cap.py step 7)"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pymeshlab as ml
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('mesh')
ap.add_argument('uv')
ap.add_argument('glb')
ap.add_argument('out')
ap.add_argument('--name', default='hair_a')
ap.add_argument('--lods', default='0.5,0.25,0.12')
ap.add_argument('--head-y', type=float, default=1.42)
ap.add_argument('--blend', type=float, default=0.06)
ap.add_argument('--crease', type=float, default=60.0)
args = ap.parse_args()


def parts(n, T):
    a = coo_matrix((np.ones(len(T) * 3), (np.r_[T[:, 0], T[:, 1], T[:, 2]], np.r_[T[:, 1], T[:, 2], T[:, 0]])),
                   shape=(n, n))
    return connected_components(a, directed=False)[1]


# skin envelope (as build_cap.py): the body's LOD0 primitive 0 without the quiver/bow pieces
g = Glb(Path(args.glb))
mdl = Model(g)
names = [n.get('name') for n in g.json['nodes']]
pr = mdl.primitives[0]
BP, BT, BJ, BW = pr['positions'].astype(float), pr['triangles'], pr['joints'], pr['weights']
jn = [names[j] for j in mdl.joints]
NJ = len(jn)
key = np.round(BP / 1e-5).astype(np.int64)
_, bw = np.unique(key, axis=0, return_inverse=True)
bw = bw.reshape(-1)
blab = parts(bw.max() + 1, bw[BT])[bw]


def wsum(joint_names):
    ids = [i for i, n in enumerate(jn) if n in joint_names]
    return np.where(np.isin(BJ, ids), BW, 0).sum(1)


w_sp, w_bow = wsum({'B_Spine2'}), wsum({'Bow', 'StringNock'})
env = np.ones(len(BP), bool)
for c in np.unique(blab):
    v = blab == c
    if (v.sum() < 400 and w_sp[v].mean() > 0.5) or w_bow[v].mean() > 0.5:
        env[v] = False
EW = np.zeros((len(BP), NJ))
for k in range(4):
    np.add.at(EW, (np.arange(len(BP)), BJ[:, k]), BW[:, k])
allowed = np.zeros(NJ)
for n in ('B_Head', 'B_Neck', 'B_Spine2', 'B_L_Clavicle', 'B_R_Clavicle'):
    allowed[jn.index(n)] = 1
head = np.zeros(NJ)
head[jn.index('B_Head')] = 1
E, EWe = BP[env], EW[env] * allowed
etree = cKDTree(E)

z = np.load(args.mesh)
P0, T0 = z['P'].astype(float), z['T'].astype(np.int64)
u = np.load(args.uv)
assert np.array_equal(u['tri'], T0), 'layout not made on this mesh'
wedge0 = u['uv'].reshape(-1, 2).astype(float)   # glTF v down
# the rim (kind 2: the strip closing the solid along every open edge, e.g. the 0.6 mm step at the front hairline) has
# its own charts, which Meshy painted dark (a black line along the hairline): every rim corner takes the UV of an
# outer-surface corner (kind 0 crown, 3 curtain) at the same vertex, or at the nearest outer vertex for the rim's inner
# side, so the rim shows the hair colour of the edge it closes
kind = z['kind']
outer_tri = np.isin(kind, (0, 3))
ov_uv = {}
for ti in np.flatnonzero(outer_tri):
    for c in range(3):
        ov_uv.setdefault(int(T0[ti, c]), wedge0[3 * ti + c])
ov = np.array(sorted(ov_uv))
otree = cKDTree(P0[ov])
rim = np.flatnonzero(kind == 2)
moved = 0
for ti in rim:
    for c in range(3):
        v = int(T0[ti, c])
        if v not in ov_uv:
            v = int(ov[otree.query(P0[v])[1]])
            moved += 1
        wedge0[3 * ti + c] = ov_uv[v]
print(f'rim: {len(rim)} triangles take the outer surface UVs ({moved} inner-side corners from the nearest outer vertex)')

obj0 = Path(args.out).with_suffix('.lod0_uv.obj')
png0 = Path(args.out).with_suffix('.dummy.png')
from PIL import Image  # noqa: E402
Image.new('RGB', (1, 1), (200, 160, 100)).save(png0)
obj0.with_suffix('.mtl').write_text(f'newmtl hair\nKd 1 1 1\nmap_Kd {png0.name}\n')
with open(obj0, 'w') as f:
    f.write(f'mtllib {obj0.with_suffix(".mtl").name}\nusemtl hair\n')
    f.writelines(f'v {p[0]:.7f} {p[1]:.7f} {p[2]:.7f}\n' for p in P0)
    f.writelines(f'vt {w[0]:.7f} {1 - w[1]:.7f}\n' for w in wedge0)     # OBJ v up
    f.writelines(f'f {t[0] + 1}/{3 * i + 1} {t[1] + 1}/{3 * i + 2} {t[2] + 1}/{3 * i + 3}\n' for i, t in enumerate(T0))
lods = [(P0, T0, wedge0)]
for share in [float(x) for x in args.lods.split(',')]:
    target = int(len(T0) * share)
    for keep_open in (True, False):
        ms = ml.MeshSet()
        ms.load_new_mesh(str(obj0))
        ms.meshing_merge_close_vertices(threshold=ml.PercentageValue(0.0001))
        ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=target, qualitythr=0.5,
                                                                 extratcoordw=1.0, preserveboundary=keep_open,
                                                                 boundaryweight=2.0, preservenormal=True,
                                                                 planarquadric=True)
        m = ms.current_mesh()
        if m.face_number() <= 1.15 * target:
            break
    Pk, Tk, Wk = m.vertex_matrix().astype(float), m.face_matrix().astype(np.int64), m.wedge_tex_coord_matrix()
    keep = np.unique(Tk)
    remap = -np.ones(len(Pk), np.int64)
    remap[keep] = np.arange(len(keep))
    Wk = Wk.astype(float).copy()
    Wk[:, 1] = 1 - Wk[:, 1]                                          # back to glTF v down
    lods.append((Pk[keep], remap[Tk], Wk))
    print(f'LOD{len(lods) - 1}', len(Tk), 'triangles (target', target, ')')


def corner_normals(P, T, crease):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    fa = np.linalg.norm(fn, axis=1, keepdims=True)
    fu = fn / np.maximum(fa, 1e-15)
    cos = np.cos(np.radians(crease))
    by_v = [[] for _ in range(len(P))]
    for ti, t in enumerate(T):
        for v in t:
            by_v[v].append(ti)
    CN = np.zeros((len(T), 3, 3))
    for ti, t in enumerate(T):
        for k, v in enumerate(t):
            fs = np.array(by_v[v])
            ok = fs[(fu[fs] @ fu[ti]) >= cos]
            n = fn[ok].sum(0)
            CN[ti, k] = n / max(np.linalg.norm(n), 1e-15)
    return CN


def split(Pw, Tw, wedge, CN):
    corner_v = Tw.reshape(-1)
    cn = CN.reshape(-1, 3)
    key = np.c_[corner_v, np.round(wedge * 1e6).astype(np.int64), np.round(cn * 1e3).astype(np.int64)]
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    return Pw[corner_v[first]], cn[first], wedge[first], inv.reshape(-1, 3), corner_v[first]


def skin(Pw, Tw):
    d, i = etree.query(Pw, k=8)
    w = 1.0 / np.maximum(d, 1e-4) ** 2
    W = (EWe[i] * w[..., None]).sum(1)
    bad = W.sum(1) < 1e-9
    W[bad] = head
    W /= W.sum(1, keepdims=True)
    t = np.clip((args.head_y - Pw[:, 1]) / args.blend, 0, 1)[:, None]
    t = t * t * (3 - 2 * t)
    W = (1 - t) * head + t * W
    n = len(Pw)
    A = coo_matrix((np.ones(len(Tw) * 6), (np.r_[Tw[:, 0], Tw[:, 1], Tw[:, 2], Tw[:, 1], Tw[:, 2], Tw[:, 0]],
                                            np.r_[Tw[:, 1], Tw[:, 2], Tw[:, 0], Tw[:, 0], Tw[:, 1], Tw[:, 2]])),
                   shape=(n, n)).tocsr()
    A.data[:] = 1.0
    deg = np.asarray(A.sum(1)).reshape(-1, 1)
    for _ in range(6):
        W = 0.5 * W + 0.5 * (A @ W) / np.maximum(deg, 1)
    top = np.argsort(-W, 1)[:, :4]
    tw = np.take_along_axis(W, top, 1)
    tw /= tw.sum(1, keepdims=True)
    return top.astype(np.uint16), tw.astype(np.float32)


outz = {'name': args.name, 'joint_names': np.array(jn)}
for li, (Pw, Tw, wedge) in enumerate(lods):
    CN = corner_normals(Pw, Tw, args.crease)
    if li == 0:
        # LOD0 rim corners shade as the outer surface they close (their own normals face down along the front
        # hairline and drew a dark line there): the outer surface's area-weighted vertex normal at the same or the
        # nearest outer vertex
        fn = np.cross(P0[T0[:, 1]] - P0[T0[:, 0]], P0[T0[:, 2]] - P0[T0[:, 0]])
        VN = np.zeros_like(P0)
        for c in range(3):
            np.add.at(VN, T0[outer_tri, c], fn[outer_tri])
        VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-15)
        for ti in rim:
            for c in range(3):
                v = int(T0[ti, c])
                if v not in ov_uv:
                    v = int(ov[otree.query(P0[v])[1]])
                CN[ti, c] = VN[v]
    pos, nrm, uvs, tri, wid = split(Pw, Tw, wedge, CN)
    J, W = skin(Pw, Tw)
    outz[f'lod{li}_outer_positions'] = pos.astype(np.float32)
    outz[f'lod{li}_outer_normals'] = nrm.astype(np.float32)
    outz[f'lod{li}_outer_uv'] = uvs.astype(np.float32)
    outz[f'lod{li}_outer_joints'] = J[wid]
    outz[f'lod{li}_outer_weights'] = W[wid]
    outz[f'lod{li}_outer_triangles'] = tri.astype(np.uint32)
    for k, shape, dt in (('positions', (0, 3), np.float32), ('normals', (0, 3), np.float32), ('uv', (0, 2), np.float32),
                         ('joints', (0, 4), np.uint16), ('weights', (0, 4), np.float32),
                         ('triangles', (0, 3), np.uint32)):
        outz[f'lod{li}_inner_{k}'] = np.zeros(shape, dt)
    hw = W[:, 0] * (J[:, 0] == jn.index('B_Head'))
    print(f'LOD{li}: {len(pos)} vertices, {len(tri)} triangles, head-only vertices {int((hw > 0.999).sum())} of '
          f'{len(Pw)}')
np.savez(args.out, **outz)
print('WROTE', args.out)
