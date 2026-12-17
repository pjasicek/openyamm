"""Apply the wolf body repair (zip_wr.plan, work/diag_v2/zip_plan.npz) to the master and re-weight the wolf body with
rig_wr.py's rule. One Blender run: B.sh apply_zip_wr.py [<in blend> <out blend> <check glb>]

1. Opens the master (default work/rider_rig_v1.blend). Checks the weight rule first: rig_wr's rule recomputed on the
   unchanged mesh against the stored wolf weights (report 'rule_check_max_diff').
2. Replaces every wolf-body face (part 0) by the plan's polygons (kept faces + 329 zip triangles; fit ids mapped to
   the master by work/diag_v2/map_fit_to_rig.npz), moves the body to the plan's smoothed bind positions, deletes the
   body vertices left without a face.
3. Re-weights the wolf body (nearest MM9 vertex per chain, diffusion 10 with the jaw held, hinge 2, four influences,
   as rig_wr.py) on the new topology; wolf eyes and studs copy their nearest body vertex again; teeth, tack and rider
   keep their weights.
4. Saves the out blend (default work/rider_rig_v2.blend) and a check GLB (default export/check/rider_v2_check.glb).
Writes work/apply_zip_v2.json."""
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

A = W.args()
IN = A[0] if len(A) > 0 else W.p('work', 'rider_rig_v1.blend')
OUT = A[1] if len(A) > 1 else W.p('work', 'rider_rig_v2.blend')
GLB = A[2] if len(A) > 2 else W.p('export', 'check', 'rider_v2_check.glb')
D = W.p('work', 'diag_v2')
CHAINS = [['Bone11', 'Bone12', 'Bone13', 'Bone19'], ['Bone16', 'Bone17', 'Bone18', 'Bone05'],
          ['Bone01', 'Bone02', 'Bone03', 'Bone09'], ['Bone06', 'Bone07', 'Bone08', 'Bone42'],
          ['Bone34', 'Bone21', 'Bone22', 'Bone23', 'Bone24']]
FIXED = {'Bone28', 'Bone30'}
DIFFUSE, HINGE = 10, 2
REP = {'in': IN, 'out': OUT}

ZP = np.load(os.path.join(D, 'zip_plan.npz'))
MAP = np.load(os.path.join(D, 'map_fit_to_rig.npz'))['fit_to_rig']
LAB = np.load(os.path.join(D, 'mm9_labels.npz'))
mpos, mlab = LAB['mpos'], LAB['mlab'].astype(str)
KIND = {d['piece']: d['kind'] for d in json.load(open(W.p('work', 'groups_v1.json')))['pieces']}

bpy.ops.wm.open_mainfile(filepath=IN)
arm = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
WOLF_BONES = [b.name for b in arm.data.bones if not b.name.startswith('B_') and b.name != 'Sword']
bidx = {b: i for i, b in enumerate(WOLF_BONES)}
chain_bones = set(b for c in CHAINS for b in c[1:])


def mk_tree(ids):
    k = KDTree(len(ids))
    for j, i in enumerate(ids):
        k.insert(Vector(mpos[i]), j)
    k.balance()
    return k, ids


TREES = [mk_tree([i for i in range(len(mpos)) if mlab[i] in c]) for c in CHAINS]
CORE = mk_tree([i for i in range(len(mpos)) if mlab[i] not in chain_bones])


def iattr(me, name):
    a = np.zeros(len(me.vertices), np.int32)
    me.attributes[name].data.foreach_get('value', a)
    return a


