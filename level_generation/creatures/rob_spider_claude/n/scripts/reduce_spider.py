"""LOD0 reduction of the Meshy spider before rigging and UVs (no texture yet): every loose piece is decimated on its
own (collapse), by class. Reads n/work/clean_v0.blend, writes n/work/reduced_<tag>.glb (mesh only).
Args: <tag> <body ratio> <tube ratio> <foot-tube ratio> <bead ratio>"""
import bpy, bmesh, os, sys
import numpy as np

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TAG = argv[0]
R_BODY, R_TUBE, R_FOOT, R_BEAD = (float(x) for x in argv[1:5])
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', 'clean_v0.blend'))
mesh = bpy.data.objects['Spider']
if mesh.data.color_attributes.get('piece'):
    mesh.data.color_attributes.remove(mesh.data.color_attributes['piece'])
bpy.context.view_layer.objects.active = mesh
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.separate(type='LOOSE')
bpy.ops.object.mode_set(mode='OBJECT')
parts = [o for o in bpy.data.objects if o.type == 'MESH']
before = after = 0
stats = {}
for o in parts:
    co = np.array([tuple(v.co) for v in o.data.vertices])
    n = len(co)
    ext = float(np.linalg.norm(co.max(0) - co.min(0)))
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > 600:
        cls, r = 'body', R_BODY
    elif co[:, 2].min() < 0.03:
        cls, r = 'foot', R_FOOT
    elif ext > 0.1:
        cls, r = 'tube', R_TUBE
    elif co[:, 2].min() < 0.315 and co[:, 1].mean() < -0.13:
        cls, r = 'fang', 1.0
    else:
        cls, r = 'bead', R_BEAD
    if r < 1.0:
        m = o.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = r
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='dec')
    t2 = sum(len(p.vertices) - 2 for p in o.data.polygons)
    before += tris; after += t2
    s = stats.setdefault(cls, [0, 0, 0]); s[0] += 1; s[1] += tris; s[2] += t2
for o in bpy.data.objects:
    o.select_set(o.type == 'MESH')
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
j = bpy.context.view_layer.objects.active
j.name = j.data.name = 'Spider'
for p in j.data.polygons:
    p.use_smooth = True
print('REDUCED', before, '->', after, {k: v for k, v in stats.items()})
bpy.ops.export_scene.gltf(filepath=os.path.join(N, 'work', f'reduced_{TAG}.glb'), export_format='GLB',
                          use_selection=False, export_materials='NONE', export_yup=True)
print('SAVED', f'reduced_{TAG}.glb')
