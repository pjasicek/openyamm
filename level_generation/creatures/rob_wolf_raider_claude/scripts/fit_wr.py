"""Fit the wolf of the Meshy wolf raider to the MM9 WOLF.abc bind pose (from mm9_wolf_claude/scripts/fit_quad.py).

Args: <mm9 source rig blend> <clean blend with 'WolfRaider' + int 'piece'/'group'> <out blend> <report json>

1. Global similarity (scale, rotation, translation) solved on the WOLF only (body + teeth/eyes/studs): uniform scale
   from the bounding-box height, centred in x/y, paws on the floor, refined by symmetric nearest-point ICP. The same
   4x4 is applied to EVERY vertex: wolf, tack and rider.
2. Head: translation-only ICP of the wolf head onto the MM9 head vertices, blended into the neck (wolf body only).
3. Legs and tail: each MM9 chain fitted by linear blend skinning as fit_quad.py (wolf body only).
4. Wolf small pieces (teeth, eyes, studs) and tack (saddle blanket, saddle horn) follow the fit displacement of their
   nearest wolf-body vertex, per vertex (as fit_quad.py's small pieces). The rider keeps the global transform only.
Per-vertex attributes on 'Body': 'piece' (Meshy piece), 'group' (0 body, 1 wolf small, 2 tack, 3 rider), 'part'
(0 wolf body, 2 anchored piece, 3 rider: rig_wr.py) and 'chain' (-1 core, k = chain index).
"""
import heapq
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

SRC, CLEAN, OUT, REP = W.args()[:4]
NB = 40
CHAINS = {
    'leg_fl': ['Bone11', 'Bone12', 'Bone13', 'Bone19'],   # +X = the wolf's left
    'leg_fr': ['Bone16', 'Bone17', 'Bone18', 'Bone05'],
    'leg_hl': ['Bone01', 'Bone02', 'Bone03', 'Bone09'],
    'leg_hr': ['Bone06', 'Bone07', 'Bone08', 'Bone42'],
    'tail': ['Bone34', 'Bone21', 'Bone22', 'Bone23', 'Bone24'],
}
LEG_TOP = 0.1
POSE_SIGMA = 0.12
HEAD_BONES = ['Bone27', 'Bone28', 'Bone30', 'Bone37', 'Bone39']

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
arm = bpy.data.objects['MM9_Rig']
J = {b.name: Vector(b.head_local) for b in arm.data.bones}   # the source rig's transforms are applied: identity
mm9_p, mm9_l = [], []
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for v in o.data.vertices:
        g = max(v.groups, key=lambda g: g.weight)
        mm9_p.append(o.matrix_world @ v.co)
        mm9_l.append(o.vertex_groups[g.group].name)
A = np.array([tuple(p) for p in mm9_p])
lab = np.array(mm9_l)


def kdt(P):
    k = KDTree(len(P))
    for i, p in enumerate(P):
        k.insert(Vector(p), i)
    k.balance()
    return k


with bpy.data.libraries.load(CLEAN, link=False) as (src_data, dst_data):
    dst_data.objects = ['WolfRaider']
src = dst_data.objects[0]
sme = src.data
piece_src = np.zeros(len(sme.vertices), np.int32)
sme.attributes['piece'].data.foreach_get('value', piece_src)
group_src = np.zeros(len(sme.vertices), np.int32)
sme.attributes['group'].data.foreach_get('value', group_src)
bm = bmesh.new()
bm.from_mesh(sme)
bm.transform(src.matrix_world)
bm.verts.ensure_lookup_table()
bpy.data.objects.remove(src)
B = np.array([tuple(v.co) for v in bm.verts])
group = group_src.copy()
wolf = group <= 1                      # body + teeth/eyes/studs: what the MM9 wolf mesh covers
Bw = B[wolf]
s = (A[:, 2].max() - A[:, 2].min()) / (Bw[:, 2].max() - Bw[:, 2].min())
t = np.array([(A[:, 0].min() + A[:, 0].max()) / 2 - s * (Bw[:, 0].min() + Bw[:, 0].max()) / 2,
              (A[:, 1].min() + A[:, 1].max()) / 2 - s * (Bw[:, 1].min() + Bw[:, 1].max()) / 2,
              A[:, 2].min() - s * Bw[:, 2].min()])