def wolf_weights(me):
    """rig_wr.py's body rule on the mesh as it is now: (n, len(WOLF_BONES)) for part-0 vertices (other rows 0)."""
    n = len(me.vertices)
    part, chain = iattr(me, 'group'), iattr(me, 'chain')   # group 0 = wolf body (the grafted hands carry part 0)
    co = np.array([tuple(v.co) for v in me.vertices])
    Wm = np.zeros((n, len(WOLF_BONES)))
    body_v = part == 0
    for i in np.nonzero(body_v)[0]:
        k, ids = TREES[chain[i]] if 0 <= chain[i] < len(CHAINS) else CORE
        Wm[i, bidx[mlab[ids[k.find(Vector(co[i]))[1]]]]] = 1
    nbr = [[] for _ in range(n)]
    for e in me.edges:
        a, b = e.vertices
        nbr[a].append(b)
        nbr[b].append(a)
    fixed = body_v & (Wm[:, [bidx[b] for b in FIXED]].sum(1) > 0)

    def diffuse(Wm, iters, hold):
        for _ in range(iters):
            avg = np.array([Wm[nb].mean(0) if nb else Wm[i] for i, nb in enumerate(nbr)])
            new = 0.5 * Wm + 0.5 * avg
            keep = hold | ~body_v
            new[keep] = Wm[keep]
            Wm = new
        return Wm

    Wm = diffuse(Wm, DIFFUSE, fixed)
    Wm = diffuse(Wm, HINGE, np.zeros(n, bool))
    order = np.argsort(-Wm, axis=1)
    for i in np.nonzero(body_v)[0]:
        keep = order[i, :4]
        row = np.zeros(len(WOLF_BONES))
        row[keep] = Wm[i, keep]
        row[row < 0.02] = 0
        Wm[i] = row / row.sum()
    return Wm, body_v, co


def stored_wolf_weights(ob):
    n = len(ob.data.vertices)
    Wm = np.zeros((n, len(WOLF_BONES)))
    names = {g.index: g.name for g in ob.vertex_groups}
    for v in ob.data.vertices:
        for g in v.groups:
            nm = names[g.group]
            if nm in bidx:
                Wm[v.index, bidx[nm]] = g.weight
    return Wm


me = body.data
W0, bv0, _ = wolf_weights(me)
S0 = stored_wolf_weights(body)
REP['rule_check_max_diff'] = float(np.abs(W0[bv0] - S0[bv0]).max())
REP['rule_check_p99_diff'] = float(np.percentile(np.abs(W0[bv0] - S0[bv0]).max(1), 99))
part0 = iattr(me, 'part')
group0 = iattr(me, 'group')
REP['part0_equals_group0'] = bool(((part0 == 0) == (group0 == 0)).all())
REP['before'] = {'verts': len(me.vertices), 'polys': len(me.polygons),
                 'tris': int(sum(len(p.vertices) - 2 for p in me.polygons))}
print('RULECHECK', REP['rule_check_max_diff'], REP['rule_check_p99_diff'], REP['part0_equals_group0'])

# --- topology -------------------------------------------------------------------------------------------------
tot = ZP['body_loop_tot']
off = np.concatenate([[0], np.cumsum(tot)])
polys = [ZP['body_loop_verts'][off[i]:off[i + 1]] for i in range(len(tot))]
# an isolated original triangle (all three edges open) is a 3-loop the zip "fills" with its own back-to-back twin:
# drop both (zip_plan_check.py lists them)
_keys = {}
for p in polys:
    k = tuple(sorted(p.tolist()))
    _keys[k] = _keys.get(k, 0) + 1
polys = [p for p in polys if _keys[tuple(sorted(p.tolist()))] == 1]
REP['isolated_pairs_dropped'] = sum(1 for c in _keys.values() if c > 1)
fit_body = sorted(set(int(v) for p in polys for v in p))
assert (MAP[fit_body] >= 0).all(), 'plan vertex without a master vertex'
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
glay = bm.verts.layers.int['group']
old = [f for f in bm.faces if all(v[glay] == 0 for v in f.verts)]
mixed = [f for f in bm.faces if any(v[glay] == 0 for v in f.verts) and not all(v[glay] == 0 for v in f.verts)]
REP['old_body_faces'] = len(old)
REP['mixed_faces'] = len(mixed)
bmesh.ops.delete(bm, geom=old, context='FACES_ONLY')
bm.verts.ensure_lookup_table()
made, dup = 0, 0
for p in polys:
    try:
        f = bm.faces.new([bm.verts[int(MAP[i])] for i in p])
        f.smooth = True
        made += 1
    except ValueError:
        dup += 1
