"""UVs for the reduced, weighted body (TEXTURE_QUALITY_PASS.md section 0): uv_atlas.unwrap() with the defaults
(PartUV, seam pass, sparrow). The face (a temporary group 'Face': the front half of the head below the hairline;
the flame hair is weighted to Head too and must not get the face's density) x2.0, hands x1.3. No separate head
texture set: the face is crust like the body (as the winged priests). Saves the blend, the report and the static
upload GLB (mesh frame, no materials).
Args: <in blend> <out blend> <upload glb> <report json> [key=value unwrap options]"""
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared'))
import uv_atlas

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, UPLOAD, REPORT = argv[:4]
options = {}
for k, v in (a.split('=', 1) for a in argv[4:]):
    try:
        options[k] = int(v)
    except ValueError:
        try:
            options[k] = float(v)
        except ValueError:
            options[k] = v
bpy.ops.wm.open_mainfile(filepath=IN)
mesh = bpy.data.objects['Body']
J = json.load(open(os.path.join(HERE, 'work', 'rig_joints.json')))['joints']
co = np.array([tuple(mesh.matrix_world @ v.co) for v in mesh.data.vertices])
h = np.array(J['Head']); top = np.array(J['HeadTop_End'])
face = (np.linalg.norm(co - h, axis=1) < 0.065) & (co[:, 1] < h[1] - 0.015) & (co[:, 2] < top[2] - 0.035) \
    & (co[:, 2] > J['Neck'][2])
vg = mesh.vertex_groups.new(name='Face')
vg.add([int(i) for i in np.nonzero(face)[0]], 1.0, 'REPLACE')
print('FACE vertices', int(face.sum()))
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
report = uv_atlas.unwrap(mesh, head_groups=('Face',), head_factor=2.0,
                         group_factors={'LeftHand': 1.3, 'RightHand': 1.3}, **options)
mesh.vertex_groups.remove(mesh.vertex_groups['Face'])
print('UV_ATLAS', json.dumps({k: v for k, v in report.items() if k not in ('seam_log',)})[:3000])
json.dump(report, open(REPORT, 'w'), indent=1, default=float)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
os.makedirs(os.path.dirname(UPLOAD), exist_ok=True)
dup = mesh.copy(); dup.data = mesh.data.copy(); dup.modifiers.clear(); dup.parent = None
dup.matrix_world = mesh.matrix_world
dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for o in bpy.data.objects:
    o.select_set(o == dup)
bpy.context.view_layer.objects.active = dup
bpy.ops.export_scene.gltf(filepath=UPLOAD, use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE',
                          export_attributes=False)
print('UV done; upload', UPLOAD, len(mesh.data.polygons))
