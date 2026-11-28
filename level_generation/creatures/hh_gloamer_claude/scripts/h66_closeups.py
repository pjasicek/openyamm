"""H-66 before/after close-ups: rest pose, one material (graded base colour, normal, ORM roughness) on the whole body,
Cycles with a raking key light, fixed cameras on the head, the shoulder/back and the hand (aimed at rest-pose bone
heads, so both layouts get identical cameras). Args: -- <blend (relative to the project)> <texture dir> <out dir>
Writes <out dir>/<view>.png; scripts/h66_sheet.py pairs the v1 and H-66 renders."""
import bpy, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
blend, tdir, out = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, blend))
tdir = os.path.join(HERE, tdir); out = os.path.join(HERE, out); os.makedirs(out, exist_ok=True)
rig = bpy.data.objects['Gloamer_Rig']; mesh = bpy.data.objects['Gloamer']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = o is not mesh
mat = bpy.data.materials.new('h66'); mat.use_nodes = True; nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def tex(name, cs):
    img = bpy.data.images.load(os.path.join(tdir, name)); img.colorspace_settings.name = cs
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; n.interpolation = 'Linear'; return n


bc = tex('gloamer_basecolor_graded.png', 'sRGB'); nt.links.new(bc.outputs['Color'], bsdf.inputs['Base Color'])
nm = tex('gloamer_normal_1k.png', 'Non-Color'); nmap = nt.nodes.new('ShaderNodeNormalMap')
# the textures/ maps are Meshy's +y-down; prepare_actor_glb.py flips them for the engine: flip green here too
ns = nt.nodes.new('ShaderNodeSeparateColor'); nc = nt.nodes.new('ShaderNodeCombineColor')
ng = nt.nodes.new('ShaderNodeMath'); ng.operation = 'SUBTRACT'; ng.inputs[0].default_value = 1.0
nt.links.new(nm.outputs['Color'], ns.inputs['Color']); nt.links.new(ns.outputs['Green'], ng.inputs[1])
nt.links.new(ns.outputs['Red'], nc.inputs['Red']); nt.links.new(ng.outputs['Value'], nc.inputs['Green'])
nt.links.new(ns.outputs['Blue'], nc.inputs['Blue']); nt.links.new(nc.outputs['Color'], nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
mr = tex('gloamer_mr_1k.png', 'Non-Color'); sep = nt.nodes.new('ShaderNodeSeparateColor')
nt.links.new(mr.outputs['Color'], sep.inputs['Color']); nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
bsdf.inputs['Metallic'].default_value = 0.0
mesh.data.materials.clear(); mesh.data.materials.append(mat)
for p in mesh.data.polygons:
    p.material_index = 0
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64; sc.cycles.use_denoising = False
sc.render.resolution_x = sc.render.resolution_y = 640
sc.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.055, 0.06, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
for name, rot, energy in (('key', (0.9, 0.0, -0.9), 4.0), ('rim', (1.2, 0.0, 2.6), 2.0)):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = energy
    lo = bpy.data.objects.new(name, ld); lo.rotation_euler = rot; sc.collection.objects.link(lo)
cd = bpy.data.cameras.new('c'); cd.lens = 70
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam


def bone(name):
    return rig.matrix_world @ rig.data.bones[name].head_local


views = {
    'head': (bone('B_Head'), Vector((0.35, -0.55, 0.12)), 0.75),
    'back': ((bone('B_Spine') + bone('B_Neck')) * 0.5, Vector((-0.45, 0.6, 0.35)), 1.05),
    'hand': (bone('B_R_Hand') if 'B_R_Hand' in rig.data.bones else bone('B_R_Forearm'), Vector((-0.4, -0.6, 0.1)), 0.8),
}
for view, (target, offset, dist) in views.items():
    loc = target + offset.normalized() * dist
    d = (target - loc).normalized()
    cam.matrix_world = Matrix.Translation(loc) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    sc.render.filepath = os.path.join(out, f'{view}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', view)