s_init, t_init = s, t.copy()
kA = kdt(A)
rng = np.random.default_rng(0)
Bs = Bw[rng.choice(len(Bw), min(3000, len(Bw)), replace=False)]


def icp_similarity(Bs, Adst, kdst, s, t, iters=30, rotate=False, fixed_scale=False):
    R = np.eye(3)
    for _ in range(iters):
        X = s * Bs @ R.T + t
        kX = kdt(X)
        p, q = [], []
        for i, x in enumerate(X):
            p.append(Bs[i]); q.append(Adst[kdst.find(Vector(x))[1]])
        for a in Adst[::max(1, len(Adst) // 3000)]:
            p.append(Bs[kX.find(Vector(a))[1]]); q.append(a)
        p, q = np.array(p), np.array(q)
        mp, mq = p.mean(0), q.mean(0)
        P0, Q0 = p - mp, q - mq
        if rotate:
            U, S_, Vt = np.linalg.svd(Q0.T @ P0)
            D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
            R = U @ D @ Vt
        if not fixed_scale:
            s = float((Q0 * (P0 @ R.T)).sum() / (P0 * P0).sum())
        t = mq - s * (R @ mp)
    return s, R, t


s, R, t = icp_similarity(Bs, A, kA, s, t, rotate=True)
M = np.eye(4)
M[:3, :3] = s * R
M[:3, 3] = t
X = s * B @ R.T + t
for v, x in zip(bm.verts, X):
    v.co = Vector(x)
report = {'global_scale': s, 'global_rot_deg': math.degrees(math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))),
          'global_translate': t.tolist(), 'global_matrix_4x4': M.round(6).tolist(),
          'initial_scale_from_height': s_init,
          'note': 'X_fit = M @ X_meshy (Blender axes, Meshy glb after import, z shifted by comp_wr zmin), every piece'}
P_glob = X.copy()

# ---------------- parts: 0 wolf body (the largest wolf piece), 2 anchored (wolf small + tack), 3 rider
part = np.where(group == 0, 0, np.where(group == 3, 3, 2))
co = lambda i: bm.verts[i].co  # noqa: E731
main_ids = np.nonzero(part == 0)[0]
k_main = kdt(np.array([tuple(bm.verts[i].co) for i in main_ids]))
anchor = {int(i): int(main_ids[k_main.find(bm.verts[int(i)].co)[1]]) for i in np.nonzero(part == 2)[0]}
P_fit0 = np.array([tuple(v.co) for v in bm.verts])
nbr = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]


def labels():
    return np.array([lab[kA.find(v.co)[1]] if part[v.index] == 0 else '' for v in bm.verts])


def diffuse(w, iters):
    w = w.astype(float)
    for _ in range(iters):
        w = 0.5 * w + 0.5 * np.array([w[n].mean() if n else w[i] for i, n in enumerate(nbr)])
    return w


# ---------------- head ICP (wolf body only), blended into the neck
L = labels()
hw = diffuse(np.isin(L, HEAD_BONES) & (part == 0), 8)
hw[part != 0] = 0
hid = np.nonzero(hw > 0.5)[0]
Ah = A[np.isin(lab, HEAD_BONES)]
Hp = np.array([tuple(co(i)) for i in hid])
hs, hR, ht = icp_similarity(Hp, Ah, kdt(Ah), 1.0, np.zeros(3), iters=25, fixed_scale=True)
for i in range(len(bm.verts)):
    if hw[i] > 1e-3 and part[i] == 0:
        bm.verts[i].co = co(i) + Vector(hw[i] * ht)
report['head_icp_t'] = ht.tolist()
chain_of = np.full(len(bm.verts), -1, int)


def geodesic(src_ids, allowed):
    dist = {i: 0.0 for i in src_ids}
    pq = [(0.0, i) for i in src_ids]
    while pq:
        d, i = heapq.heappop(pq)
        if d > dist[i]:
            continue
        v = bm.verts[i]
        for e in v.link_edges:
            j = e.other_vert(v).index
            if j not in allowed:
                continue
            nd = d + e.calc_length()
            if nd < dist.get(j, 1e9):
                dist[j] = nd; heapq.heappush(pq, (nd, j))
    return dist


def chain_poly(names):
    pts = [J[n].copy() for n in names]
    tipv = A[lab == names[-1]]
    far = tipv[np.argmax(np.linalg.norm(tipv - np.array(pts[-1]), axis=1))]
    pts.append(Vector(far))
    return pts


