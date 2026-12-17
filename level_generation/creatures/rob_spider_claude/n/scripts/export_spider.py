"""Spider textured export with every clip: material SpiderBase (region_variants.py makes Spider_A/B/C; base colour 2K, normal 1K, metal-rough 1K), the rig and
its actions (Standing, Fidget, Attack, Hit, Death, Dead, Walk2, Run2, Sprint). Model y = 0 is the floor.
Args: <uv tag> <out glb> [anim tag: take every action from work/anim_<tag>.blend instead of the uv blend's own]"""
import bpy, os, sys

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TAG, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'uv_{TAG}.blend'))
TX = os.path.join(N, 'textures')
mesh = bpy.data.objects['Spider']; rig = bpy.data.objects['Spider_Rig']; me = mesh.data
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abd_variant
abd_variant.apply(mesh, rig, os.environ.get('ABD', ''))   # big-abdomen variant (rob_spider_widow)
if len(argv) > 2:
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    with bpy.data.libraries.load(os.path.join(N, "work", f"anim_{argv[2]}.blend")) as (src, dst):
        dst.actions = [a for a in src.actions if not a.startswith("SRC_")]
    for a in bpy.data.actions:
        a.use_fake_user = True
    print("ACTIONS from", argv[2], sorted(a.name for a in bpy.data.actions))
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
for o in list(bpy.data.objects):
    if o not in (mesh, rig):
        bpy.data.objects.remove(o)


def material(name, base, normal, mr):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; mat.use_backface_culling = True
    nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(fname, cs):
        img = bpy.data.images.load(os.path.join(TX, fname), check_existing=True); img.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; return n
    nt.links.new(tex(base, 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(tex(normal, 'Non-Color').outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex(mr, 'Non-Color').outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    return mat


me.materials.clear()
me.materials.append(material('SpiderBase', 'spider_basecolor.png', 'spider_normal_1k.png', 'spider_metal_rough_1k.png'))
for p in me.polygons:
    p.material_index = 0
    p.use_smooth = True
for o in bpy.data.objects:
    o.select_set(o in (mesh, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_image_format='AUTO', export_attributes=False, export_morph=False,
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
print('EXPORTED', OUT, len(me.polygons), sorted(a.name for a in bpy.data.actions))
