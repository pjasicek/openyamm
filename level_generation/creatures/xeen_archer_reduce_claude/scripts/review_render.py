"""Copy (xeen_archer_reduce_claude, 2026-12-01) of xeen_archer_claude/scripts/review_render.py: tier atlases read
from the archer project's textures/ (unchanged by the reduction), attachments from the body GLB's folder, extra close-up
views (face, face_tq, face_side, hand_r, hand_l, back_hi), env RES=WxH. Original docstring:
Textured review renders of the runtime body with its attachments on their nodes (bow, arrow, optionally the hood)
and one skin (KHR_materials_variants applied by hand: the variant's region ramps baked into a copy of the base colour
with claude_shared/tier_textures.py is not available in Blender, so the tier colour comes from the review atlases
written by viewer_tiers-like code: textures/review_<skin>.png when present). EEVEE, party eye height camera.
Args: -- <body glb> <out prefix> <skin|-> <hood and cape 0|1> clip:frame[,frame..] [clip:frames ...]"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
glb, pre, skin, hood = a[0], a[1], a[2], a[3] == '1'
picks = a[4:]
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'xeen_archer_claude')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for o in bpy.data.objects:
    if o.type == 'MESH' and ('LOD' in o.name or 'Shadow' in o.name):
        o.hide_render = True
import struct
import numpy as np
raw = open(os.path.abspath(glb), 'rb').read(); jl = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + jl]); bin0 = 20 + jl + 8
skn = doc['skins'][0]; acc = doc['accessors'][skn['inverseBindMatrices']]; bv = doc['bufferViews'][acc['bufferView']]
ibm = np.frombuffer(raw, np.float32, acc['count'] * 16, bin0 + bv.get('byteOffset', 0) + acc.get('byteOffset', 0)).reshape(-1, 4, 4)
names = [doc['nodes'][j]['name'] for j in skn['joints']]
Cg = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))       # glTF Y-up -> Blender Z-up
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix()
bpy.context.view_layer.update()
atts = [('xeen_archer_bow.glb', 'Bow'), ('xeen_archer_arrow.glb', 'Arrow')] + ([('xeen_archer_hood.glb', 'Hood'), ('xeen_archer_capetop.glb', 'CapeTop'), ('xeen_archer_capelow.glb', 'CapeLow')] if hood else [])
for f, node in atts:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(glb)), f))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH' and ('LOD' in o.name or 'Shadow' in o.name):
            o.hide_render = True
    RW = Matrix(np.linalg.inv(ibm[names.index(node)].T).tolist())          # glTF column-major -> rest world
    place = Cg @ RW @ Cg.inverted()
    for r in [o for o in new if o.parent is None]:
        r.matrix_world = place @ r.matrix_world
        bw = arm.matrix_world @ arm.pose.bones[node].matrix
        r.parent = arm; r.parent_type = 'BONE'; r.parent_bone = node
        tail = arm.matrix_world @ arm.pose.bones[node].matrix @ Matrix.Translation((0, arm.data.bones[node].length, 0))
        r.matrix_parent_inverse = tail.inverted()
if skin != '-':
    rv = os.path.join(HERE, 'textures', f'review_{skin}.png')
    rvh = os.path.join(HERE, 'textures', f'review_{skin}_hood.png')
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB':
                if m.name.startswith('Archer') and os.path.exists(rv) and n.image.size[0] > 1500:
                    n.image = bpy.data.images.load(rv)
                elif m.name.startswith('Archer') and os.path.exists(rvh) and 'hood' in n.image.name:
                    n.image = bpy.data.images.load(rvh)
                elif m.name.startswith('Cape') and 'capetop' in n.image.name and os.path.exists(rv.replace('.png', '_capetop.png')):
                    n.image = bpy.data.images.load(rv.replace('.png', '_capetop.png'))
                elif m.name.startswith('Cape') and 'capelow' in n.image.name and os.path.exists(rv.replace('.png', '_capelow.png')):
                    n.image = bpy.data.images.load(rv.replace('.png', '_capelow.png'))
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
CLOSE = {'face': ((0, -0.75, 1.64), (0, 0, 1.64)), 'face_tq': ((-0.5, -0.55, 1.64), (0, 0, 1.64)),
         'face_side': ((-0.75, 0.05, 1.64), (0, 0.05, 1.64)), 'back_hi': ((0, 1.6, 1.5), (0, 0, 1.25)),
         'legs': ((-0.9, -1.6, 0.6), (0, 0, 0.5)), 'boots': ((-0.6, -0.9, 0.25), (0, 0, 0.12))}
views = os.environ.get('VIEWS', 'front,tq').split(',')
out = []
for pk in picks:
    clip, frames = pk.split(':')
    act = next(x for x in bpy.data.actions if x.name.split('|')[-1] == clip or x.name == clip)
    arm.animation_data.action = act
    if len(act.slots): arm.animation_data.action_slot = act.slots[0]
    for fr in frames.split(','):
        sc.frame_set(int(round(float(fr) * sc.render.fps / 30.0)))
        for v in views:
            if v in CLOSE:
                cam.location, tgt = CLOSE[v]; d = Vector(tgt) - Vector(cam.location)
                cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
                p = f'{pre}_{clip}_{fr}_{v}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); out.append(p)
                continue
            if v.startswith('hand_'):
                hb = arm.matrix_world @ arm.pose.bones['B_R_Hand' if v == 'hand_r' else 'B_L_Hand'].head
                cam.location = hb + Vector((-0.35 if v == 'hand_r' else 0.35, -0.45, 0.12)); d = hb - cam.location
                cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
                p = f'{pre}_{clip}_{fr}_{v}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); out.append(p)
                continue
            x, y = VIEWS[v]
            cam.location = (x, y, 1.35); d = Vector((0, 0, 0.95)) - cam.location
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            p = f'{pre}_{clip}_{fr}_{v}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); out.append(p)
json.dump(out, open(pre + '_list.json', 'w'))
print('REVIEW', len(out))
