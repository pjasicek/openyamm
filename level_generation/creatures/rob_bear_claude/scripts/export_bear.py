"""Bear textured export with every clip: material BearBody (base colour 2K, normal 2K, metal/roughness 1K from
compose_bear.py), the rig and its actions (Standing, Fidget, Walking, Running, AttackMelee, Hit, Death, Dead). Model
z = 0 (glTF y = 0) is the floor. The UV blend is opened read-only (never saved).

    export_bear.py -- <uv.blend> <out glb> [anim.blend: take every action from it instead of the uv blend's own]
"""
import bpy
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
CLIPS = ('Standing', 'Fidget', 'Walking', 'Running', 'AttackMelee', 'Hit', 'Death', 'Dead')
bpy.ops.wm.open_mainfile(filepath=SRC)
TX = os.path.join(HERE, 'textures')
mesh = bpy.data.objects['Bear']
rig = bpy.data.objects['Bear_Rig']
me = mesh.data
if len(argv) > 2:
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    with bpy.data.libraries.load(argv[2]) as (src, dst):
        dst.actions = [a for a in src.actions if a in CLIPS]
for a in list(bpy.data.actions):
    if a.name not in CLIPS:
        bpy.data.actions.remove(a)
    else:
        a.use_fake_user = True
assert sorted(a.name for a in bpy.data.actions) == sorted(CLIPS), sorted(a.name for a in bpy.data.actions)
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
for o in list(bpy.data.objects):
    if o not in (mesh, rig):
        bpy.data.objects.remove(o)


def material(name, base, normal, mr):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(fname, cs):
        img = bpy.data.images.load(os.path.join(TX, fname), check_existing=True)
        img.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = img
        return n
    nt.links.new(tex(base, 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(tex(normal, 'Non-Color').outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex(mr, 'Non-Color').outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    return mat


me.materials.clear()
me.materials.append(material('BearBody', 'bear_basecolor.png', 'bear_normal.png', 'bear_metal_rough.png'))
for p in me.polygons:
    p.material_index = 0
    p.use_smooth = True
# anim_bear.py keys every clip at 48 Hz; the exporter turns frames into seconds with the scene rate
bpy.context.scene.render.fps = int(os.environ.get('BEAR_CLIP_FPS', '48'))
bpy.context.scene.render.fps_base = 1
for o in bpy.data.objects:
    o.select_set(o in (mesh, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_image_format='AUTO', export_attributes=False, export_morph=False,
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
print('EXPORTED', OUT, len(me.polygons), sorted(a.name for a in bpy.data.actions))
