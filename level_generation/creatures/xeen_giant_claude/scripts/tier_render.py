"""Rest-pose textured renders of every tier (work/tier_<variant>_<material>.png from tier_bake.py) on the UV master
(work/rig_v6.blend) with both hooks, front and three-quarter, Eevee-free Workbench texture shading.
Writes review/tiers_<variant>_<view>.png. Args: none"""
import bpy, os, sys, json
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v6.blend'))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
scene = bpy.context.scene
rig.animation_data_create(); st = bpy.data.actions['Standing']; rig.animation_data.action = st
if len(st.slots): rig.animation_data.action_slot = st.slots[0]
scene.frame_set(0)
hs = np.zeros(len(me.polygons), np.int32); me.attributes['headset'].data.foreach_get('value', hs)
uvd = me.uv_layers['UVMap'].data
for p in me.polygons:
    du = 0.5 if hs[p.index] else 0.0
    for li in p.loop_indices:
        u, v = uvd[li].uv; uvd[li].uv = ((u - du) * 2, v * 2)
def mat(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(img); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); return m
HK = json.load(open(os.path.join(HERE, 'work', 'hooks.json')))
with bpy.data.libraries.load(os.path.join(HERE, 'work', 'hook.blend'), link=False) as (s_, d_):
    d_.meshes = ['HookMesh']
hm = mat('hookm', os.path.join(HERE, 'textures', 'hook_basecolor.png'))
for s in 'RL':
    o = bpy.data.objects.new('hook' + s, d_.meshes[0]); scene.collection.objects.link(o)
    o.data.materials.clear(); o.data.materials.append(hm)
    o.matrix_world = rig.matrix_world @ rig.pose.bones[f'B_{s}_Hand'].matrix @ Matrix(HK[s]['prop_to_hand'])
scene.render.engine = 'BLENDER_WORKBENCH'; scene.display.shading.light = 'STUDIO'; scene.display.shading.color_type = 'TEXTURE'
scene.world = bpy.data.worlds.new('w'); scene.world.color = (0.35, 0.38, 0.42)
for v in (os.environ['TIERS'].split(',') if os.environ.get('TIERS') else json.load(open(os.path.join(HERE, 'textures', 'giant_ramps.json')))['variants']):
    me.materials.clear()
    me.materials.append(mat('b_' + v, os.path.join(HERE, 'work', f'tier_{v}_Giant_A.png')))
    me.materials.append(mat('h_' + v, os.path.join(HERE, 'work', f'tier_{v}_GiantHead_A.png')))
    me.polygons.foreach_set('material_index', hs); me.update()
    common.render_views(os.path.join(HERE, 'review', f'tiers_{v}'), 1.05, 2.4, views=('front', 'three_quarter', 'back'), resolution=(420, 600))
    print('TIERRENDER', v)
