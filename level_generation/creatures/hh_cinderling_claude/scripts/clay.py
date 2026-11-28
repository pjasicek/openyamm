"""Clay renders of a blend's 'Body' (or a GLB) with loose parts or a vertex-colour attribute coloured.
Args: -- <in .blend|.glb> <out prefix> [views comma list] [color mode: parts|attr:<name>|none] [res]"""
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
src, out = a[0], a[1]
views = (a[2] if len(a) > 2 else 'front,left,back,three_quarter').split(',')
mode = a[3] if len(a) > 3 else 'parts'
res = int(a[4]) if len(a) > 4 else 900
if src.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.visible_get()]
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_shadows = False
sh.background_type = 'VIEWPORT'; sh.background_color = (0.75, 0.75, 0.73)
if mode == 'parts' or mode.startswith('attr:'):
    sh.color_type = 'VERTEX'
    for o in objs:
        me = o.data
        if mode == 'parts':
            bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
            lab = -np.ones(len(bm.verts), int); k = 0
            for v in bm.verts:
                if lab[v.index] >= 0: continue
                st = [v]; lab[v.index] = k
                while st:
                    x = st.pop()
                    for e in x.link_edges:
                        y = e.other_vert(x)
                        if lab[y.index] < 0: lab[y.index] = k; st.append(y)
                k += 1
            bm.free()
            sizes = np.bincount(lab); rnd = random.Random(3)
            pal = [(0.8, 0.8, 0.8, 1)] + [(rnd.random(), rnd.random(), rnd.random(), 1) for _ in range(k)]
            order = np.argsort(-sizes); rank = np.empty(k, int); rank[order] = np.arange(k)
            cols = [pal[min(rank[l], len(pal) - 1)] for l in lab]
        else:
            name = mode.split(':', 1)[1]
            vals = np.zeros(len(me.vertices)); me.attributes[name].data.foreach_get('value', vals)
            cols = [(0.85 - 0.6 * x, 0.85 - 0.6 * abs(x - 0.5) * 2 * 0 , 0.3 + 0.6 * x, 1) for x in vals]
        ca = me.color_attributes.new('clay', 'FLOAT_COLOR', 'POINT')
        for i, c in enumerate(cols): ca.data[i].color = c
        me.color_attributes.active_color = ca
else:
    sh.color_type = 'MATERIAL'
lo = np.array([1e9] * 3); hi = -lo
dg = bpy.context.evaluated_depsgraph_get()
for o in objs:
    e = o.evaluated_get(dg); m = e.to_mesh()
    c = np.array([(o.matrix_world @ v.co)[:] for v in m.vertices]); e.to_mesh_clear()
    lo = np.minimum(lo, c.min(0)); hi = np.maximum(hi, c.max(0))
cen = (lo + hi) / 2; size = (hi - lo).max() * 1.08
ang = {'front': 0, 'left': 90, 'back': 180, 'right': -90, 'three_quarter': 35, 'tq_back': 145, 'top': None}
sc.render.resolution_x = sc.render.resolution_y = res
for v in views:
    cd = bpy.data.cameras.new(v); cd.type = 'ORTHO'; cd.ortho_scale = size
    cam = bpy.data.objects.new(v, cd); sc.collection.objects.link(cam)
    if v == 'top':
        cam.location = (cen[0], cen[1], cen[2] + 5); cam.rotation_euler = (0, 0, 0)
    else:
        t = math.radians(ang[v])
        cam.location = (cen[0] + math.sin(t) * 5, cen[1] - math.cos(t) * 5, cen[2]); cam.rotation_euler = (math.radians(90), 0, t)
    sc.camera = cam; sc.render.filepath = f'{os.path.abspath(out)}_{v}.png'
    bpy.ops.render.render(write_still=True)
print('CLAY', out, views, 'bbox', lo.round(3), hi.round(3))
