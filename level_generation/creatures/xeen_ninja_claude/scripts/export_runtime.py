"""Runtime export (ninja; from the sorceress's): work/rig_v6.blend (gated rig and timed clips synced into the UV master)
-> export/xeen_ninja_lod0.glb. One skinned mesh 'Ninja' with three materials: Ninja_A (body set: 1K colour, 1K normal,
1K ORM), NinjaHead_A (head set: the same three 1K maps), each primitive's UVs rescaled from its half of the shared paint
square (uv_ninja.py: body u 0..0.5, head u 0.5..1, v 0..0.5) to its own 0..1 square (merge_head_material.py joins
them later: one draw), and NinjaSword (the ninja-to's own 256 x 1024 colour + ORM, sword_texture.py). The sword is
built on a 'Sword' bone (child of B_R_Hand at the solved handle, work/grip_pose.json, along the grip axis):
straight blade 0.60 m from a square iron guard (tsuba) to a chisel point, grip 0.22 m in a black wrap over grey
diamonds, iron pommel cap; split into an attachment later by tools/split_attachment.py --joint Sword.
Socket bones (non-deforming, children of the hands): 'Socket_RightPalm' / 'Socket_LeftPalm', 3 cm off each palm along
its normal (the left one is the star throw's glow and release). Clips Standing, Walking, Running, Attack,
AttackRanged, Hit, Death, Fidget and Dead (the last Death frame held 1 s); keys at 30 fps, quaternions sign-continuous.
Args: none"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, 'textures')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v6.blend'))
scene = bpy.context.scene; scene.render.fps = 30; scene.render.fps_base = 1
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
me.uv_layers.active = me.uv_layers['UVMap']
for uvl in [u.name for u in me.uv_layers if u.name != 'UVMap']:
    me.uv_layers.remove(me.uv_layers[uvl])
hs = np.zeros(len(me.polygons), np.int32); me.attributes['headset'].data.foreach_get('value', hs)
uvd = me.uv_layers['UVMap'].data
for p in me.polygons:
    du = 0.5 if hs[p.index] else 0.0
    for li in p.loop_indices:
        u, v = uvd[li].uv
        uvd[li].uv = ((u - du) * 2, v * 2)

# ---------------------------------------------------------------- palm sockets
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for s, nm in (('R', 'Socket_RightPalm'), ('L', 'Socket_LeftPalm')):
    eb = rig.data.edit_bones
    wr = eb[f'B_{s}_Hand'].head.copy(); k2 = eb[f'B_{s}_Finger2'].head.copy()
    across = eb[f'B_{s}_Finger1'].head - eb[f'B_{s}_Finger4'].head
    pn = (k2 - wr).cross(across).normalized()
    if pn.y > 0:
        pn = -pn                                                       # the A-pose palms face forward (-Y)
    sp_ = wr + (k2 - wr) * 0.45 + pn * 0.03
    sk = eb.new(nm); sk.head = sp_; sk.tail = sp_ + pn * 0.05; sk.parent = eb[f'B_{s}_Hand']; sk.use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')


# ---------------------------------------------------------------- sword bone and mesh
G = json.load(open(os.path.join(HERE, 'work', 'grip_pose.json')))
SR = json.load(open(os.path.join(T, 'props', 'sword_regions.json')))
Hm = rig.data.bones['B_R_Hand'].matrix_local
c = Hm @ Vector(G['handle_centre_hand_local']); ax = (Hm.to_3x3() @ Vector(G['handle_axis_hand_local'])).normalized()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones.new('Sword'); eb.head = c; eb.tail = c + ax * 0.15; eb.parent = rig.data.edit_bones['B_R_Hand']
_kn = rig.data.bones['B_R_Finger2'].head_local; eb.align_roll((_kn - c) - ax * (_kn - c).dot(ax))
bpy.ops.object.mode_set(mode='OBJECT')
# edge toward the middle-finger knuckle turned by BLADE_ROLL (bar1's rule: the edge leads in the cut)
kn = rig.data.bones['B_R_Finger2'].head_local
side = (kn - c); side = (side - ax * side.dot(ax)).normalized()
BLADE_ROLL = math.radians(float(os.environ.get('BLADE_ROLL', '45')))
side = (side * math.cos(BLADE_ROLL) + ax.cross(side) * math.sin(BLADE_ROLL)).normalized(); flat = ax.cross(side)
verts, faces, uvs = [], [], []


def P(a, s_, f_):
    return tuple(c + ax * a + side * s_ + flat * f_)


def strip_uv(region, n, vs):
    u0, u1 = SR[region]
    return [((u0 + (u1 - u0) * (0.15 + 0.7 * i / max(n - 1, 1))), v) for i, v in zip(range(n), vs)]


def box(a0, a1, w, t, region):
    # closed box along the axis, UVs: each side face spans the region strip, v along the axis (a0..a1 -> 0.02..0.98)
    cs = [(sx, sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    base = len(verts)
    for a in (a0, a1):
        for sx, sy in cs:
            verts.append(P(a, sx * w, sy * t))
    for i in range(4):
        q = (base + i, base + (i + 1) % 4, base + 4 + (i + 1) % 4, base + 4 + i)
        faces.append(q); u0, u1 = SR[region]
        uvs.append([(u0 + 0.1 * (u1 - u0), 0.02), (u0 + 0.9 * (u1 - u0), 0.02), (u0 + 0.9 * (u1 - u0), 0.98), (u0 + 0.1 * (u1 - u0), 0.98)])
    for q in ((base + 3, base + 2, base + 1, base), (base + 4, base + 5, base + 6, base + 7)):
        faces.append(q); u0, u1 = SR[region]; uvs.append([(u0 + 0.3 * (u1 - u0), 0.4), (u0 + 0.7 * (u1 - u0), 0.4), (u0 + 0.7 * (u1 - u0), 0.6), (u0 + 0.3 * (u1 - u0), 0.6)])


GRIP0, GUARD0, GUARD1, TIP = -0.12, 0.10, 0.115, 0.72
# grip: octagonal tube r 1.2 cm (grip_solve R_HANDLE 0.012) with the wrap texture along v
n8 = 8; rings = []
for a in (GRIP0, (GRIP0 + GUARD0) / 2, GUARD0):
    rings.append(len(verts))
    for i in range(n8):
        th = 2 * math.pi * i / n8; verts.append(P(a, 0.012 * math.cos(th), 0.0105 * math.sin(th)))   # R_HANDLE 1.2 cm
for k, (r0, r1) in enumerate(zip(rings[:-1], rings[1:])):
    for i in range(n8):
        faces.append((r0 + i, r0 + (i + 1) % n8, r1 + (i + 1) % n8, r1 + i)); u0, u1 = SR['grip']
        ua = u0 + (u1 - u0) * i / n8; ub = u0 + (u1 - u0) * (i + 1) / n8
        uvs.append([(ua, 0.02 + 0.48 * k), (ub, 0.02 + 0.48 * k), (ub, 0.5 + 0.48 * k), (ua, 0.5 + 0.48 * k)])
box(GRIP0 - 0.012, GRIP0, 0.016, 0.013, 'iron')                 # pommel cap (kashira)
box(GUARD0, GUARD1, 0.042, 0.040, 'iron')                        # square tsuba
box(GUARD1, GUARD1 + 0.02, 0.016, 0.009, 'iron')                 # habaki collar
# blade: straight, flat diamond section (spine thickness 0.55 cm), width 3.0 -> 2.6 cm, chisel point (tanto-like)
L0, L1 = GUARD1 + 0.02, TIP - 0.07
br = []
for t in np.linspace(0, 1, 6):
    a = L0 + (L1 - L0) * t; w = 0.015 - 0.002 * t; th = 0.0028
    br.append(len(verts)); verts.extend([P(a, w, 0), P(a, 0, th), P(a, -w, 0), P(a, 0, -th)])
tip = len(verts); verts.append(P(TIP, 0.008, 0)); verts.append(P(TIP - 0.03, -0.013, 0))   # point, spine end
for k, (r0, r1) in enumerate(zip(br[:-1], br[1:])):
    v0, v1 = 0.02 + 0.85 * k / 5, 0.02 + 0.85 * (k + 1) / 5
    for i in range(4):
        faces.append((r0 + i, r0 + (i + 1) % 4, r1 + (i + 1) % 4, r1 + i))
        reg = 'edge' if i in (0, 3) else 'blade'
        u0, u1 = SR[reg]; uvs.append([(u0 + 0.2 * (u1 - u0), v0), (u0 + 0.8 * (u1 - u0), v0), (u0 + 0.8 * (u1 - u0), v1), (u0 + 0.2 * (u1 - u0), v1)])
r = br[-1]
for tri in ((r + 0, r + 1, tip), (r + 3, r + 0, tip), (r + 1, r + 2, tip + 1), (r + 2, r + 3, tip + 1), (r + 1, tip + 1, tip), (r + 3, tip, tip + 1)):
    faces.append(tri); u0, u1 = SR['edge']; uvs.append([(u0 + 0.3 * (u1 - u0), 0.9), (u0 + 0.7 * (u1 - u0), 0.9), (u0 + 0.5 * (u1 - u0), 0.98)])
start = len(verts)
sm = bpy.data.meshes.new('SwordMesh'); sm.from_pydata(verts, [], faces); sm.update()
uvl = sm.uv_layers.new(name='UVMap').data
for p, uvq in zip(sm.polygons, uvs):
    for li, uv in zip(p.loop_indices, uvq):
        uvl[li].uv = (uv[0], 1.0 - uv[1])
for p in sm.polygons:
    p.use_smooth = False
so = bpy.data.objects.new('SwordTmp', sm); scene.collection.objects.link(so)
so.vertex_groups.new(name='Sword').add(list(range(len(verts))), 1.0, 'REPLACE')
print('SWORD tris', sum(len(f) - 2 for f in faces), 'length m', round(TIP - GRIP0 + 0.012, 3),
      'min face area mm2', round(min(p.area for p in sm.polygons) * 1e6, 3))

# ---------------------------------------------------------------- materials
def material(name, base, normal=None, mr=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(f, cs):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(T, f)); n.image.colorspace_settings.name = cs
        return n
    nt.links.new(tex(base, 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
    if normal:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(normal, 'Non-Color').outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if mr:
        sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(mr, 'Non-Color').outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    else:
        bsdf.inputs['Roughness'].default_value = 0.55; bsdf.inputs['Metallic'].default_value = 0.0
    return m


me.materials.clear()
me.materials.append(material('Ninja_A', 'ninja_basecolor_graded.png', 'ninja_normal_1k.png', 'ninja_mr_1k.png'))
me.materials.append(material('NinjaHead_A', 'ninja_head_basecolor_graded.png', 'ninja_head_normal_1k.png', 'ninja_head_mr_1k.png'))
me.materials.append(material('NinjaSword', 'props/sword_basecolor.png', None, 'props/sword_mr.png'))
me.polygons.foreach_set('material_index', hs.astype(np.int32))
me.update()
print('MATERIALS head faces', int(hs.sum()), 'of', len(me.polygons))
sm.materials.clear()
for m_ in me.materials:
    sm.materials.append(m_)
for p in sm.polygons:
    p.material_index = 2
for o in bpy.data.objects:
    o.select_set(o in (body, so))
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
me = body.data
body.name = body.data.name = 'Ninja'
for at in [a.name for a in body.data.attributes if a.name in ('piece', 'garment', 'finger', 'head', 'orig_co', 'headset', 'fid')]:
    body.data.attributes.remove(body.data.attributes[at])
for ca in [a.name for a in body.data.color_attributes]:
    body.data.color_attributes.remove(body.data.color_attributes[ca])

# ---------------------------------------------------------------- Dead, signs, export
death = bpy.data.actions['Death']; rig.animation_data.action = death
if len(death.slots): rig.animation_data.action_slot = death.slots[0]
scene.frame_set(int(death.frame_range[1]))
held = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy()) for pb in rig.pose.bones}
dead = bpy.data.actions.get('Dead') or bpy.data.actions.new('Dead'); dead.use_fake_user = True
rig.animation_data.action = dead
for f in (0, 30):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion, pb.location = held[pb.name]
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
dead.use_frame_range = True; dead.frame_start, dead.frame_end = 0, 30
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()


def fcurves(action):
    fcs = list(getattr(action, 'fcurves', []) or [])
    if not fcs and hasattr(action, 'layers'):
        fcs = [fc for layer in action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
    return fcs


for act in bpy.data.actions:
    curves = {}
    for fc in fcurves(act):
        if fc.data_path.endswith('rotation_quaternion'):
            curves.setdefault(fc.data_path, {})[fc.array_index] = fc
    for comps in curves.values():
        if len(comps) != 4:
            continue
        keys = [comps[i].keyframe_points for i in range(4)]; prev = None
        for j in range(min(len(k) for k in keys)):
            q = [keys[i][j].co[1] for i in range(4)]
            if prev is not None and sum(a * b for a, b in zip(q, prev)) < 0:
                for i in range(4):
                    keys[i][j].co[1] *= -1; keys[i][j].handle_left[1] *= -1; keys[i][j].handle_right[1] *= -1
                q = [-x for x in q]
            prev = q
        for fc in comps.values():
            fc.update()
KEEP = ('Standing', 'Walking', 'Running', 'Attack', 'AttackRanged', 'Hit', 'Death', 'Dead', 'Fidget')
for a in list(bpy.data.actions):
    if a.name not in KEEP:
        bpy.data.actions.remove(a)
st = bpy.data.actions['Standing']; rig.animation_data.action = st
if len(st.slots): rig.animation_data.action_slot = st.slots[0]
os.makedirs(os.path.join(HERE, 'export'), exist_ok=True)
out = os.path.join(HERE, 'export', 'xeen_ninja_lod0.glb')
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False, export_attributes=False,
                          export_morph=False, export_image_format='AUTO', export_reset_pose_bones=True,
                          export_anim_slide_to_zero=True)
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
co = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
info = {'glb': out, 'tris': sum(len(p.vertices) - 2 for p in body.data.polygons),
        'rest_height_m': float(co[:, 2].max() - co[:, 2].min()),
        'clips': {a.name: [int(x) for x in a.frame_range] for a in bpy.data.actions}}
json.dump(info, open(os.path.join(HERE, 'export', 'export_info.json'), 'w'), indent=1)
print('EXPORTED', json.dumps(info))
