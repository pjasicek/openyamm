"""Piece-coloured, numbered close-ups of the pelvis of work/clean_v1.blend (review/pelvis_{front,side,under}.png)."""
import bpy, os, sys, json, random
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v1.blend'))
m = bpy.data.objects['Annihilator']; me = m.data
attr = me.attributes['piece']
P = json.load(open(os.path.join(HERE, 'work', 'pieces_prep.json')))
random.seed(3); me.materials.clear()
n = len(P)
for r in range(n):
    mat = bpy.data.materials.new(f'p{r}'); mat.diffuse_color = (random.random(), random.random(), random.random(), 1)
    me.materials.append(mat)
for p in me.polygons:
    p.material_index = attr.data[p.index].value
sc = bpy.context.scene; labels = {}
for view, (loc, tgt) in {'front': ((0, -4, 0.55), (0, 0.05, 0.55)), 'side': ((-4, 0.05, 0.55), (0, 0.05, 0.55)),
                         'under': ((0.6, -2.5, -1.0), (0, 0.05, 0.55))}.items():
    path = os.path.join(HERE, 'review', f'pelvis_{view}.png')
    C.render(loc, tgt, 0.6, path, res=(900, 900), floor=False, color='MATERIAL')
    cd = bpy.data.cameras.new('c2'); cd.type = 'ORTHO'; cd.ortho_scale = 0.6
    cam = bpy.data.objects.new('c2', cd); sc.collection.objects.link(cam); cam.matrix_world = C.look(loc, tgt)
    bpy.context.view_layer.update()
    lst = []
    for p in P:
        c = Vector(p['c'])
        if abs(c.x) < 0.35 and abs(c.y) < 0.35 and 0.4 < c.z < 0.8:
            pv = world_to_camera_view(sc, cam, c); lst.append([p['i'], pv.x, 1 - pv.y, pv.z])
    labels[path] = lst
    bpy.data.objects.remove(cam, do_unlink=True)
json.dump(labels, open(os.path.join(HERE, 'work', 'pieces_labels.json'), 'w'))
print('PELVIS done')
