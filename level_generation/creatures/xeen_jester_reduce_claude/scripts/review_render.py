"""Textured review renders of the jester GLB (xeen_jester_reduce_claude, 2026-12-01), after the archer project's
review_render.py: LOD0 only, every primitive given one variant material (Jester_A: the Mad Fool's ramps are fitted to
the paint, so the base colour is the tier's look; CLAY=1 gives a grey clay material instead, for the Polter-Fool's
pale see-through tier the outline is what matters), EEVEE, party eye height camera, close-up views.
Args: -- <glb> <out prefix> clip:frame[,frame..] ...   env VIEWS=front,tq,back,face,face_tq,face_side,cap_back,hand_r,hand_l RES=WxH"""
import bpy, sys, os, math, json
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
glb, pre, picks = a[0], a[1], a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
clay = os.environ.get('CLAY', '0') == '1'
if clay:
    cm = bpy.data.materials.new('clay'); cm.use_nodes = True
    bs = next(n for n in cm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); bs.inputs[0].default_value = (0.6, 0.6, 0.62, 1)
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    if 'LOD' in o.name or 'Shadow' in o.name:
        o.hide_render = True; continue
    for s in o.material_slots:
        s.material = cm if clay else bpy.data.materials['Jester_A']
sc = bpy.context.scene
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'BLENDER_WORKBENCH'):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in os.environ.get('RES', '520x640').split('x'))
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.55, 0.55, 0.58)
for ang, e in ((40, 3.0), (-60, 1.5), (180, 1.0)):
    ld = bpy.data.lights.new('l', 'SUN'); ld.energy = e; lo = bpy.data.objects.new('l', ld); sc.collection.objects.link(lo)
    lo.rotation_euler = (math.radians(50), 0, math.radians(ang))
cd = bpy.data.cameras.new('c'); cd.lens = 50; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
VIEWS = {'front': (0, -4.2), 'tq': (-2.6, -3.3), 'side': (-4.2, 0), 'back': (0, 4.2), 'ltq': (2.6, -3.3)}
CLOSE = {'face': ((0, -0.8, 1.47), (0, 0, 1.47)), 'face_tq': ((-0.55, -0.6, 1.5), (0, 0, 1.48)),
         'face_side': ((-0.8, 0.0, 1.5), (0, 0, 1.48)), 'cap_back': ((0.5, 0.9, 1.75), (0, 0, 1.5)),
         'boots': ((-0.6, -0.9, 0.25), (0, 0, 0.12))}
views = os.environ.get('VIEWS', 'front,tq').split(',')
out = []
def shot(p):
    sc.render.filepath = p; bpy.ops.render.render(write_still=True); out.append(p)
for pk in picks:
    clip, frames = pk.split(':')
    act = next(x for x in bpy.data.actions if x.name.split('|')[-1] == clip or x.name == clip)
    arm.animation_data.action = act
    if len(act.slots): arm.animation_data.action_slot = act.slots[0]
    for fr in frames.split(','):
        sc.frame_set(int(round(float(fr) * sc.render.fps / 30.0)))
        for v in views:
            if v in CLOSE:
                cam.location, tgt = CLOSE[v]
            elif v.startswith('hand_'):
                hb = arm.matrix_world @ arm.pose.bones['B_R_Hand' if v == 'hand_r' else 'B_L_Hand'].head
                cam.location = hb + Vector((-0.35 if v == 'hand_r' else 0.35, -0.45, 0.12)); tgt = hb
            else:
                x, y = VIEWS[v]; cam.location = (x, y, 1.3); tgt = (0, 0, 0.9)
            d = Vector(tgt) - Vector(cam.location); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            shot(f'{pre}_{clip}_{fr}_{v}.png')
json.dump(out, open(pre + '_list.json', 'w'))
print('REVIEW', len(out))
