"""Rigid hand-built bodies for Kore (lane C; the Pruner, C-02, is the pilot; the Sower, Tiller and Heliostat follow).
Blender-side library, imported by a project's build script run through kr_shared/bl.sh.

The route (quadruped playbook, "Rigid hard-surface creatures" and "Hand-built machines"): parts modelled to the
modelling guidelines, one bone per part, rigid (weight 1), clips from parameters per frame, no IK, no weights to
paint. Conventions: metres, Blender Z up, the body faces -Y (binding yaw_offset -pi/2), its left is +X.

Parts: build each with the mesh helpers (revolve, leaf, torus, cylinder, sphere, slab), assign it to a bone, then
`assemble()` joins them into one triangulated mesh with one vertex group per bone and an armature whose bones all
point up (+Z) from their pivots.

Clips: a clip is a function of time returning, per bone, its LOCAL motion: a rigid transform in armature space
about the bone's pivot (`about(pivot, rotation, translation)`). A child's world motion is its parent's times its own.
`key_clips()` turns that into pose keys (matrix_basis = R^-1 L R, R the bone's rest matrix), applies the floor rules
on the posed vertices computed in numpy (no depsgraph per frame), and lays each clip on its own NLA track for the
glTF exporter.

Floor rules (playbook "Flyers"; claude_shared/floor/README.md): one lift for every living clip, so the lowest point
of the rest clip meets the floor and the clips join without a pop; a living clip's frame that would cut the floor
is lifted; a death clip eases from that lift onto the floor, then rests on it.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector


# ------------------------------------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0


def _object(name, bm):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def transform(obj, matrix):
    obj.data.transform(matrix)
    obj.data.update()
    return obj


# ------------------------------------------------------------------------------------------------ meshes
def revolve(name, profile, segments=16, xscale=1.0, zscale=1.0, arc=None, cap_start=True, cap_end=True):
    """Surface of revolution about +Y. profile: [(y, radius)] from one end to the other. arc: (a0, a1) radians
    measured from +X towards +Z for an open shell (no caps then). A radius of 0 is a pole."""
    bm = bmesh.new()
    full = arc is None
    a0, a1 = (0.0, 2 * math.pi) if full else arc
    count = segments if full else segments + 1
    rings = []
    for y, r in profile:
        ring = []
        for i in range(count):
            a = a0 + (a1 - a0) * i / segments
            if r <= 0:
                if ring:
                    break
            ring.append(bm.verts.new((r * math.cos(a) * xscale, y, r * math.sin(a) * zscale)))
            if r <= 0:
                break
        rings.append(ring)
    for ring_a, ring_b in zip(rings, rings[1:]):
        if len(ring_a) == 1 or len(ring_b) == 1:
            pole, ring = (ring_a[0], ring_b) if len(ring_a) == 1 else (ring_b[0], ring_a)
            for i in range(len(ring) if full else len(ring) - 1):
                j = (i + 1) % len(ring)
                face = (pole, ring[i], ring[j]) if len(ring_a) == 1 else (ring[j], ring[i], pole)
                bm.faces.new(face)
            continue
        for i in range(len(ring_a) if full else len(ring_a) - 1):
            j = (i + 1) % len(ring_a)
            bm.faces.new((ring_a[i], ring_a[j], ring_b[j], ring_b[i]))
    if full:
        if cap_start and len(rings[0]) > 2:
            bm.faces.new(list(reversed(rings[0])))
        if cap_end and len(rings[-1]) > 2:
            bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _object(name, bm)


def leaf(name, outline, thickness):
    """A flat part from a closed 2D outline [(u, v)] (counter-clockwise), thickness along +Z centred on 0. The cap
    is split into triangles by bmesh (triangle_fill), the rim into quads."""
    bm = bmesh.new()
    bottom = [bm.verts.new((u, v, -thickness / 2)) for u, v in outline]
    top = [bm.verts.new((u, v, thickness / 2)) for u, v in outline]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bottom[i], bottom[j], top[j], top[i]))
    edges_top = [bm.edges.get((top[i], top[(i + 1) % n])) for i in range(n)]
    edges_bottom = [bm.edges.get((bottom[i], bottom[(i + 1) % n])) for i in range(n)]
    bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edges_top)
    bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edges_bottom)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _object(name, bm)


def torus(name, major, minor, segments=16, ring=8):
    """A torus round +Y (its hole along Y)."""
    bm = bmesh.new()
    grid = []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        row = []
        for k in range(ring):
            b = 2 * math.pi * k / ring
            r = major + minor * math.cos(b)
            row.append(bm.verts.new((r * math.cos(a), minor * math.sin(b), r * math.sin(a))))
        grid.append(row)
    for i in range(segments):
        for k in range(ring):
            i2, k2 = (i + 1) % segments, (k + 1) % ring
            bm.faces.new((grid[i][k], grid[i2][k], grid[i2][k2], grid[i][k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _object(name, bm)


def cylinder(name, radius_bottom, radius_top, depth, segments=8):
    """A capped cylinder or cone along +Z, centred on 0."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius_bottom,
                          radius2=radius_top, depth=depth)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _object(name, bm)


