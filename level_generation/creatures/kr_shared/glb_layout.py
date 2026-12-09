"""The UV layout of a body whose rig is written without Blender (lane C: numpy rigs such as C-07's and C-08's), run
inside Blender from a project's scripts/layout.py:

    import glb_layout; glb_layout.main(project, rig_glb, layout, mesh_name, painted, primitives, options)

Builds a .blend from the GLB's first mesh: one triangulated mesh `mesh_name` from the listed primitives in that order
(faces in the GLB's order, so the project's rig script reads the layout's UVs back in the same order), each vertex
weighted to its one joint, each primitive's material by name; then kr_shared/rigid_layout.py lays out the faces whose
material is in `painted` (the others collapse to one UV point). Writes <project>/work/layout_src/<layout>.blend and
everything rigid_layout writes in <project>/work/<layout>/.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'claude_shared/floor'))
import glb_pose  # noqa: E402
import rigid_layout  # noqa: E402


def main(project, rig_glb, layout, mesh_name, painted, primitives, options):
    project = Path(project)
    glb = glb_pose.Glb(rig_glb)
    document = glb.json
    joint_names = [document['nodes'][j]['name'] for j in document['skins'][0]['joints']]
    points, faces, bones, materials, names, offset = [], [], [], [], [], 0
    for number in primitives:
        primitive = document['meshes'][0]['primitives'][number]
        p = glb.accessor(primitive['attributes']['POSITION']).astype(np.float64)
        t = glb.accessor(primitive['indices']).astype(np.int64).reshape(-1, 3)
        points.append(p)
        faces.append(t + offset)
        bones.append(glb.accessor(primitive['attributes']['JOINTS_0'])[:, 0].astype(np.int64))
        name = document['materials'][primitive['material']]['name']
        if name not in names:
            names.append(name)
        materials.append(np.full(len(t), names.index(name)))
        offset += len(p)
    points, faces = np.concatenate(points), np.concatenate(faces)
    bones, materials = np.concatenate(bones), np.concatenate(materials)
    blender = np.stack((points[:, 0], -points[:, 2], points[:, 1]), axis=1)      # glTF y up -> Blender z up
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new(mesh_name)
    mesh.from_pydata(blender.tolist(), [], faces.tolist())
    mesh.update()
    if len(mesh.polygons) != len(faces):
        raise ValueError(f'mesh has {len(mesh.polygons)} faces, the GLB {len(faces)}')
    body = bpy.data.objects.new(mesh_name, mesh)
    bpy.context.scene.collection.objects.link(body)
    for name in names:
        mesh.materials.append(bpy.data.materials.new(name))
    mesh.polygons.foreach_set('material_index', materials.astype(np.int32))
    for index in sorted(set(bones.tolist())):
        group = body.vertex_groups.new(name=joint_names[index])
        group.add([int(i) for i in np.flatnonzero(bones == index)], 1.0, 'REPLACE')
    source = project / 'work' / 'layout_src'
    source.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(source / f'{layout}.blend'))
    rigid_layout.main(project, source / f'{layout}.blend', layout, mesh_name, tuple(painted), options)
