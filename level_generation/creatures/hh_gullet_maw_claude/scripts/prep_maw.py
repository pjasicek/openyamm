"""Gullet Maw step 1: the Meshy Smart Topology mesh scaled to game size (8 m across the tentacle tips, depth x0.8 so
it sits against the Stomach's north wall), base on the floor (z = 0), mouth facing -Y, origin under the mouth with the
front plane 2.8 m ahead of it. Writes work/maw_prep.blend and prints the front-plane analysis used by the rig.
Args: <meshy glb>"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from common import HERE, args, out, reset, import_glb, mesh_objects, components, verts, set_verts, tri_count

WIDTH = 8.0
DEPTH_SCALE = 0.8
FRONT_Y = -2.8

reset()
import_glb(args()[0])
obj = mesh_objects()[0]
for o in list(bpy.data.objects):
    if o is not obj:
        bpy.data.objects.remove(o)
obj.parent = None
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = obj.data.name = 'Maw'
co = verts(obj)
s = WIDTH / (co[:, 0].max() - co[:, 0].min())
co = co * s
co[:, 1] *= DEPTH_SCALE
co[:, 0] -= (co[:, 0].max() + co[:, 0].min()) / 2
co[:, 2] -= co[:, 2].min()
co[:, 1] += FRONT_Y - co[:, 1].min()
set_verts(obj, co)
out('scale', round(s, 4), 'bounds', co.min(0).round(3), co.max(0).round(3), 'tris', tri_count(obj))
comps = components(obj)
main = comps[0]
m = co[main]
# Front plane: the ring and tentacles lie ahead of the sphere.
for y0 in np.arange(co[:, 1].min(), co[:, 1].max(), 0.4):
    sel = m[(m[:, 1] >= y0) & (m[:, 1] < y0 + 0.4)]
    if len(sel):
        out(f'y {y0:6.2f}: n {len(sel):5d} x {sel[:,0].min():6.2f}..{sel[:,0].max():6.2f} '
            f'z {sel[:,2].min():5.2f}..{sel[:,2].max():5.2f}')
small = [c for c in comps[1:]]
out('small pieces', len(small), 'verts', sum(len(c) for c in small))
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'maw_prep.blend'))
np.save(os.path.join(HERE, 'work', 'maw_prep_main.npy'), main)
out('saved')