REP['new_body_faces'] = made
REP['face_new_failed'] = dup
PB = ZP['P_bind']
moved = []
for i in np.nonzero(MAP >= 0)[0]:
    v = bm.verts[int(MAP[i])]
    if v[glay] == 0:
        d = (Vector(PB[i]) - v.co).length
        if d > 0:
            moved.append(d)
        v.co = Vector(PB[i])
REP['moved_verts'] = len(moved)
REP['moved_max'] = float(max(moved)) if moved else 0.0
loose = [v for v in bm.verts if v[glay] == 0 and not v.link_faces]
REP['loose_body_verts_deleted'] = len(loose)
bmesh.ops.delete(bm, geom=loose, context='VERTS')
# body topology after: open and over-used edges among part-0 faces
bnd = sum(1 for e in bm.edges if all(v[glay] == 0 for v in e.verts) and len(e.link_faces) == 1)
nmf = sum(1 for e in bm.edges if all(v[glay] == 0 for v in e.verts) and len(e.link_faces) > 2)
REP['body_boundary_edges'] = bnd
REP['body_non_manifold_edges'] = nmf
bm.to_mesh(me)
bm.free()
me.update()

# --- weights --------------------------------------------------------------------------------------------------
W1, bv1, co1 = wolf_weights(me)
part, group, piece = iattr(me, 'part'), iattr(me, 'group'), iattr(me, 'piece')
body_ids = np.nonzero(bv1)[0]
kb = KDTree(len(body_ids))
for j, i in enumerate(body_ids):
    kb.insert(Vector(co1[i]), j)
kb.balance()
small = []
for k in sorted(set(piece[group == 1].tolist())):
    if KIND.get(k) == 'wolf tooth':
        continue
    comp = np.nonzero((piece == k) & (group == 1))[0]
    best = min(comp, key=lambda i: kb.find(Vector(co1[i]))[2])
    W1[comp] = W1[body_ids[kb.find(Vector(co1[best]))[1]]]
    small.append({'piece': int(k), 'kind': KIND.get(k), 'n': int(len(comp))})
REP['small_recopied'] = small
redo = np.nonzero(W1.sum(1) > 0)[0]
for b in WOLF_BONES:
    if b not in body.vertex_groups:
        body.vertex_groups.new(name=b)
for b in WOLF_BONES:
    body.vertex_groups[b].remove([int(i) for i in redo])
for i in redo:
    for j in np.nonzero(W1[i])[0]:
        body.vertex_groups[WOLF_BONES[j]].add([int(i)], float(W1[i, j]), 'REPLACE')
# sanity: every vertex weighted, at most four influences
cnt = np.zeros(len(me.vertices), int)
tw = np.zeros(len(me.vertices))
for v in me.vertices:
    gs = [g for g in v.groups if body.vertex_groups[g.group].name != 'RIDER' and g.weight > 0]
    cnt[v.index] = len(gs)
    tw[v.index] = sum(g.weight for g in gs)
REP['after'] = {'verts': len(me.vertices), 'polys': len(me.polygons),
                'tris': int(sum(len(p.vertices) - 2 for p in me.polygons)), 'body_verts': int(bv1.sum()),
                'max_influences': int(cnt.max()), 'unweighted': int((cnt == 0).sum()),
                'weight_sum_min': float(tw.min()), 'weight_sum_max': float(tw.max())}
# the body weights on the vertices that existed before, how far the new topology moved them
print('TOPO', json.dumps({k: REP[k] for k in ('old_body_faces', 'mixed_faces', 'new_body_faces', 'face_new_failed',
                                              'moved_verts', 'moved_max', 'loose_body_verts_deleted',
                                              'body_boundary_edges', 'body_non_manifold_edges')}))
print('AFTER', json.dumps(REP['after']))
rig = arm
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
os.makedirs(os.path.dirname(GLB), exist_ok=True)
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=GLB, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
json.dump(REP, open(W.p('work', 'apply_zip_v2.json'), 'w'), indent=1, default=float)
print('SAVED', OUT, GLB)
