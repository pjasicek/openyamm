"""Export the Gloamer master (work/uv.blend): the old body and head materials become one material GloamerSkin_A on the
graded shared paint, the pore patches GloamerPores_A on the same maps; every clip sampled at 30 Hz (the source clock;
scripts/restore_motion.py later puts the exact source keys back). Args: -- <out.glb>"""
import bpy, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, 'textures')
out = os.path.join(HERE, sys.argv[sys.argv.index('--') + 1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'uv.blend'))
mesh = bpy.data.objects['Gloamer']; rig = bpy.data.objects['Gloamer_Rig']


def material(name, color, normal, mr):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def tex(path, cs):
        img = bpy.data.images.load(path, check_existing=True); img.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; return n
    bc = tex(color, 'sRGB'); nt.links.new(bc.outputs['Color'], bsdf.inputs['Base Color'])
    nm = tex(normal, 'Non-Color'); nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nm.outputs['Color'], nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    m = tex(mr, 'Non-Color'); sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(m.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    return mat


old = [m.name for m in mesh.data.materials]
pores_old = old.index('GloamerPores_A')
pores_faces = [p.index for p in mesh.data.polygons if p.material_index == pores_old]
maps = (os.path.join(T, 'gloamer_basecolor_graded.png'), os.path.join(T, 'gloamer_normal_1k.png'),
        os.path.join(T, 'gloamer_mr_1k.png'))
mesh.data.materials.clear()
mesh.data.materials.append(material('GloamerSkin_A', *maps))
mesh.data.materials.append(material('GloamerPores_A', *maps))
pf = set(pores_faces)
for p in mesh.data.polygons:
    p.material_index = 1 if p.index in pf else 0
print('MATERIALS skin', len(mesh.data.polygons) - len(pf), 'pores', len(pf))
sc = bpy.context.scene
sample_fps = 30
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
                            coordinate.x = nearest if abs(frame - nearest) < 1e-3 else frame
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
