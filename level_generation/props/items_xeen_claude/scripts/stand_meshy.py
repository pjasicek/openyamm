"""Stands a Meshy Smart Topology item (route meshy, lane S) the way build_xeen.py leaves its standing items (the jar,
the bell): Blender Z up, the front toward -Y (Meshy faces its master's camera), lowest point at 0, origin at the centre
of the footprint, longest horizontal side = the design's length (classify.py: a standing item takes the icon's width).
Cleaned to the modelling guidelines: welded, degenerate faces dissolved, loose shards below `min_part` faces removed
(Meshy's slivers), closed parts with a negative signed volume reversed (outward normals, the winding check's rule),
triangulated. Writes work/procedural/<d>.glb, which codex_texture.py prep unwraps like a procedural build (designs.json
`geometry: meshy_st`).
`hair_cap` (design_overrides.yml): Meshy's yarn hair came as a cloud of loose shards (slivers, half of them open sheets
the engine's back-face culling would hole): the shards are removed and the scalp they covered gets one solid lumpy cap
instead (the head's faces under the shards, subdivided once, pushed out to where the shards were with noise,
closed by an inner copy just under the scalp and a rim), which the paint carries as yarn.
`settle` (the armour ladder's helms and boots, designs.py): the item rests as it would fall on flat ground, not on its
lowest point as Meshy stood it: of the convex hull's faces that hold the surface's centroid above them (stable), the
one closest to facing down becomes the floor, so a tricorn whose ribbon hangs below the brim lies on brim and ribbon
instead of floating on the ribbon's tip. Tilts over 35 degrees (`settle_limit`) are refused (the item stays as worn).
`lay` (the gauntlets, designs.py): Meshy stands a gauntlet fingers up as painted; it is first laid down with its
painted side up and its fingers to +Y, then settled; `lay: flat` (the Meshy rings): the thinnest principal axis turned
up, so the ring lies on its side, then settled (designs.py `settle_limit` 60); `lay: long` (D-249's Meshy polearms and
staves): the longest principal axis along +Y, the thinnest up, then settled. `drop_inside` (design_overrides.yml):
spheres [x, y, z, radius] in the stood item's frame; loose islands wholly inside one are removed after the settle (a
stone Meshy left lying in a ring's finger hole).
Usage: blender --background --python stand_meshy.py -- <design> [...]"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCEDURAL = os.path.join(HERE, 'work', 'procedural')
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))


def islands(bm):
    seen, result = set(), []
    for face in bm.faces:
        if face.index in seen:
            continue
        stack, island = [face], []
        seen.add(face.index)
        while stack:
            current = stack.pop()
            island.append(current)
            for edge in current.edges:
                for other in edge.link_faces:
                    if other.index not in seen:
                        seen.add(other.index)
                        stack.append(other)
        result.append(island)
    return result


def hair_cap(bm, cap, height):
    """Replaces the shard islands above cap['above'] x height (at most cap['max_faces'] faces each) by a cap."""
    bm.verts.index_update()
    bm.faces.index_update()
    shards = [island for island in islands(bm) if len(island) <= cap['max_faces']
              and min(v.co.z for face in island for v in face.verts) > cap['above'] * height]
    shard_faces = {face for island in shards for face in island}
    tree = BVHTree.FromPolygons([v.co.copy() for v in bm.verts],
                                [[v.index for v in face.verts] for face in shard_faces])
    bm.normal_update()
    reach, distance = cap['reach'], {}

    def scalp(face):
        # Above the shards' lowest point, and the face (front half, below the brow) stays bare.
        centre = face.calc_center_median()
        return face not in shard_faces and centre.z >= cap['above'] * height \
            and not (centre.z < cap['brow'] * height and face.normal.y < 0)
    for face in bm.faces:
        centre = face.calc_center_median()
        if not scalp(face):
            continue
        hit = tree.ray_cast(centre + face.normal * 0.01, face.normal, reach)
        if hit[0] is not None:
            distance[face] = hit[3]
    # Close pinholes: a face with two hair neighbours is hair too.
    for _ in range(2):
        for face in [f for f in bm.faces if f not in distance and scalp(f)]:
            if sum(1 for e in face.edges for other in e.link_faces if other in distance) >= 2:
                distance[face] = sorted(distance.values())[len(distance) // 2]
    patch = bmesh.new()
    copies = {}
    for face in distance:
        for v in face.verts:
            if v not in copies:
                copies[v] = patch.verts.new(v.co)
        patch.faces.new([copies[v] for v in face.verts])
    lift = {copies[v]: sum(distance[f] for f in v.link_faces if f in distance) /
            sum(1 for f in v.link_faces if f in distance) for v in copies}
    bmesh.ops.subdivide_edges(patch, edges=patch.edges[:], cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(patch, faces=patch.faces[:])
    patch.normal_update()
    # A closed shell: the lifted lumpy outer surface, an inner copy sunk just under the scalp, and a rim between them.
    shell, outer, inner = bmesh.new(), {}, {}
    for v in patch.verts:
        base = lift.get(v)
        if base is None:   # a subdivision vertex: the mean of its original neighbours
            near = [lift[e.other_vert(v)] for e in v.link_edges if e.other_vert(v) in lift]
            base = sum(near) / len(near) if near else cap['thickness']
        base = min(max(base * 0.85, cap['thickness'] * 0.6), cap['thickness'] * 1.2)
        lumps = 0.3 * noise.noise(v.co * cap['frequency']) + 0.2 * noise.noise(v.co * cap['frequency'] * 3.1)
        outer[v] = shell.verts.new(v.co + v.normal * base * (1 + lumps))
        inner[v] = shell.verts.new(v.co - v.normal * 0.4)
    for face in patch.faces:
        ring = list(face.verts)
        shell.faces.new([outer[v] for v in ring])
        shell.faces.new([inner[v] for v in reversed(ring)])
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if len(patch.edges.get((a, b)).link_faces) == 1:
                shell.faces.new([outer[b], outer[a], inner[a], inner[b]])
    patch.free()
    bmesh.ops.triangulate(shell, faces=shell.faces[:])
    if sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in shell.faces) < 0:
        bmesh.ops.reverse_faces(shell, faces=shell.faces[:])
    mesh = bpy.data.meshes.new('hair_cap')
    shell.to_mesh(mesh)
    shell.free()
    bmesh.ops.delete(bm, geom=list(shard_faces), context='FACES')
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return len(shard_faces), len(distance)


def settle(bm, limit=35.0):
    """Rotates bm so it rests on its stable convex-hull face nearest to facing down; returns the tilt in degrees."""
    area = sum(face.calc_area() for face in bm.faces)
    centroid = sum((face.calc_center_median() * face.calc_area() for face in bm.faces), Vector()) / area
    hull = bmesh.new()
    for v in bm.verts:
        hull.verts.new(v.co)
    result = bmesh.ops.convex_hull(hull, input=hull.verts[:])
    for geom in result['geom_interior'] + result['geom_unused']:
        if isinstance(geom, bmesh.types.BMVert) and geom.is_valid:
            hull.verts.remove(geom)
    hull.normal_update()
    best = None
    for face in hull.faces:
        normal = face.normal
        corners = [v.co for v in face.verts]
        # Stable: the centroid's projection along the normal falls inside the face (every edge keeps it inside).
        point = centroid - normal * (centroid - corners[0]).dot(normal)
        inside = all((b - a).cross(point - a).dot(normal) >= -1e-6 for a, b in zip(corners, corners[1:] + corners[:1]))
        if not inside:
            continue
        angle = math.degrees(normal.angle(Vector((0, 0, -1))))
        if best is None or angle < best[0]:
            best = (angle, normal.copy())
    hull.free()
    if best is None or best[0] < 0.5 or best[0] > limit:
        return 0.0 if best is None or best[0] < 0.5 else -best[0]
    rotation = best[1].rotation_difference(Vector((0, 0, -1))).to_matrix()
    for v in bm.verts:
        v.co = rotation @ v.co
    return best[0]


def stand(design):
    entry = DESIGNS[design]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    job = entry.get('meshy_job', f'{design}_st_v1')   # design_overrides.yml: a retried shape's job
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'meshy', 'meshy', job, 'model_urls_glb.glb'))
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    bm = bmesh.new()
    for obj in meshes:
        part = bmesh.new()
        part.from_mesh(obj.data)
        part.transform(obj.matrix_world)
        mesh = bpy.data.meshes.new('part')
        part.to_mesh(mesh)
        part.free()
        bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.index_update()
    removed, flipped = 0, 0
    for island in islands(bm):
        closed = all(edge.is_manifold for face in island for edge in face.edges)
        if len(island) < entry.get('min_part', 0):
            removed += len(island)
            bmesh.ops.delete(bm, geom=island, context='FACES')
        elif closed:
            # The winding check's rule: a closed part's signed volume must be positive (normals outward).
            volume = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in island) / 6
            if volume < 0:
                bmesh.ops.reverse_faces(bm, faces=island)
                flipped += len(island)
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    if entry.get('lay') == 'flat':
        # A ring stands on its band as painted: its thinnest principal axis (the band's axis) turned up, so it lies
        # on its side; settle then tips it toward its setting.
        import numpy
        points = numpy.array([v.co[:] for v in bm.verts])
        _, vectors = numpy.linalg.eigh(numpy.cov((points - points.mean(axis=0)).T))
        axis = Vector(vectors[:, 0].tolist())
        if axis.z < 0:
            axis.negate()
        bmesh.ops.rotate(bm, verts=bm.verts, cent=Vector(),
                         matrix=axis.rotation_difference(Vector((0, 0, 1))).to_matrix())
    elif entry.get('lay') == 'long':
        # A long weapon stands as painted: its longest principal axis laid along +Y (head toward +Y, where Meshy had
        # it up) and its thinnest turned up, so a blade or a head lies on its flat side; settle then rests it.
        import numpy
        points = numpy.array([v.co[:] for v in bm.verts])
        _, vectors = numpy.linalg.eigh(numpy.cov((points - points.mean(axis=0)).T))
        long_axis = Vector(vectors[:, 2].tolist())
        if long_axis.z < 0:
            long_axis.negate()
        thin = Vector(vectors[:, 0].tolist())
        rotation = long_axis.rotation_difference(Vector((0, 1, 0)))
        thin = rotation @ thin
        roll = math.atan2(-thin.x, thin.z)   # about +Y: the thinnest axis onto +Z
        matrix = (Matrix.Rotation(roll, 3, 'Y') @ rotation.to_matrix())
        bmesh.ops.rotate(bm, verts=bm.verts, cent=Vector(), matrix=matrix)
    elif entry.get('lay'):
        # A gauntlet stands fingers up as painted: laid down with the painted (front, -Y) side up, fingers to +Y.
        bmesh.ops.rotate(bm, verts=bm.verts, cent=Vector(), matrix=Matrix.Rotation(math.radians(-90), 3, 'X'))
    tilt = settle(bm, entry.get('settle_limit', 35.0)) if entry.get('settle') else 0.0
    points = [v.co for v in bm.verts]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    scale = entry['length'] / max(hi.x - lo.x, hi.y - lo.y)
    shift = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for v in bm.verts:
        v.co = (v.co - shift) * scale
    drop = entry.get('drop_inside', [])
    if drop:
        # Loose pieces Meshy left where they do not belong (a stone lying in a ring's finger hole): islands wholly
        # inside one of the spheres [x, y, z, radius] of the stood item are removed. The settle is done first, so
        # the spheres stay where a stand without them put the piece.
        bm.faces.index_update()
        for island in islands(bm):
            corners = [v.co for face in island for v in face.verts]
            if any(all((c - Vector(s[:3])).length < s[3] for c in corners) for s in drop):
                removed += len(island)
                bmesh.ops.delete(bm, geom=island, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    cap = entry.get('hair_cap')
    if cap:
        removed_hair, capped = hair_cap(bm, cap, (hi.z - lo.z) * scale)
        removed += removed_hair
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
        print('HAIR CAP', design, removed_hair, 'shard faces removed,', capped, 'scalp faces capped')
    mesh = bpy.data.meshes.new(design)
    bm.to_mesh(mesh)
    bm.free()
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj)
    obj = bpy.data.objects.new(design, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    with bpy.context.temp_override(active_object=obj, selected_objects=[obj], object=obj):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(entry.get('smooth_angle', 40)))
    mesh.calc_loop_triangles()
    size = (hi - lo) * scale
    os.makedirs(PROCEDURAL, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(PROCEDURAL, f'{design}.glb'), export_format='GLB',
                              use_selection=False, export_apply=True)
    report = {'triangles': len(mesh.loop_triangles), 'size': [round(v, 1) for v in size], 'settle_tilt': round(tilt, 1),
              'removed_shard_faces': removed, 'flipped_faces': flipped}
    print('STOOD', design, json.dumps(report))
    return report


def main():
    designs = sys.argv[sys.argv.index('--') + 1:]
    path = os.path.join(PROCEDURAL, 'built.json')
    reports = json.load(open(path)) if os.path.exists(path) else {}
    for design in designs:
        reports[design] = stand(design)
    with open(path, 'w') as handle:
        json.dump(reports, handle, indent=1, sort_keys=True)


main()
