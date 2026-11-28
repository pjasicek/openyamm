"""Render a GLB (rest pose, LOD0 only) from the standard views.  -- <glb> <out_prefix> [views,comma] [size]"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
a = args()
reset()
bpy.ops.import_scene.gltf(filepath=a[0])
for o in list(bpy.data.objects):
    if o.type == 'MESH' and (o.parent is None and o.name.startswith('Icosphere') or 'LOD' in o.name or 'Shadow' in o.name):
        o.hide_render = True
for arm in (o for o in bpy.data.objects if o.type == 'ARMATURE'):
    if arm.animation_data:
        arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
views = a[2].split(',') if len(a) > 2 else ['three_quarter', 'front', 'back', 'left', 'right']
s = int(a[3]) if len(a) > 3 else 768
render_views(a[1], views, (s, s), transparent=False)