def arc(pts):
    s_ = [0.0]
    for a, b in zip(pts, pts[1:]):
        s_.append(s_[-1] + (b - a).length)
    return s_


def at(pts, sl, x):
    if x <= 0:
        tng = (pts[1] - pts[0]).normalized()
        return pts[0] + tng * x, tng
    if x >= sl[-1]:
        tng = (pts[-1] - pts[-2]).normalized()
        return pts[-1] + tng * (x - sl[-1]), tng
    for i in range(len(pts) - 1):
        if x <= sl[i + 1]:
            h = sl[i + 1] - sl[i]
            a = (x - sl[i]) / h if h > 0 else 0
            return pts[i].lerp(pts[i + 1], a), (pts[i + 1] - pts[i]).normalized()


def fit_chain_lbs(ids, tip, target_pts, adjust_root=True):
    allowed = set(ids)
    gd = geodesic([tip], allowed)
    gmax = max(gd.values())
    bins = [[] for _ in range(NB)]
    for i, d in gd.items():
        bins[min(NB - 1, int(d / gmax * NB))].append(co(i))
    cl = [co(tip).copy()] + [sum(b, Vector()) / len(b) for b in bins if b]
    for _ in range(3):
        cl = [cl[0]] + [(cl[i - 1] + 2 * cl[i] + cl[i + 1]) / 4 for i in range(1, len(cl) - 1)] + [cl[-1]]
    kcut = min(range(len(cl)), key=lambda k: (cl[k] - target_pts[0]).length)
    mesh_pts = list(reversed(cl[:kcut + 1]))
    ms = arc(mesh_pts)
    a0, a1 = target_pts[0], target_pts[1]
    u0 = max(0.0, min(0.8, (mesh_pts[0] - a0).dot(a1 - a0) / max((a1 - a0).length_squared, 1e-12))) \
        if adjust_root else 0.0
    target_pts = [a0.lerp(a1, u0)] + list(target_pts[1:])
    ts = arc(target_pts)
    src_j = [at(mesh_pts, ms, x * ms[-1] / ts[-1])[0] for x in ts]
    src_j[0] = mesh_pts[0].copy(); src_j[-1] = mesh_pts[-1].copy()
    mats = []
    for k in range(len(ts) - 1):
        a0, a1 = src_j[k], src_j[k + 1]
        b0, b1 = target_pts[k], target_pts[k + 1]
        da, db = (a1 - a0), (b1 - b0)
        if da.length < 1e-6:
            mats.append(Matrix.Translation(b0 - a0)); continue
        rq = da.normalized().rotation_difference(db.normalized())
        if rq.angle > math.radians(50):
            rq = rq.__class__()
        r = rq.to_matrix().to_4x4()
        u = da.normalized()
        stv = min(1.2, max(0.85, db.length / da.length))
        S = Matrix.Identity(4)
        for i_ in range(3):
            for j_ in range(3):
                S[i_][j_] += (stv - 1) * u[i_] * u[j_]
        mats.append(Matrix.Translation(b0) @ r @ S @ Matrix.Translation(-a0))
    return {'tip': list(co(tip)), 'meshy_len': ms[-1], 'mm9_len': ts[-1], 'src_joints': src_j, 'target': target_pts,
            'mats': mats, 'segment_stretch': [round((target_pts[k + 1] - target_pts[k]).length /
                                                   max((src_j[k + 1] - src_j[k]).length, 1e-6), 2)
                                             for k in range(len(ts) - 1)]}


report['chains'] = {}
names = list(CHAINS)
SEG = []
for b in arm.data.bones:
    if b.parent is None:
        continue
    kids = [c.name for c in b.children]
    ends = [J[c] for c in kids]
    if not ends:
        vv = A[lab == b.name]
        if len(vv):
            ends = [Vector(vv[np.argmax(np.linalg.norm(vv - np.array(J[b.name]), axis=1))])]
    for e in ends:
        SEG.append((b.name, np.array(J[b.name]), np.array(e)))


def seg_labels(P):
    best = np.full(len(P), 1e9); out = np.empty(len(P), object)
    for name, a, b in SEG:
        ab = b - a
        u = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        d = np.linalg.norm(P - (a + u[:, None] * ab), axis=1)
        m = d < best
        best[m] = d[m]; out[m] = name
    return out


