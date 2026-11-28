"""Lay out each assembled chest part in Blender, keeping the Meshy surface coordinates for the paint transfer.
Usage: blender -b --python chest_atlas.py -- <part> (hh_hoard_gizzard, hh_hoard_gizzard_lid, ...) [--repack]"""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys

import bpy
import numpy as np

KIT = Path(__file__).resolve().parents[1]
SHARED = KIT.parents[1] / 'creatures/claude_shared'
sys.path.insert(0, str(SHARED))
sys.path.insert(0, str(SHARED / 'floor'))
import uv_atlas
from glb_pose import Glb

name = sys.argv[sys.argv.index('--') + 1]
work = KIT / 'work' / name.removesuffix('_lid') / name
work.mkdir(exist_ok=True, parents=True)
source = Glb(work / 'assembled.glb')
areas = []
for primitive in source.json['meshes'][0]['primitives']:
    attributes = primitive['attributes']
    index = source.accessor(primitive['indices']).astype(int).reshape(-1, 3)
    pos = source.accessor(attributes['POSITION'])[index]
    normal = source.accessor(attributes['NORMAL'])[index]
    uv = (source.accessor(attributes['TEXCOORD_0'])[index] if 'TEXCOORD_0' in attributes
          else np.zeros((len(index), 3, 2)))
    mat = np.full((len(index), 3, 1), primitive['material'])
    areas.append(np.concatenate([pos, normal, uv, mat], axis=-1))
source_corners = np.concatenate(areas)
pos = source_corners[:, :, :3]
area = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1)
source_corners = source_corners[area > 2e-10]
pos = source_corners[:, :, :3]
vertices, index = np.unique(np.round(pos.reshape(-1, 3), 5), axis=0, return_inverse=True)
index = index.reshape(-1, 3)
keep = (index[:, 0] != index[:, 1]) & (index[:, 0] != index[:, 2]) & (index[:, 1] != index[:, 2])
index, source_corners = index[keep], source_corners[keep]
vertices = vertices[:, [0, 2, 1]] * [1, -1, 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bpy.data.meshes.new(name)
mesh.from_pydata(vertices.tolist(), [], index.tolist())
mesh.update()
obj = bpy.data.objects.new(name, mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
for label, column in [('donor_u', 6), ('donor_v', 7), ('donor_nx', 3), ('donor_ny', 4), ('donor_nz', 5)]:
    attr = mesh.attributes.new(label, 'FLOAT', 'CORNER')
    attr.data.foreach_set('value', source_corners[:, :, column].ravel().astype(np.float32))
attribute = mesh.attributes.new('donor_part', 'INT', 'FACE')
attribute.data.foreach_set('value', source_corners[:, 0, 8].astype(np.int32))
for p in mesh.polygons:
    p.use_smooth = True
mesh.uv_layers.new(name='UVMap')
layout = KIT / 'source' / (name + '_partuv_v1.npz')
source_hash = sha256(np.ascontiguousarray(source_corners, dtype='<f4').tobytes()).hexdigest()
lock = layout.exists() and '--repack' not in sys.argv
if not lock:
    report = uv_atlas.unwrap(obj, margin_px=2, size=2048, packer='xatlas', weld=0, cut_closed=True,
                             merge_below=24, max_stretch=1.45, retry_stretch=1.65)
    assert report['charts_used'] == 'partuv' and not report['fallbacks'], report
corners = np.asarray([p.vertices[:] for p in mesh.polygons])
xyz = np.asarray([v.co[:] for v in mesh.vertices])[corners]
if lock:
    saved = np.load(layout)
    if str(saved['source_sha256']) != source_hash:
        raise ValueError(f'{layout.name}: fitted surfaces changed; pass --repack to lay out the new geometry.')
    packed = saved['uv']
else:
    uv = np.asarray([item.uv[:] for item in mesh.uv_layers.active.data]).reshape(-1, 3, 2)
    np.savez(work / 'charts.npz', xyz=xyz, tri=corners, uv=uv)
    subprocess.run([uv_atlas.SPARROW_PY, '-I', KIT/'scripts/repack_fragments.py', work/'charts.npz',
                    work/'packed.npz'], check=True)
    packed = np.load(work/'packed.npz')['uv']
    np.savez_compressed(layout, uv=packed, source_sha256=source_hash)
assert len(packed) == len(corners)
mesh.uv_layers.active.data.foreach_set('uv', packed.ravel().astype(np.float32))
def corner_data(name):
    return np.asarray([v.value for v in mesh.attributes[name].data])

old = np.column_stack([corner_data('donor_u'), corner_data('donor_v')]).reshape(-1, 3, 2)
normals = np.column_stack([corner_data('donor_nx'), corner_data('donor_ny'), corner_data('donor_nz')])
normals = normals[:, [0, 2, 1]] * [1, -1, 1]
mesh.normals_split_custom_set(normals.tolist())
mat = corner_data('donor_part').astype(int)
packed[:, :, 1] = 1 - packed[:, :, 1]
np.savez(work/'transfer.npz', xyz=xyz, tri=corners, uv=packed, old=old, material=mat)
for label in ('donor_u', 'donor_v', 'donor_nx', 'donor_ny', 'donor_nz', 'donor_part'):
    mesh.attributes.remove(mesh.attributes[label])
obj.name = 'LOD0'
bpy.ops.wm.save_as_mainfile(filepath=str(work/'part.blend'))
print('REPACKED', name, len(mat), 'faces')
