"""Give the two big pauldrons (Meshy pieces 5 and 6) their own bones, so the clips can fold them in (the narrow
carriage of 2026-12-01: walls in FD-01 and DD-22). Pauldron_L/R, children of Torso, head at the pauldron's inner end
on the shoulder, tail toward its tip; the pieces' vertices move from Torso to them (weight 1). UVs and every other
weight untouched. Edits work/anim_base.blend and work/anim_v1.blend in place and adds the bones to work/joints.json."""
import bpy, os, json
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP = os.path.join(HERE, 'work', 'joints.json')
J = json.load(open(JP))
PIECES = {'L': 5, 'R': 6}
for name in ('anim_base.blend', 'anim_v1.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', name))
    m = bpy.data.objects['Annihilator']; rig = bpy.data.objects['Annihilator_Rig']
    me = m.data
    pa = me.attributes['piece']; pt = me.attributes['part']
    verts = {s: set() for s in PIECES}
    for p in me.polygons:
        for s, k in PIECES.items():
            if pt.data[p.index].value == 0 and pa.data[p.index].value == k:
                verts[s].update(p.vertices)
    heads = {}
    for s, vs in verts.items():
        co = np.array([me.vertices[v].co[:] for v in vs])
        sg = 1 if s == 'L' else -1
        inner = co[np.argsort(sg * co[:, 0])[:max(8, len(co) // 12)]].mean(0)
        outer = co[np.argsort(-sg * co[:, 0])[:max(8, len(co) // 12)]].mean(0)
        heads[s] = (inner, outer)
    if rig.animation_data:
        rig.animation_data.action = None
    bpy.context.view_layer.objects.active = rig
    for o in bpy.data.objects: o.select_set(o == rig)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = rig.data.edit_bones
    for s, (inner, outer) in heads.items():
        n = f'Pauldron_{s}'
        e = eb.get(n) or eb.new(n)
        e.head = Vector(inner); e.tail = Vector(outer); e.parent = eb['Torso']
        J['bones'][n] = {'head': [float(x) for x in inner], 'tail': [float(x) for x in outer], 'parent': 'Torso'}
    bpy.ops.object.mode_set(mode='OBJECT')
    torso = m.vertex_groups['Torso']
    for s, vs in verts.items():
        g = m.vertex_groups.get(f'Pauldron_{s}') or m.vertex_groups.new(name=f'Pauldron_{s}')
        torso.remove(list(vs)); g.add(list(vs), 1.0, 'REPLACE')
        print('PAULDRON', s, len(vs), 'verts, inner', np.round(heads[s][0], 3).tolist(), 'outer', np.round(heads[s][1], 3).tolist())
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', name))
if 'Pauldron_L' not in J['order']:
    J['order'] += ['Pauldron_L', 'Pauldron_R']
json.dump(J, open(JP, 'w'), indent=1)
print('SAVED')
