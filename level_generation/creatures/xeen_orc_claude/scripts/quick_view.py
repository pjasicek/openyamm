"""Quick clay turnaround of any GLB (all meshes), normalised to soles z=0. Args: -- <glb> <out prefix> [height m]"""
import bpy, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
a = sys.argv[sys.argv.index('--') + 1:]
glb, out = a[0], a[1]
common.clear_scene()
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
ms = [o for o in bpy.data.objects if o.type == 'MESH']
co = np.array([tuple(o.matrix_world @ v.co) for o in ms for v in o.data.vertices])
lo, hi = co.min(0), co.max(0); H = hi[2] - lo[2]
print('VIEW bounds', lo.round(3).tolist(), hi.round(3).tolist(), 'tris', sum(len(p.vertices) - 2 for o in ms for p in o.data.polygons))
scene = bpy.context.scene; common.workbench_clay(scene)
if len(a) > 2 and a[2] == 'tex':
    scene.display.shading.color_type = 'TEXTURE'
for o in ms:
    o.show_wire = not (len(a) > 2 and a[2] == 'tex')
common.render_views(os.path.abspath(out), (lo[2] + hi[2]) / 2, max(H, hi[0] - lo[0], hi[1] - lo[1]) * 1.15,
                    views=('front', 'three_quarter', 'left', 'back'), resolution=(500, 500),
                    target=((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2))
