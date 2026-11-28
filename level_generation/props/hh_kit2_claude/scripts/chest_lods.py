"""Build the distance meshes from each fitted, unwrapped LOD0 without changing its origin or texture coordinates."""
import sys
from pathlib import Path

import bpy
import numpy as np

kit = Path(__file__).resolve().parents[1]
name = sys.argv[sys.argv.index('--') + 1]
work = kit / 'work' / name.removesuffix('_lid') / name
bpy.ops.wm.open_mainfile(filepath=str(work / 'part.blend'))
base = bpy.data.objects['LOD0']
base.name = name
base.data.name = name
mesh = base.data
source = np.load(work / 'transfer.npz')
target = mesh.uv_layers.active.name

def tangent_basis(layer):
    mesh.calc_tangents(uvmap=layer)
    t = np.empty(len(mesh.loops) * 3, np.float32)
    n = np.empty_like(t)
    sign = np.empty(len(mesh.loops), np.float32)
    mesh.loops.foreach_get('tangent', t)
    mesh.corner_normals.foreach_get('vector', n)
    mesh.loops.foreach_get('bitangent_sign', sign)
    t, n = t.reshape(-1, 3), n.reshape(-1, 3)
    return np.stack([t, np.cross(n, t) * sign[:, None], n], axis=-2).reshape(-1, 3, 3, 3)

receiver = tangent_basis(target)
old = source['old'].copy()
old[source['material'] > 1] = source['uv'][source['material'] > 1]
old[:, :, 1] = 1 - old[:, :, 1]
donor = mesh.uv_layers.new(name='MeshySource', do_init=False)
donor.data.foreach_set('uv', old.ravel().astype(np.float32))
sender = tangent_basis(donor.name)
np.savez(work / 'tangents.npz', donor=sender, receiver=receiver)
mesh.uv_layers.remove(donor)
mesh.uv_layers.active = mesh.uv_layers[target]
mesh.uv_layers[target].active_render = True
for level, ratio in enumerate((.5, .25, .12), start=1):
    obj = base.copy()
    obj.data = base.data.copy()
    obj.name = f'{name}_LOD{level}'
    obj.data.name = obj.name
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    reduce = obj.modifiers.new('Distance reduction', 'DECIMATE')
    reduce.ratio = ratio
    reduce.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=reduce.name)
bpy.ops.export_scene.gltf(filepath=str(work / 'geometry.glb'), export_materials='NONE', export_texcoords=True,
                          export_normals=True, export_tangents=True, export_attributes=False, export_animations=False, export_yup=True)
