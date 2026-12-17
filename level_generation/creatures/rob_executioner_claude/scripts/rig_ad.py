"""Executioner copy: a shoulder piece across both sides (the collar) is weighted per vertex (see pt == 4).
Archdevil step 3 (V of rob_devil; replaces the devil's rig_dv.py + graft_hands.py): the devil's rig, weights and
five-finger hands carried onto the archdevil body (same figure, same fit).
1. Opens the devil's `hands_v1.blend` (MM9_Rig with the grafted finger bones, devil Body with its weights) and appends
   the archdevil's fitted Body (`fit_ad.blend`, same fit joints).
2. Hands: on each side the archdevil's own hand (body faces past a plane `CUT` metres before the wrist joint, across the
   forearm axis) is replaced by the devil's grafted MPFB hand piece (face attribute `hand`, with its weights and MHUV;
   its forearm stub sits inside the archdevil's cut opening, as graft_hands.py left it in the devil; no bridge).
3. Weights by closest point on the devil's skin (barycentric blend of its triangle's vertex weights), then per part:
   - horns (2), small head pieces (8): rigid Xhead;
   - pauldrons (4): one weight row per piece (its mean), only clavicle / upper arm / spine2 / neck shares, the upper
     arm share capped at `PAUL_ARM`;
   - belt and buckle (3): thigh shares moved to the pelvis;
   - tabard (6 front, 7 back): new cloth chains `Tabard_F1`-`F2` and `Tabard_B1`-`B2` under the pelvis, pelvis at
     the belt -> F1/B1 -> F2/B2 by height (`tabard_keys.py` moves them in every clip);
   - the belt with its tassets (11): per vertex, the thigh share moved to the pelvis on the belt and half of it below
     the tabard's top (8 cm blend); a pendant (12) takes the row of the tasset vertex nearest its top;
   - greaves (9): foot share moved to the calf;
   - body (1), chain rings (5, 10): per vertex.
   At most four influences. Face attribute `fpart` (0 skin, 8 rigid accessory) for finish_ad.py.
Args: <devil hands blend> <archdevil fit blend> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
DEV, FIT, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
CUT = 0.02
PAUL_ARM = 0.35
rep = {}
bpy.ops.wm.open_mainfile(filepath=DEV)
rig = bpy.data.objects['MM9_Rig']
dv = bpy.data.objects['Body']; dv.name = 'Devil'
with bpy.data.libraries.load(FIT) as (src, dst):
    dst.objects = ['Body']
ad = dst.objects[0]; bpy.context.scene.collection.objects.link(ad)
ad.parent = None; ad.matrix_world.identity()
B = 'Bip01 '
J = {b.name: np.array(rig.matrix_world @ b.head_local) for b in rig.data.bones}
bones = [b.name for b in rig.data.bones if b.use_deform]
bid = {b: i for i, b in enumerate(bones)}
assert np.allclose(np.array(dv.matrix_world), np.eye(4), atol=1e-6), 'devil body not at identity'


def face_int(me, name, default=0):
    v = np.full(len(me.polygons), default, int)
    if name in me.attributes: me.attributes[name].data.foreach_get('value', v)
    return v


# ---- devil source: weights per vertex, triangles
dme = dv.data
DPt = np.array([v.co[:] for v in dme.vertices])
DW = np.zeros((len(DPt), len(bones)))
dgn = {g.index: g.name for g in dv.vertex_groups}
for v in dme.vertices:
    for g in v.groups:
        nm = dgn[g.group]
        if nm in bid: DW[v.index, bid[nm]] += g.weight
DW /= np.maximum(DW.sum(1, keepdims=True), 1e-9)
dpart = face_int(dme, 'part', 1); dhand = face_int(dme, 'hand', 0)
rep['devil_attrs'] = [a.name for a in dme.attributes if not a.name.startswith('.')]
dskin_f = [p for p in dme.polygons if dpart[p.index] == 1 or dhand[p.index] == 1]
tris = []
for p in dskin_f:
    vs = list(p.vertices)
    for k in range(1, len(vs) - 1): tris.append((vs[0], vs[k], vs[k + 1]))
tris = np.array(tris)
bvh = BVHTree.FromPolygons([tuple(p) for p in DPt], [tuple(t) for t in tris])


def transfer(Q):
    out = np.zeros((len(Q), len(bones)))
    for i, q in enumerate(Q):
        loc, nrm, ti, dist = bvh.find_nearest(Vector(q))
        a, b, c = DPt[tris[ti]]
        v0, v1, v2 = b - a, c - a, np.array(loc) - a
        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1; d20, d21 = v2 @ v0, v2 @ v1
        den = max(d00 * d11 - d01 * d01, 1e-12)
        y = (d11 * d20 - d01 * d21) / den; z = (d00 * d21 - d01 * d20) / den; x = 1 - y - z
        bw = np.clip([x, y, z], 0, 1); bw /= bw.sum()
        out[i] = bw @ DW[tris[ti]]
    return out


# ---- hands: cut the archdevil, keep the devil's past the same plane, bridge
bpy.context.view_layer.objects.active = ad
ame = ad.data
apart = face_int(ame, 'part')
bm = bmesh.new(); bm.from_mesh(ame); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
pl = bm.faces.layers.int['part']
side_info = {}
# the devil's grafted MPFB hand pieces (face attribute hand == 1, with their forearm stub, conformed into the devil's
# cuff by graft_hands.py; not bridged there either): the archdevil's arm is cut OVERLAP metres past the stub's start,
# so the stub sits inside the archdevil's forearm opening
dbm = bmesh.new(); dbm.from_mesh(dme); dbm.faces.ensure_lookup_table()
OVERLAP = 0.012
for s in 'LR':
    h = J[B + f'{s} Hand']; a = h - J[B + f'{s} Forearm']; a /= np.linalg.norm(a)
    sg = 1 if s == 'L' else -1
    hf = [f for f in dbm.faces if dhand[f.index] == 1 and np.sign(f.calc_center_median()[0]) == sg]
    smin = min((np.array(v.co[:]) - h) @ a for f in hf for v in f.verts)
    cut = smin + OVERLAP
    side_info[s] = (h, a, hf)
    # only the hand and forearm end: the plane alone also reaches the shins in the A pose
    near = lambda f: np.linalg.norm(np.array(f.calc_center_median()[:]) - h) < 0.25
    dele = [f for f in bm.faces if f[pl] == 1 and near(f) and any((np.array(v.co[:]) - h) @ a > cut for v in f.verts)]
    rep[f'cut_ad_{s}'] = [len(dele), round(float(smin), 4)]
    bmesh.ops.delete(bm, geom=dele, context='FACES')
vmap = {}
hand_vsrc = {}
hl = bm.faces.layers.int.new('hand') if 'hand' not in bm.faces.layers.int else bm.faces.layers.int['hand']
nh = 0
for s in 'LR':
    for f in side_info[s][2]:
        vs = []
        for v in f.verts:
            if v.index not in vmap:
                nv = bm.verts.new(v.co); vmap[v.index] = nv; hand_vsrc[nv] = v.index
            vs.append(vmap[v.index])
        if len(set(vs)) < 3 or bm.faces.get(vs) is not None:
            rep['hand_dup_faces'] = rep.get('hand_dup_faces', 0) + 1; continue
        nf = bm.faces.new(vs); nf[pl] = 1; nf[hl] = 1; nf.smooth = True; nh += 1
dbm.free()
bm.verts.index_update(); bm.edges.index_update()
rep['hand_faces'] = nh
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.verts.index_update()
hand_src = {v.index: hand_vsrc[v] for v in bm.verts if v in hand_vsrc}
bm.to_mesh(ame); bm.free()
n = len(ame.vertices)
P = np.array([v.co[:] for v in ame.vertices])
fpt = face_int(ame, 'part'); fh = face_int(ame, 'hand')
vp = np.zeros(n, int)
for p in ame.polygons:
    for v in p.vertices: vp[v] = fpt[p.index]
# ---- weights
W = transfer(P)
for i, j in hand_src.items(): W[i] = DW[j]
hb = bid['Xhead']
W[np.isin(vp, (2, 8))] = 0; W[np.isin(vp, (2, 8)), hb] = 1
pel = bid[B + 'Pelvis']
thighs = [bid[B + 'L Thigh'], bid[B + 'R Thigh']]
m = vp == 3
W[np.ix_(m, [pel])] += W[np.ix_(m, thighs)].sum(1, keepdims=True); W[np.ix_(m, thighs)] = 0
for s in 'LR':
    m = (vp == 9) & (np.sign(P[:, 0]) == (1 if s == 'L' else -1))
    f, c = bid[B + f'{s} Foot'], bid[B + f'{s} Calf']
    W[m, c] += W[m, f]; W[m, f] = 0
    for t in [b for b in bones if b.startswith(B + f'{s} Toe')]:
        W[m, c] += W[m, bid[t]]; W[m, bid[t]] = 0
# pieces
nbr = [[] for _ in range(n)]
for e in ame.edges:
    a_, b_ = e.vertices; nbr[a_].append(b_); nbr[b_].append(a_)
comp = -np.ones(n, int); nc = 0
for i in range(n):
    if comp[i] >= 0: continue
    st = [i]; comp[i] = nc
    while st:
        x = st.pop()
        for y in nbr[x]:
            if comp[y] < 0: comp[y] = nc; st.append(y)
    nc += 1
allowed_p = [bid[x] for x in bid if x.endswith('Clavicle') or x.endswith('UpperArm') or x in (B + 'Spine2', B + 'Neck')]
tas_rows = []
for c in range(nc):
    ids = np.nonzero(comp == c)[0]; pt = vp[ids[0]]
    if pt == 4 and P[ids, 0].min() < -0.05 and P[ids, 0].max() > 0.05:
        # Executioner: one collar plate across both shoulders: per vertex, only the clavicle / upper arm / spine2 /
        # neck shares, the upper arm share capped at PAUL_ARM (a mean row would tie both arms to the whole plate)
        armi = [bid[x] for x in bid if x.endswith('UpperArm')]
        rest = [k for k in allowed_p if k not in armi]
        K = np.zeros_like(W[ids]); K[:, allowed_p] = W[np.ix_(ids, allowed_p)]
        K[K.sum(1) < 1e-6, bid[B + 'Spine2']] = 1
        K /= K.sum(1, keepdims=True)
        ash = K[:, armi].sum(1); over = ash > PAUL_ARM
        K[np.ix_(over, armi)] *= (PAUL_ARM / ash[over])[:, None]
        rs = K[np.ix_(over, rest)].sum(1); K[np.ix_(over, rest)] *= ((1 - PAUL_ARM) / np.maximum(rs, 1e-9))[:, None]
        W[ids] = K
        rep['collar_per_vertex'] = int(len(ids))
    elif pt == 4:
        row = W[ids].mean(0); keep = np.zeros_like(row); keep[allowed_p] = row[allowed_p]
        armi = [bid[x] for x in bid if x.endswith('UpperArm')]
        tot = keep.sum(); keep /= max(tot, 1e-9)
        arm_share = keep[armi].sum()
        if arm_share > PAUL_ARM:
            keep[armi] *= PAUL_ARM / arm_share
            rest = [k for k in allowed_p if k not in armi]
            keep[rest] *= (1 - PAUL_ARM) / max(keep[rest].sum(), 1e-9)
        W[ids] = keep
        rep.setdefault('pauldron_rows', []).append({bones[k]: round(float(keep[k]), 3) for k in np.nonzero(keep > 0.01)[0]})
    elif pt == 11:                         # the belt with its hip tassets (one Meshy piece)
        zt = P[vp == 6, 2].max() if (vp == 6).any() else P[ids, 2].max() - 0.08
        t_ = np.clip((zt - P[ids, 2]) / 0.08, 0, 1); keep = 0.5 * t_ * t_ * (3 - 2 * t_)
        for t in thighs:
            sh = W[ids, t] * (1 - keep); W[ids, pel] += sh; W[ids, t] -= sh
        tas_rows.append(ids)
tas_ids = np.concatenate(tas_rows) if tas_rows else np.zeros(0, int)
if len(tas_ids):
    kt = KDTree(len(tas_ids))
    for k, i in enumerate(tas_ids): kt.insert(Vector(P[i]), k)
    kt.balance()
for c in range(nc):
    ids = np.nonzero(comp == c)[0]
    if vp[ids[0]] != 12 or not len(tas_ids): continue
    top = ids[np.argmax(P[ids, 2])]                     # a pendant hangs from its top: the tasset row there
    W[ids] = W[tas_ids[kt.find(Vector(P[top]))[1]]]
# ---- tabard cloth chains
tab = {}
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT')
Mi = np.array(rig.matrix_world.inverted())
for pt, tag in ((6, 'F'), (7, 'B')):
    ids = np.nonzero(vp == pt)[0]
    if not len(ids): continue
    Q = P[ids]; z0, z1 = Q[:, 2].max(), Q[:, 2].min()
    zt = z0 - 0.03                                     # the belt holds the top 3 cm
    zm = 0.5 * (zt + z1)
    def at(z):
        band = Q[np.abs(Q[:, 2] - z) < 0.03]
        return np.array([0.0, float(np.median(band[:, 1])), z])
    pts = [at(zt), at(zm), at(z1)]
    prev = rig.data.edit_bones[B + 'Pelvis']
    for k in (1, 2):
        eb = rig.data.edit_bones.new(f'Tabard_{tag}{k}')
        eb.head = Vector((Mi @ np.r_[pts[k - 1], 1])[:3]); eb.tail = Vector((Mi @ np.r_[pts[k], 1])[:3])
        eb.roll = 0; eb.parent = prev; eb.use_connect = False; eb.use_deform = True
        prev = eb
    tab[tag] = (ids, zt, zm, z1)
    rep[f'tabard_{tag}'] = {'z_top': round(float(z0), 3), 'z_bottom': round(float(z1), 3), 'joints': [np.round(p, 3).tolist() for p in pts]}
bpy.ops.object.mode_set(mode='OBJECT')
for tag in tab:
    for k in (1, 2):
        nm = f'Tabard_{tag}{k}'; bones.append(nm); bid[nm] = len(bones) - 1
W = np.hstack([W, np.zeros((n, len(bones) - W.shape[1]))])
for tag, (ids, zt, zm, z1) in tab.items():
    z = P[ids, 2]
    t1 = np.clip((zt - z) / (zt - zm), 0, 1)               # 0 at the belt -> 1 at the middle
    t2 = np.clip((zm - z) / (zm - z1), 0, 1)               # 0 at the middle -> 1 at the hem
    s1 = t1 * t1 * (3 - 2 * t1); s2 = t2 * t2 * (3 - 2 * t2)
    W[ids] = 0
    W[ids, pel] = 1 - s1
    W[ids, bid[f'Tabard_{tag}1']] = s1 * (1 - s2)
    W[ids, bid[f'Tabard_{tag}2']] = s1 * s2
# ---- normalise, four influences, write
order = np.argsort(-W, axis=1)
for i in range(n):
    keep = order[i, :4]; row = np.zeros(W.shape[1]); row[keep] = W[i, keep]; row[row < 0.01] = 0
    W[i] = row / max(row.sum(), 1e-9)
rep['zero_weight'] = int((W.sum(1) < 0.5).sum())
ad.vertex_groups.clear()
for j, nm in enumerate(bones):
    ids = np.nonzero(W[:, j] > 0)[0]
    if not len(ids): continue
    g = ad.vertex_groups.new(name=nm)
    for i in ids: g.add([int(i)], float(W[i, j]), 'REPLACE')
fpart = np.where(np.isin(fpt, (2, 3, 4, 8, 11, 12)), 8, 0)
if 'fpart' in ame.attributes: ame.attributes.remove(ame.attributes['fpart'])
ame.attributes.new('fpart', 'INT', 'FACE').data.foreach_set('value', fpart)
for m_ in list(ad.modifiers): ad.modifiers.remove(m_)
ad.parent = rig
md = ad.modifiers.new('Armature', 'ARMATURE'); md.object = rig
bpy.data.objects.remove(dv, do_unlink=True)
ad.name = 'Body'; ad.data.name = 'Body'
rep['verts'] = n; rep['tris'] = int(sum(len(p.vertices) - 2 for p in ame.polygons))
rep['faces_by_part'] = {int(k): int((fpt == k).sum()) for k in np.unique(fpt)}
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('RIG ' + json.dumps({k: v for k, v in rep.items() if k not in ('pauldron_rows',)})[:1500])
print('PAULDRON', json.dumps(rep.get('pauldron_rows')))
