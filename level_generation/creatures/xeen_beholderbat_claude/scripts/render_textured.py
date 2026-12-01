"""Textured EEVEE renders of the Beholder Bat from work/anim_v1.blend (nothing saved). Base colour from
textures/<base> (default beholderbat_basecolor_graded.png, else the ungraded one), normal map if present.
Usage: render_textured.py <prefix> [base png] -> review/_<prefix>_<shot>.png (join with join_any.py)"""
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(HERE, 'textures')
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'anim_v1.blend'))
a = sys.argv[sys.argv.index('--') + 1:]
PRE = a[0]
base = a[1] if len(a) > 1 else ('beholderbat_basecolor_graded.png' if os.path.exists(os.path.join(T, 'beholderbat_basecolor_graded.png')) else 'beholderbat_basecolor.png')
mesh = bpy.data.objects['Bat']; rig = bpy.data.objects['Bat_Rig']
mat = bpy.data.materials.new('Bat'); mat.use_nodes = True; nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def tex(name, cs):
    img = bpy.data.images.load(os.path.join(T, name), check_existing=False); img.colorspace_settings.name = cs
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; return n


nt.links.new(tex(base, 'sRGB').outputs['Color'], bsdf.inputs['Base Color'])
if os.path.exists(os.path.join(T, 'beholderbat_normal_1k.png')):
    nm = tex('beholderbat_normal_1k.png', 'Non-Color'); nmap = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(nm.outputs['Color'], nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
mr = tex('beholderbat_mr_1k.png', 'Non-Color'); s2 = nt.nodes.new('ShaderNodeSeparateColor')
nt.links.new(mr.outputs['Color'], s2.inputs['Color']); nt.links.new(s2.outputs['Green'], bsdf.inputs['Roughness'])
bsdf.inputs['Metallic'].default_value = 0.0
mesh.data.materials.clear(); mesh.data.materials.append(mat)
sc = bpy.context.scene
for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try:
        sc.render.engine = engine; break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y = 560, 440
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.12, 0.12, 0.14, 1); bg.inputs['Strength'].default_value = 0.7
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(-30))
C.floor_grid()
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 50
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam


def shot(name, action, t, azim_deg, dist=4.0, eye=1.0, target_z=0.4, lens=50):
    act = bpy.data.actions[action]; rig.animation_data.action = act
    if len(getattr(act, 'slots', [])):
        rig.animation_data.action_slot = act.slots[0]
    sc.frame_set(int(round(t * 30)) + 1)
    az = math.radians(azim_deg)
    loc = Vector((dist * math.sin(az), -dist * math.cos(az), eye))
    cam.matrix_world = C.look(loc, (0, 0, target_z)); cam_d.lens = lens
    sc.render.filepath = os.path.join(HERE, 'review', f'_{PRE}_{name}.png')
    bpy.ops.render.render(write_still=True)


shot('front', 'Standing', 0.0, 0)
shot('quarter', 'Standing', 0.4, 35)
shot('side', 'Standing', 0.2, 90)
shot('back', 'Standing', 0.0, 180)
shot('close', 'Standing', 0.0, 12, dist=1.6, eye=0.6, target_z=0.42, lens=55)
shot('ranged', 'AttackRanged', 0.62, 15)
shot('down', 'Standing', 0.3, 20)
shot('dead', 'Dead', 0.5, 30, eye=1.6, target_z=0.1)
print('RENDERED')
