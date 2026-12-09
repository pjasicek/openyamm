"""The UV layout of a rigid part (lane C, C.md 6.3 step 4: crest, tail fan, antlers), run inside Blender from a
project's scripts/part_layout.py:

    import part_layout; part_layout.main(project, st_glb, layout, rotation, options)

Imports the part's Smart Topology GLB, joins its meshes into one triangulated mesh `Part_Mesh` with one material
`Part_Body` and one vertex group `Part`, turns it by `rotation` (a 3 x 3 matrix in glTF axes: the paint frame, where
the part faces its masters' front view from +Z with +Y up, as Meshy projects a multiview retexture), saves
<project>/work/layout_src/<layout>.blend and lays it out with kr_shared/rigid_layout.py (`options` as there: for
example sample_small and sample_from_under; `split_azimuth: N` cuts a ring into N sectors first). A part has no AO bake: it writes a white ao.png and groups.json
(["Part"]) beside the layout for compose_paint.py. Then kr_shared/freeze_layout.py gates it and writes paint.glb.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rigid_layout  # noqa: E402

GLTF_TO_BLENDER = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, -1.0], [0.0, 1.0, 0.0]])


def main(project, st_glb, layout, rotation=None, options=None):
    project = Path(project)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(st_glb))
    meshes = [obj for obj in bpy.data.objects if obj.type == 'MESH']
    for obj in bpy.data.objects:
        obj.select_set(obj in meshes)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    part = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for obj in [o for o in bpy.data.objects if o != part]:
        bpy.data.objects.remove(obj, do_unlink=True)
    part.name = part.data.name = 'Part_Mesh'
    turn = np.eye(3) if rotation is None else np.asarray(rotation, float)
    turn_bl = GLTF_TO_BLENDER @ turn @ GLTF_TO_BLENDER.T
    part.data.transform(Matrix([list(row) + [0.0] for row in turn_bl] + [[0.0, 0.0, 0.0, 1.0]]))
    mesh = part.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for layer in list(mesh.uv_layers):
        mesh.uv_layers.remove(layer)
    mesh.materials.clear()
    mesh.materials.append(bpy.data.materials.new('Part_Body'))
    for face in mesh.polygons:
        face.material_index = 0
    options = dict(options or {})
    split = int(options.pop('split_azimuth', 0))
    names = ['Part']
    if split:
        # A ring (a crown's band) unwraps as an annulus whose hole wastes the atlas (C-22's crown, v1-v4: 46-55 %).
        # Cut the part into `split` sectors round its up axis: the edges between faces of two sectors are split and
        # each sector gets its own vertex group, so the layout's welding (position and group) keeps the cut open.
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()

        def sector(face):
            c = face.calc_center_median()
            return int((math.atan2(c.y, c.x) + math.pi) / (2 * math.pi) * split) % split
        of = {f.index: sector(f) for f in bm.faces}
        seams = [e for e in bm.edges if len(e.link_faces) == 2 and of[e.link_faces[0].index] != of[e.link_faces[1].index]]
        bmesh.ops.split_edges(bm, edges=seams)
        bm.faces.ensure_lookup_table()
        vertex_sector = {}
        for f in bm.faces:
            for v in f.verts:
                vertex_sector[v.index] = of[f.index]
        bm.to_mesh(mesh)
        bm.free()
        names = [f'Part_{k}' for k in range(split)]
        for k, name in enumerate(names):
            members = [i for i, s in vertex_sector.items() if s == k]
            part.vertex_groups.new(name=name).add(members, 1.0, 'REPLACE')
    else:
        group = part.vertex_groups.new(name='Part')
        group.add(list(range(len(mesh.vertices))), 1.0, 'REPLACE')
    src = project / 'work' / 'layout_src'
    src.mkdir(parents=True, exist_ok=True)
    blend = src / f'{layout}.blend'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    triangles = len(mesh.polygons)
    rigid_layout.main(project, blend, layout, 'Part_Mesh', ['Part_Body'], options)   # reopens the file
    work = project / 'work' / layout
    white = bpy.data.images.new('ao', 1024, 1024, alpha=False)
    white.pixels.foreach_set(np.ones(1024 * 1024 * 4, np.float32))
    white.filepath_raw = str(work / 'ao.png')
    white.file_format = 'PNG'
    white.save()
    (work / 'groups.json').write_text(json.dumps(names) + '\n')
    print(f'PART_LAYOUT {layout}: {triangles} triangles', flush=True)