def sphere(name, radius, u=12, v=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=radius)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _object(name, bm)


def solidify(obj, thickness, offset=-1.0):
    mod = obj.modifiers.new('solidify', 'SOLIDIFY')
    mod.thickness = thickness
    mod.offset = offset
    mod.use_even_offset = True
    apply_modifiers(obj)
    return obj


def bevel(obj, width, segments=1, angle=math.radians(35)):
    mod = obj.modifiers.new('bevel', 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = angle
    mod.harden_normals = False
    apply_modifiers(obj)
    return obj


def apply_modifiers(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    mesh = bpy.data.meshes.new_from_object(evaluated)
    old = obj.data
    obj.modifiers.clear()
    obj.data = mesh
    bpy.data.meshes.remove(old)


def frame(origin, x_axis, y_axis):
    """4x4 matrix whose columns are x, y, z = x cross y (normalised, y re-orthogonalised) and origin."""
    x = Vector(x_axis).normalized()
    z = x.cross(Vector(y_axis)).normalized()
    y = z.cross(x).normalized()
    m = Matrix.Identity(4)
    for row in range(3):
        m[row][0], m[row][1], m[row][2], m[row][3] = x[row], y[row], z[row], origin[row]
    return m


# ------------------------------------------------------------------------------------------------ rig
def assemble(name, parts, bones, material_names=('Body',)):
    """parts: [(object, bone name, material index)]; bones: {name: (pivot xyz, parent or None)} in parent-first
    order. Joins the parts into one triangulated mesh `<name>_Mesh` with one vertex group per bone (weight 1),
    builds `<name>_Rig` with every bone pointing up from its pivot, and returns (rig, mesh object)."""
    materials = []
    for material_name in material_names:
        material = bpy.data.materials.get(material_name) or bpy.data.materials.new(material_name)
        materials.append(material)
    for obj, bone, index in parts:
        obj.data.materials.clear()
        for material in materials:
            obj.data.materials.append(material)
        for poly in obj.data.polygons:
            poly.material_index = index
        group = obj.vertex_groups.new(name=bone)
        group.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    for o in bpy.context.scene.objects:
        o.select_set(False)
    first = parts[0][0]
    for obj, _, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = first
    bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    body.name = f'{name}_Mesh'
    body.data.name = f'{name}_Mesh'
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(body.data)
    bm.free()
    for poly in body.data.polygons:
        poly.use_smooth = True
    try:
        body.data.set_sharp_from_angle(angle=math.radians(40))
    except AttributeError:
        pass
    arm_data = bpy.data.armatures.new(f'{name}_Rig')
    rig = bpy.data.objects.new(f'{name}_Rig', arm_data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for bone_name, (pivot, parent) in bones.items():
        eb = arm_data.edit_bones.new(bone_name)
        eb.head = Vector(pivot)
        eb.tail = Vector(pivot) + Vector((0, 0, 0.05))
        if parent:
            eb.parent = arm_data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    body.parent = rig
    mod = body.modifiers.new('Armature', 'ARMATURE')
    mod.object = rig
    return rig, body


def add_socket(rig, name, bone, location):
    """An empty parented to a bone at an armature-space location (exported as a glTF node the binding names)."""
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_size = 0.03
    bpy.context.scene.collection.objects.link(empty)
    empty.parent = rig
    empty.parent_type = 'BONE'
    empty.parent_bone = bone
    bone_rest = rig.data.bones[bone].matrix_local
    # A bone child sits at the bone's tail; place it in armature space.
    tail = rig.data.bones[bone].tail_local
    empty.matrix_parent_inverse = Matrix.Identity(4)
    empty.location = (bone_rest.to_3x3().inverted() @ (Vector(location) - Vector(tail)))
    # Upright in armature space, not in the bone's frame: an attachment hung on the socket keeps the model's own up
    # (the Hung Hive's fault tag lay on its side, 2026-12-05).
    empty.rotation_mode = 'QUATERNION'
    empty.rotation_quaternion = bone_rest.to_3x3().inverted().to_quaternion()
    return empty


def about(pivot, rotation=None, translation=(0, 0, 0)):
    """Rigid motion: rotate about `pivot` (rotation: a 3x3 or 4x4 Matrix), then translate."""
    p = Matrix.Translation(Vector(pivot))
    r = Matrix.Identity(4) if rotation is None else rotation.to_4x4()
    return Matrix.Translation(Vector(translation)) @ p @ r @ p.inverted()


def rot(axis, degrees):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def smoothstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def keyed(t, keys):
    """Interpolate a parameter from [(time, value)] with smoothstep easing between keys (values may be tuples)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            s = smoothstep((t - t0) / max(1e-9, t1 - t0))
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * s for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * s
    return keys[-1][1]


def _rest_vertices(rig, body):
    """{bone: (n, 4) homogeneous armature-space rest positions of its vertices}."""
    inverse = rig.matrix_world.inverted() @ body.matrix_world
    groups = {g.index: g.name for g in body.vertex_groups}
    out = {}
    for v in body.data.vertices:
        bone = groups[max(v.groups, key=lambda g: g.weight).group]
        out.setdefault(bone, []).append(tuple(inverse @ v.co) + (1.0,))
    return {bone: np.array(points) for bone, points in out.items()}


def _world_motions(rig, local):
    """Parent-first composition of local motions into armature-space motions T (bones missing from `local` keep
    their parent's)."""
    world = {}
    for bone in rig.data.bones:
        parent = world.get(bone.parent.name) if bone.parent else Matrix.Identity(4)
        world[bone.name] = parent @ local.get(bone.name, Matrix.Identity(4))
    return world


def _min_z(world, rest):
    low = math.inf
    for bone, points in rest.items():
        m = np.array(world[bone])
        low = min(low, float((points @ m.T)[:, 2].min()))
    return low


def key_clips(rig, body, clips, fps=24, root='Root', living_rest='Fly'):
    """clips: [{name, seconds, motion: f(t) -> {bone: local Matrix}, kind: 'living' | 'death' | 'dead',
    land: seconds (death: when the body reaches the floor)}]. Keys every frame; returns {clip: report}."""
    scene = bpy.context.scene
    scene.render.fps = fps
    rest = _rest_vertices(rig, body)
    rest_matrix = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    # The living lift: the rest clip's lowest point over its frames meets the floor. living_rest None: a hung body
    # (its origin is the hang point's tip, nothing stands on a floor) gets no floor rules at all.
    lift = 0.0
    if living_rest is not None:
        spec = next(c for c in clips if c['name'] == living_rest)
        frames = int(round(spec['seconds'] * fps))
        lift = -min(_min_z(_world_motions(rig, spec['motion'](f / fps)), rest) for f in range(frames + 1))
    rig.animation_data_create()
    reports = {}
    last_death = None
    for clip in clips:
        frames = max(1, int(round(clip['seconds'] * fps)))
        action = bpy.data.actions.new(clip['name'])
        rig.animation_data.action = action
        lows = []
        for f in range(frames + 1):
            t = f / fps
            if clip.get('kind') == 'dead' and last_death is not None:
                local = dict(last_death)
            else:
                local = dict(clip['motion'](min(t, clip['seconds'])))
            world = _world_motions(rig, local)
            low = _min_z(world, rest)
            # The floor of this clip: z = 0, or a clip's own `ground` (a hung body falls to the ground under its
            # hang point); a hung body's living clips have none.
            ground = clip.get('ground', 0.0 if living_rest is not None else None)
            if ground is None:
                dz = 0.0
            elif clip.get('kind') == 'death':
                start, land = clip.get('fall', 0.0), clip['land']
                w = smoothstep((t - start) / max(1e-6, land - start))
                dz = max(lift, ground - low) * (1 - w) + (ground - low) * w
            elif clip.get('kind') == 'dead':
                dz = ground - low
            else:
                dz = max(lift, ground - low)
            local[root] = Matrix.Translation((0, 0, dz)) @ local.get(root, Matrix.Identity(4))
            if clip.get('kind') == 'death' and f == frames:
                last_death = {k: v.copy() for k, v in local.items()}
                last_death[root] = local[root].copy()
            world = _world_motions(rig, local)
            lows.append(_min_z(world, rest))
            for bone in rig.data.bones:
                pb = rig.pose.bones[bone.name]
                parent_world = world[bone.parent.name] if bone.parent else Matrix.Identity(4)
                own = parent_world.inverted() @ world[bone.name]
                basis = rest_matrix[bone.name].inverted() @ own @ rest_matrix[bone.name]
                loc, quat, scale = basis.decompose()
                pb.location, pb.rotation_mode, pb.rotation_quaternion, pb.scale = loc, 'QUATERNION', quat, scale
                pb.keyframe_insert('location', frame=f)
                pb.keyframe_insert('rotation_quaternion', frame=f)
                pb.keyframe_insert('scale', frame=f)
        if clip.get('kind') == 'dead':
            last_death = last_death  # noqa: PLW0127 (kept for clarity: Dead holds the Death clip's last pose)
        slot = rig.animation_data.action_slot if hasattr(rig.animation_data, 'action_slot') else None
        track = rig.animation_data.nla_tracks.new()
        track.name = clip['name']
        rig.animation_data.action = None
        strip = track.strips.new(clip['name'], 0, action)
        if slot is not None and hasattr(strip, 'action_slot'):
            strip.action_slot = slot
        reports[clip['name']] = {'frames': frames, 'seconds': frames / fps, 'min_z_m': round(min(lows), 4),
                                 'max_float_m': round(min(lows[-3:]) if clip.get('kind') in ('death', 'dead')
                                                       else min(lows), 4)}
    return reports, lift


def export_glb(path, rig):
    for o in bpy.context.scene.objects:
        o.select_set(o == rig or o.parent == rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format='GLB', export_yup=True,
                              export_skins=True, export_animations=True, export_extras=True,
                              export_animation_mode='NLA_TRACKS', export_force_sampling=True,
                              export_frame_step=1, export_apply=False)


# ------------------------------------------------------------------------------------------------ review renders
VIEWS = {  # direction from the model to the camera (the body faces -Y; its left is +X)
    'three_quarter': (-0.62, -0.78, 0.28), 'front': (0, -1, 0.08), 'back': (0, 1, 0.08),
    'left': (1, 0, 0.08), 'right': (-1, 0, 0.08), 'top': (0, -0.25, 1),
}


def clay(obj, colour=(0.55, 0.56, 0.58), glow=None, glow_materials=()):
    """Replace every material slot by grey clay (glow_materials by an emissive colour)."""
    for i, m in enumerate(obj.data.materials):
        c = bpy.data.materials.new((m.name if m else 'm') + '_clay')
        try:
            c.use_nodes = True
        except (AttributeError, TypeError):
            pass
        b = next(n for n in c.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        is_glow = m is not None and m.name in glow_materials and glow is not None
        b.inputs['Base Color'].default_value = (*(glow if is_glow else colour), 1)
        b.inputs['Roughness'].default_value = 0.55
        if is_glow:
            b.inputs['Emission Color'].default_value = (*glow, 1)
            b.inputs['Emission Strength'].default_value = 2.0
        obj.data.materials[i] = c


def render_views(out_prefix, views=('three_quarter', 'front', 'back', 'left', 'right'), size=(1024, 1024),
                 transparent=True, engine='EEVEE', margin=1.12, centre=None, radius=None):
    sc = bpy.context.scene
    meshes = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.evaluated_get(depsgraph).data.vertices])
                         for o in meshes])
    lo, hi = co.min(0), co.max(0)
    c = Vector(centre) if centre is not None else Vector((lo + hi) / 2)
    rad = radius if radius is not None else float(np.linalg.norm(co - np.array(c), axis=1).max())
    try:
        sc.render.engine = 'BLENDER_EEVEE' if engine == 'EEVEE' else 'BLENDER_WORKBENCH'
    except TypeError:
        sc.render.engine = 'BLENDER_WORKBENCH'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')
    try:
        sc.world.use_nodes = True
    except (AttributeError, TypeError):
        pass
    tree = sc.world.node_tree
    bg = next((n for n in tree.nodes if n.type == 'BACKGROUND'), None) if tree else None
    if bg is not None:
        bg.inputs[0].default_value = (0.5, 0.52, 0.56, 1)
        bg.inputs[1].default_value = 0.7
    sun = sc.objects.get('kr_sun')
    if sun is None:
        sun = bpy.data.objects.new('kr_sun', bpy.data.lights.new('kr_sun', 'SUN'))
        sc.collection.objects.link(sun)
    sun.data.energy = 3.0
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'Standard'
    cam = sc.objects.get('kr_cam')
    if cam is None:
        cam = bpy.data.objects.new('kr_cam', bpy.data.cameras.new('kr_cam'))
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 2 * rad * margin * max(1.0, size[0] / size[1])
    outs = []
    for name in views:
        d = Vector(VIEWS[name]).normalized()
        cam.location = c + d * rad * 6
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.clip_end = rad * 20
        sun.rotation_euler = ((-d + Vector((0.3, 0.2, -0.9))).normalized()).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{out_prefix}_{name}.png'
        bpy.ops.render.render(write_still=True)
        outs.append(sc.render.filepath)
    return outs