P_now = np.array([tuple(v.co) for v in bm.verts])
P_head = P_now.copy()
info = {}
for ci, n in enumerate(names):
    bones = CHAINS[n]
    tp = chain_poly(bones)
    region = np.isin(seg_labels(P_now), bones) & (part == 0)
    if n.startswith('leg'):
        region &= P_now[:, 2] < J[bones[0]].z + LEG_TOP
    if n == 'tail':
        region &= P_now[:, 1] > J[bones[0]].y + 0.02
    rid = np.nonzero(region)[0]
    tip = int(min(rid, key=lambda i: (co(int(i)) - tp[-1]).length))
    keep = set(geodesic([tip], set(int(i) for i in rid)))
    region = np.zeros(len(region), bool); region[list(keep)] = True
    grow = diffuse(region, 4) > 0.02
    ids = [int(i) for i in np.nonzero(grow & (part == 0))[0]]
    info[n] = fit_chain_lbs(ids, tip, tp, adjust_root=n.startswith('leg'))
    report['chains'][n] = {k: v for k, v in info[n].items() if k not in ('mats', 'src_joints', 'target')}
    report['chains'][n]['seg_rot_deg'] = [round(math.degrees(m_.to_quaternion().angle), 1) for m_ in
                                          [mm.to_3x3().normalized() for mm in info[n]['mats']]]
    report['chains'][n]['src_root'] = [round(x, 3) for x in info[n]['src_joints'][0]]
    report['chains'][n]['tgt_root'] = [round(x, 3) for x in info[n]['target'][0]]
chain_bone = {}
for n in info:
    for k, b in enumerate(CHAINS[n]):
        chain_bone[b] = (n, k)
SEG2 = [sg for sg in SEG if sg[0] not in chain_bone]
for n, inf in info.items():
    for k, b in enumerate(CHAINS[n]):
        SEG2.append((b, np.array(tuple(inf['src_joints'][k])), np.array(tuple(inf['src_joints'][k + 1]))))
