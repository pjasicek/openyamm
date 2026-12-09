"""C-07 Arborist: the UV layout of the rig's bind pose (kr_shared/rigid_layout.py). The rig is written by rig.py
without Blender, so this first builds a .blend from the untextured rig GLB: one triangulated mesh `Arborist_Body` in
the GLB's face order (the body primitive, then the eye's), its vertices weighted to their one bone, materials
`Arborist` (painted) and `Arborist_Eye` (the flat cyan lens, left out of the paint). rig.py later reads the layout's
UVs in this same face order.

    kr_shared/bl.sh kr_arborist_claude layout.py <rig glb> <layout name>

Never re-run a layout a paint used (rigid_layout refuses an existing name).
"""
import sys
from pathlib import Path

import bpy
import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
sys.path.insert(0, str(PROJECT.parent / 'claude_shared/floor'))
import glb_pose  # noqa: E402
import rigid_layout  # noqa: E402

rig_path, layout = sys.argv[sys.argv.index('--') + 1:][:2]
glb = glb_pose.Glb(rig_path)
document = glb.json
joint_names = [document['nodes'][j]['name'] for j in document['skins'][0]['joints']]
points, faces, bones, materials, offset = [], [], [], [], 0
for primitive in document['meshes'][0]['primitives']:
    p = glb.accessor(primitive['attributes']['POSITION']).astype(np.float64)
    t = glb.accessor(primitive['indices']).astype(np.int64).reshape(-1, 3)
    points.append(p)
    faces.append(t + offset)
    bones.append(glb.accessor(primitive['attributes']['JOINTS_0'])[:, 0].astype(np.int64))
    materials.append(np.full(len(t), primitive['material']))
    offset += len(p)
points, faces = np.concatenate(points), np.concatenate(faces)
bones, materials = np.concatenate(bones), np.concatenate(materials)
blender = np.stack((points[:, 0], -points[:, 2], points[:, 1]), axis=1)      # glTF y up -> Blender z up

bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bpy.data.meshes.new('Arborist_Body')
mesh.from_pydata(blender.tolist(), [], faces.tolist())
mesh.update()
if len(mesh.polygons) != len(faces):
    raise ValueError(f'mesh has {len(mesh.polygons)} faces, the GLB {len(faces)}')
body = bpy.data.objects.new('Arborist_Body', mesh)
bpy.context.scene.collection.objects.link(body)
for name in (document['materials'][0]['name'], document['materials'][1]['name']):
    mesh.materials.append(bpy.data.materials.new(name))
mesh.polygons.foreach_set('material_index', materials.astype(np.int32))
for index in sorted(set(bones.tolist())):
    group = body.vertex_groups.new(name=joint_names[index])
    group.add([int(i) for i in np.flatnonzero(bones == index)], 1.0, 'REPLACE')
source = PROJECT / 'work' / 'layout_src'
source.mkdir(parents=True, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(source / f'{layout}.blend'))
# layout_v1 (head x 1.4, merge_below 12) failed the gate: spread 1.45 (the head factor) and 10.3 % of the surface on
# islands under 8 triangles (188 closed pieces of 8-20 triangles cut open); v2 merges more, one density.
# layout_v2 (merge_below 24) failed the same way (fragments 10.3 %, 558 islands): the 201 pieces of under 24 triangles
# (1-2 cm chips and tufts on the upper body) cannot merge with anything. v3 takes them out of the paint: each samples
# the paint of the surface it sits on (rigid_layout's sample_small).
OPTIONS = {'layout_v1': {'cut_closed': True, 'head_groups': ('B_Head',), 'head_factor': 1.4},
           'layout_v2': {'cut_closed': True, 'merge_below': 24},
           'layout_v3': {'cut_closed': True, 'sample_small': 24}}
rigid_layout.main(PROJECT, source / f'{layout}.blend', layout, 'Arborist_Body', ('Arborist',),
                  OPTIONS[layout])
