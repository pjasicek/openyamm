"""Export a hound master (the hide on the graded shared paint, the mouth glow joined in as material MawGlow, every
clip at its original 60 Hz). Args: -- <master.blend> <material name> <out.glb>  (work/uv.blend HoundHide_A export/hh_hound_lod0.glb
or work/cerberus.blend CerbHide_A export/hh_cerberus_lod0.glb)"""
import bpy, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, 'textures')
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
blend, matname, out = a[0], a[1], os.path.join(HERE, a[2])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, blend))
mesh = bpy.data.objects.get('Hound') or bpy.data.objects['Cerberus']; rig = bpy.data.objects['Hound_Rig']
glow = bpy.data.objects['MawGlow']


def material(name, color, normal=None, mr=None, rough=None):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(path, cs):
        img = bpy.data.images.load(path, check_existing=False); img.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; return n
    bc = tex(color, 'sRGB'); nt.links.new(bc.outputs['Color'], bsdf.inputs['Base Color'])
    if normal:
        nm = tex(normal, 'Non-Color'); nmap = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(nm.outputs['Color'], nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    if mr:
        m = tex(mr, 'Non-Color'); sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(m.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    else:
        bsdf.inputs['Roughness'].default_value = rough; bsdf.inputs['Metallic'].default_value = 0.0
    return mat


mesh.data.materials.clear()
mesh.data.materials.append(material(matname, os.path.join(T, 'hound_basecolor_graded.png'),
                                    os.path.join(T, 'hound_normal_1k.png'), os.path.join(T, 'hound_mr_1k.png')))
gm = bpy.data.materials.new('MawGlow'); gm.use_nodes = True
gb = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
gb.inputs['Base Color'].default_value = (0, 0, 0, 1); gb.inputs['Roughness'].default_value = 1.0
glow.data.materials.clear(); glow.data.materials.append(gm)
for o in bpy.data.objects: o.select_set(o in (mesh, glow))
bpy.context.view_layer.objects.active = mesh
bpy.ops.object.join()
print('JOINED tris', len(mesh.data.polygons), [m.name for m in mesh.data.materials])
sc = bpy.context.scene
# The importer expressed the source's 60 Hz motion on this blend's 24 fps timeline. Rescale
# every key and handle with the clock so the native attack impact and original gait stay aligned.
sample_fps = 60
factor = sample_fps / (sc.render.fps / sc.render.fps_base)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        for coordinate in (key.co, key.handle_left, key.handle_right):
                            frame = coordinate.x * factor
                            nearest = round(frame)
                            coordinate.x = nearest if abs(frame - nearest) < 1e-4 else frame
                    curve.update()
    if action.use_frame_range:
        action.frame_end *= factor
        action.frame_start *= factor
sc.render.fps = sample_fps
sc.render.fps_base = 1
rig.animation_data.action = bpy.data.actions['Standing']
if len(getattr(bpy.data.actions['Standing'], 'slots', [])):
    rig.animation_data.action_slot = bpy.data.actions['Standing'].slots[0]
sc.frame_set(0)
for o in bpy.data.objects:
    o.select_set(o in (mesh, rig))
bpy.context.view_layer.objects.active = rig
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_image_format='AUTO',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True, export_def_bones=False)
print('EXPORTED', out)