bone_names = sorted(set(sg[0] for sg in SEG2))
bi = {b: i for i, b in enumerate(bone_names)}
Dist = np.full((len(bm.verts), len(bone_names)), 1e9)
for name, a, b in SEG2:
    ab = b - a
    u = np.clip(((P_now - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    d = np.linalg.norm(P_now - (a + u[:, None] * ab), axis=1)
    k = bi[name]
    Dist[:, k] = np.minimum(Dist[:, k], d)
lab2 = np.array(bone_names)[Dist.argmin(1)]
Wt = np.exp(-((Dist - Dist.min(1, keepdims=True)) / POSE_SIGMA) ** 2)
Wt /= Wt.sum(1, keepdims=True)
ea = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges])
deg = np.bincount(ea.ravel(), minlength=len(bm.verts)).astype(float)
for _ in range(4):
    S = np.zeros_like(Wt)
    np.add.at(S, ea[:, 0], Wt[ea[:, 1]]); np.add.at(S, ea[:, 1], Wt[ea[:, 0]])
    Wt = 0.5 * Wt + 0.5 * S / np.maximum(deg, 1)[:, None]
Ph = np.hstack([P_now, np.ones((len(P_now), 1))])
Pn = np.zeros_like(P_now)
for b, k in bi.items():
    w = Wt[:, k]
    if not (w > 0).any():
        continue
    if b in chain_bone:
        n, j = chain_bone[b]
        Mb = np.array(info[n]['mats'][j])
    else:
        Mb = np.eye(4)
    Pn += w[:, None] * (Ph @ Mb.T)[:, :3]
Pn /= Wt.sum(1)[:, None]
for i in np.nonzero(part == 0)[0]:
    bm.verts[int(i)].co = Vector(Pn[i])
    if lab2[i] in chain_bone:
        chain_of[i] = list(info).index(chain_bone[lab2[i]][0])
report['chain_names'] = names
for i, a in anchor.items():
    bm.verts[i].co = Vector(P_fit0[i] + (np.array(tuple(co(a))) - P_fit0[a]))

# ---------------- what the wolf-only posing did under the rider and the tack
P_end = np.array([tuple(v.co) for v in bm.verts])
disp = np.linalg.norm(P_end - P_glob, axis=1)
rider_ids = np.nonzero(part == 3)[0]
k_rider = kdt(P_glob[rider_ids])
near_rider = np.array([i for i in main_ids if k_rider.find(Vector(P_glob[i]))[2] < 0.05 * s])
report['body_under_rider'] = {'verts_within_5cm_meshy': int(len(near_rider)),
                              'fit_disp_mean': float(disp[near_rider].mean()) if len(near_rider) else 0.0,
                              'fit_disp_max': float(disp[near_rider].max()) if len(near_rider) else 0.0}
for gname, g in (('wolf_body', 0), ('wolf_small', 1), ('tack', 2), ('rider', 3)):
    ids = np.nonzero(group == g)[0]
    report.setdefault('fit_disp_by_group', {})[gname] = {'mean': float(disp[ids].mean()), 'max': float(disp[ids].max())}

me = bpy.data.meshes.new('Body')
layers = {}
for name in ('piece', 'group', 'part', 'chain'):
    lay = bm.verts.layers.int.get(name)
    layers[name] = lay if lay is not None else bm.verts.layers.int.new(name)
for v in bm.verts:
    v[layers['piece']] = int(piece_src[v.index]); v[layers['group']] = int(group[v.index])
    v[layers['part']] = int(part[v.index]); v[layers['chain']] = int(chain_of[v.index])
bm.to_mesh(me)
obj = bpy.data.objects.new('Body', me)
sc.collection.objects.link(obj)
for poly in me.polygons:
    poly.use_smooth = True
co_all = np.array([tuple(v.co) for v in me.vertices])
wolf_co = co_all[group <= 1]
d = np.array([kA.find(Vector(x))[2] for x in wolf_co])
report.update({'verts': len(me.vertices), 'tris': sum(len(poly.vertices) - 2 for poly in me.polygons),
               'wolf_dist_to_mm9_mean': float(d.mean()), 'wolf_dist_to_mm9_p90': float(np.percentile(d, 90)),
               'bbox_all': [co_all.min(0).round(4).tolist(), co_all.max(0).round(4).tolist()],
               'bbox_wolf': [wolf_co.min(0).round(4).tolist(), wolf_co.max(0).round(4).tolist()],
               'bbox_mm9_wolf': [A.min(0).round(4).tolist(), A.max(0).round(4).tolist()]})
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(report, open(REP, 'w'), indent=1, default=str)
print('FIT ' + json.dumps({k: v for k, v in report.items() if k != 'chains'}, default=str))
for n, c in report['chains'].items():
    print('CHAIN', n, json.dumps({k: c[k] for k in ('meshy_len', 'mm9_len', 'segment_stretch', 'seg_rot_deg',
                                                    'src_root', 'tgt_root')}, default=str))
# FIT_DUMP=<npz>: the positions after each fit step (global similarity, head ICP, chain posing, final) and the blend
# weights of the head and chain steps, for fold diagnostics (fixes_v2). FIT_NO_RENDER=1 skips the review renders.
if os.environ.get('FIT_DUMP'):
    np.savez(os.environ['FIT_DUMP'], P_glob=P_glob, P_head=P_head, P_pose=Pn, P_end=P_end, hw=hw, part=part,
             group=group, piece=piece_src, Wt=Wt, bone_names=np.array(bone_names), M=M,
             mats=np.array([np.array(info[chain_bone[b][0]]['mats'][chain_bone[b][1]]) if b in chain_bone
                            else np.eye(4) for b in bone_names]))
    print('FITDUMP', os.environ['FIT_DUMP'])
if not os.environ.get('FIT_NO_RENDER'):
    # review: the fitted mesh coloured by group with the MM9 wolf as wire (after the save: nothing of this is kept)
    W.setup_workbench()
    W.set_vertex_colours(obj, 'group_colour', np.array([W.GROUP_COLOURS[g] for g in group]))
    for o in bpy.data.objects:
        if o.type == 'MESH' and o is not obj:
            o.display_type = 'WIRE'
            o.show_in_front = True
    pts = np.vstack([co_all, A])
    for name, d, up in (('left', (1, 0, 0), (0, 0, 1)), ('right', (-1, 0, 0), (0, 0, 1)),
                        ('front', (0, -1, 0), (0, 0, 1)), ('top', (0, 0, 1), (0, -1, 0))):
        cam = W.ortho_camera(pts, d, up)
        W.render_to(W.p('review', f'fit_v1_{name}.png'), cam)
        W.remove_object(cam)
    print('RENDERED fit views')
