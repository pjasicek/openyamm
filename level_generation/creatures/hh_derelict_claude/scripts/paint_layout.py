"""Unwrap a grafted machine for paint without welding or changing its skinned runtime vertices."""

import json
from pathlib import Path
import sys

import bpy
import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'claude_shared'))
import uv_atlas

MODELS = {'custodian': ('cust', 'Custodian'), 'drone': ('drone', 'HDR'), 'sentinel': ('sentinel', 'Sentinel')}
args = sys.argv[sys.argv.index('--') + 1 :]
model, layout = args
key, object_name = MODELS[model]
work = PROJECT / 'work' / layout
if work.exists():
    raise RuntimeError(f'{layout} already exists. A paid paint may use these UVs.')
work.mkdir()
bpy.ops.wm.open_mainfile(filepath=str(PROJECT / 'work' / (key + '_grafted.blend')))
body = bpy.data.objects[object_name]
mesh = body.data
if any(len(face.vertices) != 3 for face in mesh.polygons):
    raise ValueError(f'{body.name} is not triangulated')
for rig in (obj for obj in bpy.data.objects if obj.type == 'ARMATURE'):
    rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
bpy.context.view_layer.update()

# Original GLB seams split coincident vertices. Weld positions on the UV proxy only, and never across bones.
coords = np.asarray([v.co[:] for v in mesh.vertices])
bone_ids = np.asarray([max(v.groups, key=lambda group: group.weight).group for v in mesh.vertices])
joint_positions = np.column_stack((np.round(coords, 5), bone_ids))
_, original, welded = np.unique(joint_positions, axis=0, return_index=True, return_inverse=True)
faces = np.asarray([face.vertices[:] for face in mesh.polygons])
proxy_mesh = bpy.data.meshes.new('Derelict paint projection')
proxy_mesh.from_pydata(coords[original].tolist(), [], welded[faces].tolist())
proxy_mesh.update()
proxy = bpy.data.objects.new('Derelict paint projection', proxy_mesh)
bpy.context.scene.collection.objects.link(proxy)
proxy.matrix_world = body.matrix_world.copy()
for obj in bpy.context.scene.objects:
    obj.select_set(obj == proxy)
bpy.context.view_layer.objects.active = proxy
for face in proxy_mesh.polygons:
    face.use_smooth = True

# The Sentinel's narrow joint housings need a looser initial cut and merge than the round drone cases.
options = (
    dict(
        merge_below=28,
        partuv_threshold=1.38,
        max_stretch=1.48,
        retry_stretch=1.6,
        seam_stretch=1.45,
        seam_pairs=130,
    )
    if model == 'sentinel'
    else {}
)
report = uv_atlas.unwrap(proxy, size=2048, weld=0, **options)
(work / 'layout.json').write_text(json.dumps(report, indent=2) + '\n')
uv_loops = np.zeros((len(proxy_mesh.loops), 2), np.float32)
proxy_mesh.uv_layers['UVMap'].data.foreach_get('uv', uv_loops.ravel())
if len(mesh.polygons) != len(proxy_mesh.polygons):
    raise ValueError('UV projection changed the triangle list')
uv = np.asarray([uv_loops[list(face.loop_indices)] for face in proxy_mesh.polygons])
for layer in list(mesh.uv_layers):
    mesh.uv_layers.remove(layer)
native_uv = mesh.uv_layers.new(name='UVMap')
corners = np.asarray([face.loop_indices[:] for face in mesh.polygons])
owner_uv = np.zeros((len(mesh.loops), 2), np.float32)
owner_uv[corners] = uv
native_uv.data.foreach_set('uv', owner_uv.ravel())
# Copy texture seams to split normals without changing the skin or the material IDs used to identify lenses and grafts.
edges = {tuple(sorted(edge.vertices)) for edge in proxy_mesh.edges if edge.use_seam or edge.use_edge_sharp}
for edge in mesh.edges:
    if tuple(sorted(welded[list(edge.vertices)])) in edges:
        edge.use_seam = edge.use_edge_sharp = True

graft = np.zeros(len(mesh.polygons), np.int32)
mesh.attributes['graft'].data.foreach_get('value', graft)
kind = np.asarray([mesh.materials[p.material_index].name for p in mesh.polygons])
gltf_uv = uv.copy()
gltf_uv[..., 1] = 1 - gltf_uv[..., 1]
world = np.asarray(body.matrix_world)
xyz = coords @ world[:3, :3].T + world[:3, 3]
np.savez_compressed(
    work / 'layout.npz', uv=gltf_uv, xyz=xyz[faces], tri=welded[faces], graft=graft, material=kind
)

# One neutral material makes the entire old casing and every graft share one paint.
proxy_mesh.materials.clear()
for face in proxy_mesh.polygons:
    face.material_index = 0
material = bpy.data.materials.new('Derelict paint')
material.diffuse_color = (0.48, 0.48, 0.50, 1)
proxy_mesh.materials.append(material)
for obj in bpy.context.scene.objects:
    obj.select_set(obj == proxy)
bpy.context.view_layer.objects.active = proxy
bpy.ops.export_scene.gltf(
    filepath=str(work / 'paint.glb'),
    use_selection=True,
    export_format='GLB',
    export_animations=False,
    export_extras=False,
    export_skins=False,
)
bpy.data.objects.remove(proxy, do_unlink=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
print('LOCKED', model, len(mesh.polygons), work)
