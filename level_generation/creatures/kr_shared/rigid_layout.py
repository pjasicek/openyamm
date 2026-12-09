"""The UV layout of a rigid Kore body (lane C), run inside Blender from a project's scripts/layout.py:

    import rigid_layout; rigid_layout.main(project, source_blend, layout, mesh_name, painted_materials, options)

On the bind pose of `<mesh_name>` in `source_blend`: claude_shared/uv_atlas.py (PartUV charts, seam pass, sparrow pack;
cut_closed for bodies of separate closed parts) over the faces whose material is in `painted_materials`. Other faces
(a flat emissive lens) are collapsed to one UV point in the atlas corner and stay out of the paint. Writes
<project>/work/<layout>/: layout.json (uv_atlas's report), layout.npz (uv in glTF orientation, xyz, welded triangle
ids, material per face, primary mask, bone per face) and rigged.blend (the source with the new UVs). Refuses to
overwrite a layout: a paid paint may use its UVs.

Option `sample_small: N` (handled here, not by uv_atlas): painted pieces of under N triangles (connected by welded
vertices: rivets, moss strands, fur shards) leave the paint and the islands; each takes a 1.5-texel footprint at the
UV of the nearest laid-out face, so it carries the paint of the surface it sits on (the texture gate's fragments then
count the laid-out surface only; C-07's layout_v1 and v2 failed on 188 such pieces). They are marked unpainted in
layout.npz (`primary` False) and listed under `sampled` in layout.json. With `sample_from_under: M` a sampled piece
takes the nearest laid-out face of a piece under M triangles instead (small blossoms sample a larger blossom); with
`sample_from_over: K` only of a piece of at least K triangles (a meadow's grass and leaf cards take the turf's paint,
not the oak's bark: C-27 meadow_v2, the orchestrator's 2026-12-05 ruling).
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

SHARED = Path(__file__).resolve().parents[1] / 'claude_shared'
sys.path.insert(0, str(SHARED))
import uv_atlas  # noqa: E402


def main(project, source_blend, layout, mesh_name, painted_materials, options=None):
    work = Path(project) / 'work' / layout
    if work.exists():
        raise RuntimeError(f'{work} exists: a paid paint may use these UVs; take a new layout name')
    work.mkdir(parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(source_blend))
    body = bpy.data.objects[mesh_name]
    mesh = body.data
    if any(len(face.vertices) != 3 for face in mesh.polygons):
        raise ValueError(f'{body.name} is not triangulated')
    for rig in (obj for obj in bpy.data.objects if obj.type == 'ARMATURE'):
        if rig.animation_data:
            rig.animation_data.action = None
            for track in rig.animation_data.nla_tracks:
                track.mute = True
        for bone in rig.pose.bones:
            bone.matrix_basis.identity()
    bpy.context.view_layer.update()

    coords = np.asarray([v.co[:] for v in mesh.vertices])
    groups = {g.index: g.name for g in body.vertex_groups}
    bone_ids = np.asarray([max(v.groups, key=lambda g: g.weight).group if len(v.groups) else -1
                           for v in mesh.vertices])
    faces = np.asarray([face.vertices[:] for face in mesh.polygons])
    kind = np.asarray([mesh.materials[p.material_index].name for p in mesh.polygons])
    primary = np.isin(kind, list(painted_materials))
    joint = np.column_stack((np.round(coords, 5), bone_ids))
    _, original, welded = np.unique(joint, axis=0, return_index=True, return_inverse=True)
    welded = welded.reshape(-1)
    options = dict(options or {})
    sample_small = int(options.pop('sample_small', 0))
    sample_from_under = int(options.pop('sample_from_under', 0))
    sample_from_over = int(options.pop('sample_from_over', 0))
    sampled = np.zeros(len(faces), bool)
    if sample_small:
        wf = welded[faces]                   # pieces by welded vertices (union-find; Blender's Python has no scipy)
        label = np.arange(int(welded.max()) + 1)

        def find(v):
            while label[v] != v:
                label[v] = label[label[v]]
                v = label[v]
            return v
        for a, b, c in wf:
            ra, rb, rc = find(a), find(b), find(c)
            label[rb] = ra
            label[find(rc)] = ra
        piece = np.array([find(v) for v in wf[:, 0]])
        counts = np.bincount(piece[primary], minlength=piece.max() + 1)
        sampled = primary & (counts[piece] < sample_small)
        primary = primary & ~sampled
    pf = faces[primary]
    used, local = np.unique(welded[pf], return_inverse=True)
    proxy_mesh = bpy.data.meshes.new('paint proxy')
    proxy_mesh.from_pydata(coords[original[used]].tolist(), [], local.reshape(-1, 3).tolist())
    proxy_mesh.update()
    if len(proxy_mesh.polygons) != primary.sum():
        raise ValueError('proxy lost faces (degenerate or duplicate triangles)')
    proxy = bpy.data.objects.new('paint proxy', proxy_mesh)
    bpy.context.scene.collection.objects.link(proxy)
    proxy.matrix_world = body.matrix_world.copy()
    # The proxy carries the bone of each vertex, for PartUV's part tree.
    proxy_bones = bone_ids[original[used]]
    for gid in sorted(set(proxy_bones.tolist())):
        group = proxy.vertex_groups.new(name=groups.get(gid, f'g{gid}'))
        group.add([int(i) for i in np.flatnonzero(proxy_bones == gid)], 1.0, 'REPLACE')
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == proxy)
    bpy.context.view_layer.objects.active = proxy
    for face in proxy_mesh.polygons:
        face.use_smooth = True
    report = uv_atlas.unwrap(proxy, size=2048, weld=0, **options)
    (work / 'layout.json').write_text(json.dumps(report, indent=2, default=str) + '\n')
    loops = np.zeros((len(proxy_mesh.loops), 2), np.float32)
    proxy_mesh.uv_layers['UVMap'].data.foreach_get('uv', loops.ravel())
    puv = np.asarray([loops[list(f.loop_indices)] for f in proxy_mesh.polygons])
    uv = np.full((len(faces), 3, 2), 0.9995, np.float32)   # unpainted faces: one point in the top-right corner
    uv[primary] = puv
    if sampled.any():
        world_m = np.asarray(body.matrix_world)
        xyz_faces = (coords @ world_m[:3, :3].T + world_m[:3, 3])[faces]
        laid_centres = xyz_faces[primary].mean(1)
        donors = np.ones(len(laid_centres), bool)
        if sample_from_under:
            # Sampled pieces take the paint of the nearest laid-out face of a small piece (a blossom beside a
            # blossom, not the branch it grows from): the antlers' 189 blossoms (stint 7).
            donors = counts[piece[primary]] < sample_from_under
            if not donors.any():
                donors[:] = True
        if sample_from_over:
            donors = counts[piece[primary]] >= sample_from_over
            if not donors.any():
                raise ValueError(f'no laid-out piece of {sample_from_over} triangles or more to sample from')
        donor_ids = np.flatnonzero(donors)
        footprint = 1.5 / 2048
        for k in np.unique(piece[sampled]):
            members = np.flatnonzero(sampled & (piece == k))
            points = xyz_faces[members]
            middle = points.reshape(-1, 3).mean(0)
            nearest = int(donor_ids[np.argmin(((laid_centres[donor_ids] - middle) ** 2).sum(1))])
            centre_uv = puv[nearest].mean(0)              # puv is in laid-out face order
            spread = points.reshape(-1, 3) - middle
            axes = np.linalg.svd(spread, full_matrices=False)[2][:2]
            flat = spread @ axes.T
            extent = max(float(np.abs(flat).max()), 1e-9)
            uv[members] = (centre_uv + flat / extent * footprint).reshape(-1, 3, 2)
        report['sampled'] = {'pieces': int(len(np.unique(piece[sampled]))), 'triangles': int(sampled.sum()),
                             'under': sample_small, 'from_under': sample_from_under,
                             'from_over': sample_from_over}
        (work / 'layout.json').write_text(json.dumps(report, indent=2, default=str) + '\n')
    for layer in list(mesh.uv_layers):
        mesh.uv_layers.remove(layer)
    native = mesh.uv_layers.new(name='UVMap')
    corners = np.asarray([f.loop_indices[:] for f in mesh.polygons])
    owner = np.zeros((len(mesh.loops), 2), np.float32)
    owner[corners] = uv
    native.data.foreach_set('uv', owner.ravel())
    gltf_uv = uv.copy()
    gltf_uv[..., 1] = 1 - gltf_uv[..., 1]
    world = np.asarray(body.matrix_world)
    xyz = coords @ world[:3, :3].T + world[:3, 3]
    np.savez_compressed(work / 'layout.npz', uv=gltf_uv, xyz=xyz[faces], tri=welded[faces], material=kind,
                        primary=primary, bone=bone_ids[faces[:, 0]])
    bpy.data.objects.remove(proxy, do_unlink=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
    print('LAYOUT', layout, len(faces), 'painted', int(primary.sum()), 'sampled', int(sampled.sum()),
          'charts', report.get('charts_used'),
          'packer', report.get('packer_used'), 'fallbacks', report.get('fallbacks'))
