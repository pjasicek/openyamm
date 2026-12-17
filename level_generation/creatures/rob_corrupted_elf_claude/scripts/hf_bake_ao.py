"""Head-fix lane (Blender, Cycles CPU): short-range AO of the new head layout (the head shell alone: one map for all
tiers) and of tier A's hair layout (hair + ears, the head shell as an extra occluder), bind pose, 1024.
Args after --: head=<head_w npz> hair=<hairears_w npz> uv=<dir with uv_head.npz, uv_hair.npz> out=<dir>
[reach=0.012] [size=1024]  ->  <out>/ao_head_1k.png, <out>/ao_hair_1k.png"""
import os
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
opt = dict(x.split('=', 1) for x in argv)
reach = float(opt.get('reach', 0.012))
size = int(opt.get('size', 1024))
os.makedirs(opt['out'], exist_ok=True)


def mesh(name, P, T, uv):
    B = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(B.tolist(), [], T.tolist())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    if uv is not None:
        layer = me.uv_layers.new(name='UVMap')
        u = uv.copy()
        u[..., 1] = 1 - u[..., 1]
        loops = np.zeros((len(me.loops), 2), np.float32)
        for p in me.polygons:
            loops[list(p.loop_indices)] = u[p.index]
        layer.data.foreach_set('uv', loops.ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bake(target, out):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 96
    sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = reach
    img = bpy.data.images.new('ao_' + target.name, size, size, alpha=False, float_buffer=False)
    mat = bpy.data.materials.new('bake_' + target.name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    mat.node_tree.nodes.active = node
    target.data.materials.append(mat)
    for o in bpy.data.objects:
        o.select_set(o == target)
    bpy.context.view_layer.objects.active = target
    sc.render.bake.margin = 8
    sc.render.bake.use_selected_to_active = False
    bpy.ops.object.bake(type='AO')
    img.filepath_raw = out
    img.file_format = 'PNG'
    img.save()
    print('BAKED', out)


h = np.load(opt['head'])
r = np.load(opt['hair'])
uh = np.load(os.path.join(opt['uv'], 'uv_head.npz'))['uv']
ur = np.load(os.path.join(opt['uv'], 'uv_hair.npz'))['uv']
bpy.ops.wm.read_factory_settings(use_empty=True)
head = mesh('head', h['P'].astype(float), h['T'].astype(int), uh)
bake(head, os.path.join(opt['out'], 'ao_head_1k.png'))
hair = mesh('hair', r['P'].astype(float), r['T'].astype(int), ur)
bake(hair, os.path.join(opt['out'], 'ao_hair_1k.png'))
print('HF_AO DONE')
