"""Textured (EEVEE) and clay close-ups straight from GLBs (no weld, the file's own normals): one image per spot per GLB, same
camera for every GLB. Cerberus copy (hh_cerberus_reduce_mr/scripts/glb_close.py) with the Beholder Bat's spots; a spot's frame is a
fraction of the clip (0..1). Usage: blender -b -P glb_close.py -- <label=glb,...>  -> review/glbclose/<label>_<spot>_<mode>.png"""
import os, sys, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
from cfg import NODE  # noqa: E402
out = os.path.join(HERE, 'review', 'glbclose'); os.makedirs(out, exist_ok=True)
# spot: (clip, fraction, bone or 'V:<bone>', ortho size m, view direction (Blender, -Y = the bat's front))
SPOTS = {'full_front': ('Standing', 0.0, 'Body', 2.1, (0, -1, .15)), 'full_q34': ('Standing', 0.0, 'Body', 2.1, (-.7, -.7, .35)),
         'full_back': ('Standing', 0.0, 'Body', 2.1, (.2, 1, .25)), 'full_top': ('Standing', 0.0, 'Body', 2.1, (0, -.25, 1)),
         'full_below': ('Standing', 0.0, 'Body', 2.1, (0, -.3, -1)),
         'eye_front': ('Standing', 0.0, 'Eye', .62, (0, -1, .05)), 'eye_q34': ('Standing', 0.0, 'Eye', .62, (-.75, -.7, .2)),
         'eye_side': ('Standing', 0.0, 'Eye', .62, (1, 0, .05)), 'eye_low': ('Standing', 0.0, 'Eye', .62, (.2, -.6, -.8)),
         'cap_back': ('Standing', 0.0, 'Eye', .7, (.3, 1, .6)), 'topeye': ('Standing', 0.0, 'V:Body', .2, (0, -1, .35)),
         'wing_l_top': ('Standing', 0.0, 'ForeArm_L', 1.0, (.1, -.2, 1)), 'wing_r_below': ('Standing', 0.0, 'ForeArm_R', 1.0, (-.1, -.3, -1)),
         'attack_q34': ('Attack', 0.45, 'Body', 2.1, (-.7, -.7, .35)), 'ranged_front': ('AttackRanged', 0.5, 'Body', 2.1, (0, -1, .15)),
         'walk_q34': ('Walking', 0.3, 'Body', 2.1, (-.7, -.7, .35)), 'dead_top': ('Dead', 1.0, 'Body', 2.1, (.2, -.5, 1))}
if os.environ.get('SPOTS'):
    SPOTS = {k: SPOTS[k] for k in os.environ['SPOTS'].split(',')}
for item in sys.argv[sys.argv.index('--') + 1].split(','):
    label, glb = item.split('=')
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, glb))
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name == NODE)
    vg = {g.index: g.name for g in body.vertex_groups}
    dom = [vg[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in body.data.vertices]
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('RES', '480'))
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (.33, .34, .37, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5; sc.collection.objects.link(sun)
    sun.rotation_euler = (0.8, 0, -0.6); sc.view_settings.view_transform = 'Standard'
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
    sc.display.shading.single_color = (.8, .78, .74); sc.display.shading.show_cavity = False
    for spot, (act, frac, b, size, d) in SPOTS.items():
        a = bpy.data.actions[act]; rig.animation_data.action = a
        if a.slots:
            rig.animation_data.action_slot = a.slots[0]
        f0, f1 = a.frame_range; sc.frame_set(int(round(f0 + frac * (f1 - f0))))
        if b.startswith('V:'):
            # the small top eye: centroid of the vertices above the cap's front (Body-dominant, high, forward)
            ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh()
            pts = [body.matrix_world @ m.vertices[i].co for i, n in enumerate(dom) if n == b[2:]]
            top = max(p.z for p in pts); sel = [p for p in pts if p.z > top - 0.09 and p.y < -0.1]
            c = sum(sel, Vector()) / len(sel); ev.to_mesh_clear()
        else:
            pb = rig.pose.bones[b]; c = rig.matrix_world @ (pb.head if b == 'Eye' else (pb.head + pb.tail) / 2)
        cam.location = c + Vector(d).normalized() * 6; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = size
        for mode, eng in (('tex', 'BLENDER_EEVEE'), ('clay', 'BLENDER_WORKBENCH')):
            if mode == 'clay' and os.environ.get('NO_CLAY'):
                continue
            sc.render.engine = eng; sc.render.filepath = os.path.join(out, f'{label}_{spot}_{mode}.png')
            bpy.ops.render.render(write_still=True)
print('GLBCLOSE done')
