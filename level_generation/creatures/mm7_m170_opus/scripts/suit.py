"""Step 1b0: an even, closed skin around the body to cut the tunic from: hands taken off, forearms lengthened so that the wide sleeves can
end beyond the wrist. Writes work/suit.blend ('Suit')."""
import bpy, bmesh, json
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; J = json.loads((P / 'work/body_joints.json').read_text())
o = body.copy(); o.data = body.data.copy(); o.name = 'Suit'; bpy.context.scene.collection.objects.link(o); o.vertex_groups.clear()
bm = bmesh.new(); bm.from_mesh(o.data); ends = []
for s, k in (('.L', 1), ('.R', -1)):
    e, w = Vector(J['lowerarm01' + s][0]), Vector(J['wrist' + s][0]); d = (w - e).normalized(); ends.append((e, w, d))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * k > .3 and (f.calc_center_median() - w).dot(d) > -.02], context='FACES')
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
for e, w, d in ends:
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=.030, radius2=.030, depth=.34, matrix=(w + d * .10).to_track_quat('Z', 'Y').to_matrix().to_4x4() if False else __import__('mathutils').Matrix.Translation(w + d * .10) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); bpy.context.view_layer.objects.active = o
for x in bpy.data.objects: x.select_set(x is o)
def app(kind, **k):
    m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')
OUT = .022
app('REMESH', mode='VOXEL', voxel_size=.008); app('DISPLACE', strength=OUT, mid_level=0); app('REMESH', mode='VOXEL', voxel_size=.010); app('SMOOTH', factor=.5, iterations=12)
app('DISPLACE', strength=-OUT + .004, mid_level=0); app('SMOOTH', factor=.5, iterations=6); app('REMESH', mode='VOXEL', voxel_size=.010); app('SMOOTH', factor=.5, iterations=6)
print(bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=11000, use_mesh_symmetry=False, seed=1)); me = o.data
e = np.array([(me.vertices[a].co - me.vertices[b].co).length for a, b in me.edge_keys]); print('SUIT', len(me.vertices), len(me.polygons), 'edge mm', (np.percentile(e, [5, 50, 95]) * 1000).round(1))
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/suit.blend'))
