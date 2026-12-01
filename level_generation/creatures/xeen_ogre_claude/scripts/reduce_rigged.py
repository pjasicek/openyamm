"""Triangle budget AFTER the weights (TEST_DRIVE.md: reducing before the Meshy weight transfer moved vertices up to
23 mm, mismatched weights and pushed the attack's arm stretch from 4.3x to 9.7x). Collapse decimation interpolates
vertex groups, so the finished weights survive. Per shell (piece) targets; on the skin the head (Head/Neck weight
> 0.3) and the hands (hand/finger weight > 0.3) are protected. Shells are separated, reduced and joined back with
the armature modifier. Args: -- <in blend> <out blend>"""
import bpy, sys, os
import numpy as np
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
# orc (15.3k -> ~10.5k): per GARMENT (garments.py): skin shell (head and hands protected), leotard, both boots; head pieces (2: helmet, tusks, eyes, teeth) keep every triangle
# (a card left with < 4 triangles is reported), caps, jewellery and girdle; head pieces (2) and both panels (3, 7) keep every triangle
# ogre (15.6k): skin shell 11.2k (head and hands protected), fur tunic 2.4k, eyes and teeth 1.9k
TARGET = {0: 6500, 1: 1400, 2: 1000}
before = sum(len(p.vertices) - 2 for p in me.polygons)
# orc: the skin hidden under the leotard is removed first. Decimating it left long triangles that spanned the hidden
# armpits and thighs and came out of the leotard as flaps when the arms and legs moved (review/shots/s2.png). A skin
# face goes when all its vertices lie behind the leotard (> 4 mm) and their closest leotard point is over 3 cm from the
# leotard's open rims (neck, arm and leg holes), so the skin under every rim stays.
import bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils.kdtree import KDTree
_g = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', _g)
_bm = bmesh.new(); _bm.from_mesh(me); _bm.verts.ensure_lookup_table()
_lv = [v for v in _bm.verts if _g[v.index] == 1]
_rim = [v.co.copy() for v in _lv if any(e.is_boundary for e in v.link_edges)]
_kd = KDTree(len(_rim))
for i, c in enumerate(_rim):
    _kd.insert(c, i)
_kd.balance()
_lf = [f for f in _bm.faces if all(_g[v.index] == 1 for v in f.verts)]
_tree = BVHTree.FromPolygons([v.co.copy() for v in _bm.verts], [[v.index for v in f.verts] for f in _lf])
hidden = np.zeros(len(me.vertices), bool)
for v in _bm.verts:
    if _g[v.index] != 0:
        continue
    loc, nrm, _, d = _tree.find_nearest(v.co, 0.08)
    if loc is None or d < 0.004:
        continue
    if (v.co - loc).dot(nrm) < -0.7 * d and _kd.find(loc)[2] > 0.03:
        hidden[v.index] = True
_del = [f for f in _bm.faces if all(hidden[v.index] for v in f.verts)]
bmesh.ops.delete(_bm, geom=_del, context='FACES')
bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if not v.link_faces], context='VERTS')
_bm.to_mesh(me); _bm.free(); me.update()
print('REDUCE hidden skin under the leotard removed: faces', len(_del))
names = [g.name for g in body.vertex_groups]
prot = body.vertex_groups.new(name='_protect')
keys = [i for i, n in enumerate(names) if n in ('B_Head', 'B_Neck') or 'Hand' in n or 'Finger' in n]
pv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', pv)
for v in me.vertices:
    w = sum(e.weight for e in v.groups if e.group in keys)
    if w > 0.3 and pv[v.index] == 0 and v.co.z > 0.3:       # only the face/hand SKIN; teeth and ear hoops ride the head
        prot.add([v.index], 1.0, 'REPLACE')
    elif pv[v.index] == 0 and 0.05 < sum(e.weight for e in v.groups if names[e.group].split('_')[-1] in ('UpperArm', 'UpperArmTwist', 'Thigh') or names[e.group].endswith('UpperArmTwist')) < 0.95:
        prot.add([v.index], 1.0, 'REPLACE')                 # orc: the arm/torso and thigh/pelvis blend bands (collapses through
                                                            # them made elbow-to-torso flaps, review/shots/garm.png)
    elif pv[v.index] == 0 and v.co.z < 0.62:                # ogre: the thin bare legs and frog feet below the fur hem
        prot.add([v.index], 1.0, 'REPLACE')                 # collapsed into spikes when decimated with the rest (review)
for o in bpy.data.objects:
    o.select_set(o == body)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
parts = {}
for p, tgt in TARGET.items():
    for v in me.vertices:
        v.select = bool(pv[v.index] == p)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    me = body.data
    pv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', pv)
    new = [o for o in bpy.context.selected_objects if o is not body]
    parts[p] = new[-1]
    for o in bpy.data.objects:
        o.select_set(o == body)
report = {}
for p, o in parts.items():
    tris = sum(len(f.vertices) - 2 for f in o.data.polygons)
    if tris > TARGET[p]:
        m = o.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = TARGET[p] / tris
        m.vertex_group = '_protect'; m.invert_vertex_group = True
        bpy.context.view_layer.objects.active = o
        for x in bpy.data.objects:
            x.select_set(x == o)
        bpy.ops.object.modifier_move_to_index(modifier='dec', index=0)
        bpy.ops.object.modifier_apply(modifier='dec')
    report[p] = (tris, sum(len(f.vertices) - 2 for f in o.data.polygons))
for x in bpy.data.objects:
    x.select_set(x is body or x in parts.values())
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.vertex_groups.remove(body.vertex_groups['_protect'])
me = body.data
pc = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pc)
per = {}
for f in me.polygons:
    k = int(pc[f.vertices[0]]); per[k] = per.get(k, 0) + len(f.vertices) - 2
thin = sorted(k for k, n in per.items() if n < 4)
print('REDUCE pieces', len(per), 'with < 4 tris:', len(thin), thin[:20])
print('REDUCE', {p: f'{a}->{b}' for p, (a, b) in report.items()}, 'total', before, '->', sum(len(f.vertices) - 2 for f in body.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
