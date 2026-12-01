"""Rigid rig of the Annihilator from work/joints.json (clean.py): Body (root, pelvis) > Torso (chest, hood, pauldrons)
> Gun_s (housing, elbow) > Barrel_s (the barrel cluster, spins about the gun axis); Body > Femur_k > Tibia_k > Blade_k
for the four legs (L1 front left, R1 front right, L2 back left, R2 back right; L = +X). Every vertex is weighted 1.0 to
the bone of its faces (face attribute 'bone'). Socket bones (non-deform): Socket_Muzzle_L/R in front of each muzzle
(on Gun_s, so they do not spin), Socket_Core in front of the chest orb (on Torso).
Reads work/reduced_v1.blend, writes work/rig_v1.blend and review/rig_{front,side,quarter,top}.png."""
import bpy, os, sys, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'reduced_v1.blend'))
m = bpy.data.objects[C.MESH]
J = json.load(open(os.path.join(HERE, 'work', 'joints.json')))
order = J['order']
arm = bpy.data.armatures.new(C.RIG); rig = bpy.data.objects.new(C.RIG, arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones
allb = dict(J['bones']); allb.update(J['sockets'])
for name, b in allb.items():
    e = eb.new(name); e.head = Vector(b['head']); e.tail = Vector(b['tail'])
    if name.startswith('Socket'):
        e.use_deform = False
for name, b in allb.items():
    if b['parent']:
        eb[name].parent = eb[b['parent']]
# roll: the leg bones' Z axis along the leg plane's normal, the gun and barrel Z up
for k, L in J['legs'].items():
    for n in (f'Femur_{k}', f'Tibia_{k}', f'Blade_{k}'):
        eb[n].align_roll(Vector(L['normal']))
bpy.ops.object.mode_set(mode='OBJECT')
for g in list(m.vertex_groups): m.vertex_groups.remove(g)
groups = {n: m.vertex_groups.new(name=n) for n in order}
battr = m.data.attributes['bone']
vb = {}
for p in m.data.polygons:
    for v in p.vertices:
        vb.setdefault(v, set()).add(battr.data[p.index].value)
mixed = sum(1 for s in vb.values() if len(s) > 1)
for v, s in vb.items():
    groups[order[min(s)]].add([v], 1.0, 'REPLACE')
unw = sum(1 for v in m.data.vertices if not v.groups)
print('RIG bones', len(allb), 'unweighted', unw, 'mixed', mixed)
m.parent = rig
mod = m.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v1.blend'))
for view, (loc, tgt) in {'front': ((0, -4, 0.7), (0, 0, 0.7)), 'side': ((-4, 0, 0.7), (0, 0, 0.7)),
                         'quarter': ((-2.6, -3.0, 2.2), (0, 0, 0.6)), 'top': ((0, 0, 4), (0, 0, 0))}.items():
    C.render(loc, tgt, 2.2, os.path.join(HERE, 'review', f'rig_{view}.png'), res=(700, 700), bones=True, floor=False)
