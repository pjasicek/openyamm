"""Piece-coloured close-ups of the pelvis of work/anim_base.blend with Meshy piece numbers (review/pelvisnow_*.png)."""
import bpy, os, sys, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'anim_base.blend'))
m = bpy.data.objects['Annihilator']; me = m.data
pa = me.attributes['piece']; pt = me.attributes['part']
random.seed(3); me.materials.clear(); idx = {}
cent = {}
for p in me.polygons:
    k = pa.data[p.index].value if pt.data[p.index].value <= 2 else 1000 + pt.data[p.index].value
    if k not in idx:
        mat = bpy.data.materials.new(f'p{k}'); mat.diffuse_color = (random.random(), random.random(), random.random(), 1)
        me.materials.append(mat); idx[k] = len(me.materials) - 1
    p.material_index = idx[k]
    cent.setdefault(k, []).append(p.center.copy())
sc = bpy.context.scene; labels = {}
for view, (loc, tgt) in {'front': ((0, -4, 0.5), (0, 0.05, 0.5)), 'side': ((-4, 0.05, 0.5), (0, 0.05, 0.5)),
                         'q': ((-2.5, -2.5, 0.2), (0, 0.05, 0.5))}.items():
    path = os.path.join(HERE, 'review', f'pelvisnow_{view}.png')
    C.render(loc, tgt, 0.7, path, res=(800, 800), floor=False, color='MATERIAL')
    cd = bpy.data.cameras.new('c2'); cd.type = 'ORTHO'; cd.ortho_scale = 0.7
    cam = bpy.data.objects.new('c2', cd); sc.collection.objects.link(cam); cam.matrix_world = C.look(loc, tgt)
    bpy.context.view_layer.update(); lst = []
    for k, cs in cent.items():
        if k >= 1000: continue
        c = sum(cs, Vector()) / len(cs)
        if abs(c.x) < 0.3 and c.z < 0.8:
            pv = world_to_camera_view(sc, cam, c); lst.append([k, pv.x, 1 - pv.y, pv.z])
    labels[path] = lst
    bpy.data.objects.remove(cam, do_unlink=True)
json.dump(labels, open(os.path.join(HERE, 'work', 'pieces_labels.json'), 'w'))
print('PELVIS done')
