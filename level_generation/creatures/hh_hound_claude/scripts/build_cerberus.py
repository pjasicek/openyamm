"""Cerberus from the hound master (concept: "hes_hound body plus two head add-ons"). The hound's own head and front
neck (faces whose every vertex is weighted at least 0.6 to Neck1/Head/Jaw/MawGlow/Socket_Bite) are copied twice,
with their UVs (the extra heads share the head's atlas texels: same paint, same regions, same emission), scaled and
turned outward about the neck base, and sunk into the shoulders. Each copy gets its own bone chain Neck1_<s>, Head_<s>,
Jaw_<s>, MawGlow_<s> (Neck1_<s> parented to Spine3) whose rest is the copy's transform of the original chain, and is
skinned to it with the original weights (weights to the body bones stay). The mouth-glow surface is copied the same way.
Every clip drives the extra chains from the original chain's local rotations, time-shifted (looping clips wrap, the
others are warped so the first and last frames stay) plus a small outward neck sway, so the three heads do not move as
rigid duplicates.

Args: -- <in.blend> <out.blend> [yaw_deg roll_deg side_m fwd_m up_m scale]
Prints the share of each copy's cut ring that lies inside the body (must be 1.0: the open ring is hidden)."""
import bpy, bmesh, sys, os, math
import heapq
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
from head_regions import face_region

a = sys.argv[sys.argv.index('--') + 1:]
src, dst = os.path.join(HERE, a[0]), os.path.join(HERE, a[1])
YAW, ROLL, SIDE, FWD, UP, SCALE = [float(x) for x in a[2:8]] if len(a) >= 8 else (42.0, 12.0, 0.125, 0.0, -0.035, 0.9)
bpy.ops.wm.open_mainfile(filepath=src)
mesh = bpy.data.objects['Hound']; glow = bpy.data.objects['MawGlow']; rig = bpy.data.objects['Hound_Rig']
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
H = ['Neck1', 'Head', 'Jaw', 'MawGlow', 'Socket_Bite']
LOOP = {'Standing', 'Walking', 'Running', 'Fidget'}
PHASE = {'L': 0.07, 'R': -0.05}            # seconds the side head leads (+) or lags (-) the centre head
SWAY = {'L': (4.0, 0.0), 'R': (4.0, 1.9)}  # outward neck sway: amplitude degrees, phase radians
FPS = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base

bl = rig.data.bones
side_sign = {'L': 1.0 if bl['UpperArm_L'].head_local.x > 0 else -1.0}
side_sign['R'] = -side_sign['L']
P = rig.matrix_world @ bl['Neck1'].head_local   # neck base, the pivot


def xform(s):
    sg = side_sign[s]
    rot = (Matrix.Rotation(math.radians(sg * YAW), 4, 'Z') @ Matrix.Rotation(math.radians(sg * ROLL), 4, 'Y'))
    return (Matrix.Translation(P + Vector((sg * SIDE, -FWD, UP))) @ rot @ Matrix.Scale(SCALE, 4)
            @ Matrix.Translation(-P)), rot


# BVH of the body before the copies (rest pose) for the hidden-ring check
dg = bpy.context.evaluated_depsgraph_get()
body_bvh = BVHTree.FromObject(mesh, dg)


def copy_part(ob, select_all):
    c = ob.copy(); c.data = ob.data.copy(); bpy.context.scene.collection.objects.link(c)
    if not select_all:
        gi = {g.index: g.name for g in ob.vertex_groups}
        wh = [sum(g.weight for g in v.groups if gi[g.group] in H) for v in c.data.vertices]
        bm = bmesh.new(); bm.from_mesh(c.data)
        bm.verts.ensure_lookup_table()
        drop = {f for f in bm.faces if min(wh[v.index] for v in f.verts) < 0.6}
        # Only the new neck cut belongs in the seam check. The original model also has open mouth and eye edges.
        boundary = bm.verts.layers.int.new('cut_neck')
        for edge in bm.edges:
            if any(f in drop for f in edge.link_faces) and any(f not in drop for f in edge.link_faces):
                for vertex in edge.verts:
                    vertex[boundary] = 1
        bmesh.ops.delete(bm, geom=list(drop), context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(c.data); bm.free()
    return c


new_parts = {}
for s in ('L', 'R'):
    T, rot = xform(s)
    for ob, whole in ((mesh, False), (glow, True)):
        c = copy_part(ob, whole)
        c.data.transform(ob.matrix_world.inverted() @ T @ ob.matrix_world)
        for g in c.vertex_groups:
            if g.name in H:
                g.name = g.name + '_' + s
        if not whole:
            bm = bmesh.new(); bm.from_mesh(c.data)
            bm.verts.ensure_lookup_table()
            cut = bm.verts.layers.int['cut_neck']
            ring = [v for v in bm.verts if v[cut]]
            # A cut through the front neck needs a tapered join inside the forequarter. Give the hidden end to
            # Spine3, then return to the original skin weights and silhouette over the next 18cm of neck.
            anchor = P + Vector((side_sign[s] * .055, .11, -.065))
            path = [(0.0, vertex.index) for vertex in ring]
            heapq.heapify(path)
            distance = {}
            while path:
                length, index = heapq.heappop(path)
                if index in distance or length > .18:
                    continue
                distance[index] = length
                vertex = bm.verts[index]
                for edge in vertex.link_edges:
                    other = edge.other_vert(vertex)
                    if other.index not in distance:
                        heapq.heappush(path, (length + edge.calc_length(), other.index))
            for index, length in distance.items():
                fade = length / .18
                weight = 1 - fade*fade*(3 - 2*fade)
                vertex = bm.verts[index]
                world = c.matrix_world @ vertex.co
                vertex.co = c.matrix_world.inverted() @ world.lerp(anchor, .80 * weight)
            # Keep the fitted neck’s anatomical identity when the hidden cut inherits torso weights.
            part = bm.faces.layers.int.new('extra_neck_side')
            for face in bm.faces:
                face[part] = 1 if s == 'L' else 2
            bm.to_mesh(c.data)
            spine = c.vertex_groups['Spine3']
            for index, length in distance.items():
                fade = length / .18
                weight = 1 - fade*fade*(3 - 2*fade)
                original = {g.group:g.weight for g in c.data.vertices[index].groups}
                for group, value in original.items():
                    c.vertex_groups[group].add([index], value * (1 - weight), 'REPLACE')
                spine.add([index], weight + original.get(spine.index, 0) * (1 - weight), 'REPLACE')
            inside = 0
            worst = 0.0
            for vertex in ring:
                point = mesh.matrix_world.inverted() @ c.matrix_world @ vertex.co
                loc, nrm, idx, dist = body_bvh.find_nearest(point)
                if loc is not None and (point - loc).dot(nrm) < 0:
                    inside += 1
                else:
                    worst = max(worst, dist or 0)
            print('RING', s, 'cut vertices', len(ring), 'inside', inside, 'worst external cm', worst*100)
            if not ring or len(ring) != inside:
                raise ValueError(f'{s} neck ring is exposed')
            bm.free()
        new_parts.setdefault(ob.name, []).append(c)

# join copies into their originals
for name, parts in new_parts.items():
    target = bpy.data.objects[name]
    for o in bpy.data.objects: o.select_set(o in parts or o == target)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()

# bones
for o in bpy.data.objects: o.select_set(o == rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for s in ('L', 'R'):
    T, rot = xform(s)
    for b in H:
        if b not in eb:
            continue
        o = eb[b]; n = eb.new(b + '_' + s)
        n.head = T @ o.head; n.tail = T @ o.tail
        n.align_roll(rot.to_3x3() @ o.z_axis)
        n.use_deform = o.use_deform; n.use_connect = False
    for b in H:
        if b + '_' + s not in eb:
            continue
        par = eb[b].parent.name
        eb[b + '_' + s].parent = eb[par + '_' + s] if par in H else eb[par]
rest_rot = {}
for s in ('L', 'R'):
    rest_rot[s] = eb['Neck1_' + s].matrix.to_3x3().copy()
bpy.ops.object.mode_set(mode='OBJECT')
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'


def channelbag(action):
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                return cb
    return None


for act in bpy.data.actions:
    cb = channelbag(act)
    if cb is None:
        continue
    f0, f1 = act.frame_range
    L = (f1 - f0) / FPS
    byb = {}
    for fc in list(cb.fcurves):
        dp = fc.data_path
        if not dp.startswith('pose.bones["'):
            continue
        bn = dp.split('"')[1]
        if bn in H:
            byb.setdefault((bn, dp.split('.')[-1]), {})[fc.array_index] = fc
    frames = sorted({kp.co[0] for d in byb.values() for fc in d.values() for kp in fc.keyframe_points})
    if not frames:
        continue
    for s in ('L', 'R'):
        ph = PHASE[s]; amp, sph = SWAY[s]; sg = side_sign[s]
        for (bn, prop), comps in byb.items():
            nb = bn + '_' + s
            if nb not in rig.pose.bones:
                continue
            ndp = 'pose.bones["%s"].%s' % (nb, prop)
            new = {}
            for i in comps:
                old = cb.fcurves.find(ndp, index=i)
                if old: cb.fcurves.remove(old)
                new[i] = cb.fcurves.new(ndp, index=i, group_name=nb)
            for fr in frames:
                t = (fr - f0) / FPS
                if act.name in LOOP and L > 0:
                    ts = (t + ph) % L
                    sway = math.radians(amp) * math.sin(2 * math.pi * t / L + sph)
                else:
                    ts = t + ph * math.sin(math.pi * t / L) if L > 0 else t
                    sway = math.radians(amp) * math.sin(math.pi * t / L) if L > 0 else 0.0
                fs = f0 + ts * FPS
                vals = {i: comps[i].evaluate(fs) for i in comps}
                if prop == 'rotation_quaternion' and bn == 'Neck1' and len(vals) == 4:
                    q = Quaternion([vals[0], vals[1], vals[2], vals[3]])
                    if act.name in ('Fidget', 'Hit'):
                        q = Quaternion().slerp(q, .55)
                    R = rest_rot[s]
                    d = (R.inverted() @ Matrix.Rotation(sg * sway, 3, 'Z') @ R).to_quaternion()
                    q = d @ q
                    vals = {0: q.w, 1: q.x, 2: q.y, 3: q.z}
                for i, v in vals.items():
                    new[i].keyframe_points.insert(fr, v, options={'FAST'})
            for fc in new.values():
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
                fc.update()
    print('CLIP', act.name, 'frames', len(frames), 'bones', sorted({b for b, _ in byb}))

# On its flank the lower side jaw must settle beside the centre jaw. Correct only the two extra necks,
# in armature space. The original Hound rig supplies the centre head, torso, ground contact, and stride.
rig.data.pose_position = 'POSE'
bpy.context.view_layer.update()
name_by_group = {g.index: g.name for g in mesh.vertex_groups}
parts = mesh.data.attributes['extra_neck_side']
polygons = [tuple(p.vertices) for p in mesh.data.polygons]
regions = {'C': [], 'L': [], 'R': [], 'body': []}
side_vertices = {s: set() for s in ('L', 'R')}
for face in mesh.data.polygons:
    side = parts.data[face.index].value
    names = [name_by_group[max(mesh.data.vertices[i].groups, key=lambda g: g.weight).group] for i in face.vertices]
    region = face_region(names, side)
    if region in regions:
        regions[region].append(polygons[face.index])
    if side:
        side_vertices[('C', 'L', 'R')[side]].update(face.vertices)


def geometry():
    bpy.context.view_layer.update()
    evaluated = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    current = evaluated.to_mesh()
    points = [evaluated.matrix_world @ v.co for v in current.vertices]
    evaluated.to_mesh_clear()
    return points


up_axis = Vector((0, 0, 1))
for action in bpy.data.actions:
    if action.name not in ('Dead', 'Death', 'Bite', 'Pounce'):
        continue
    rig.animation_data.action = action
    if len(getattr(action, 'slots', [])):
        rig.animation_data.action_slot = action.slots[0]
    start, end = action.frame_range
    # Use the original end time and 60 Hz spacing, including every 30 Hz constraint sample.
    count = 2 * max(1, round((end - start) / FPS * 30))
    frames = [start + (end - start) * k / count for k in range(count + 1)]
    original = []
    for frame in frames:
        bpy.context.scene.frame_set(math.floor(frame), subframe=frame % 1)
        original.append({s: rig.pose.bones['Neck1_' + s].matrix.copy() for s in ('L', 'R')})
    # Source GLB keys can lie between integer Blender frames. Replace both complete side-neck channels;
    # leaving old fractional keys makes the jaw spring below the floor between two fitted poses.
    fit_paths = {f'pose.bones["Neck1_{side}"].{channel}' for side in ('L', 'R')
                 for channel in ('rotation_quaternion', 'location')}
    cb = channelbag(action)
    for curve in list(cb.fcurves):
        if curve.data_path in fit_paths:
            cb.fcurves.remove(curve)
    previous = {}
    largest = 0.0
    for frame, matrices in zip(frames, original):
        bpy.context.scene.frame_set(math.floor(frame), subframe=frame % 1)
        for s in ('L', 'R'):
            rig.pose.bones['Neck1_' + s].matrix = matrices[s]
        points = geometry()
        occupied = [BVHTree.FromPolygons(points, regions[k], all_triangles=True) for k in ('C', 'body')]
        bones = rig.pose.bones
        forward = bones['Socket_Bite'].head - bones['Neck1'].head
        forward.z = 0.0
        forward.normalize()
        for s in ('L', 'R'):
            bone = bones['Neck1_' + s]
            outside = Vector((-forward.y, forward.x, 0)) * side_sign[s]
            if action.name in ('Death', 'Dead'):
                blend = 1 if action.name == 'Dead' else min(1, max(0, ((frame-start)/(end-start)-.23)/.5))
                blend = blend*blend*(3-2*blend)
                if blend:
                    tip = bones['Socket_Bite_' + s].head
                    delta = tip - bone.head
                    aim = bones['Socket_Bite'].head + outside * .38
                    aim.z = max(.16, aim.z)
                    aimed = Quaternion().slerp(delta.rotation_difference(aim - bone.head), blend)
                    pivot = bone.head.copy()
                    bone.matrix = Matrix.Translation(pivot) @ aimed.to_matrix().to_4x4() @ Matrix.Translation(-pivot) @ bone.matrix
            for attempt in range(16):
                points = geometry()
                floor = min(points[i].z for i in side_vertices[s])
                skull = BVHTree.FromPolygons(points, regions[s], all_triangles=True)
                contact = [bool(skull.overlap(tree)) for tree in occupied]
                if floor >= -.001 and not any(contact):
                    break
                shift = up_axis * (max(0, .005 - floor) if floor < -.001 else 0)
                if any(contact):
                    # Spread the jaws across the ground on collapse. In a lunge, carry the bite past its shoulder.
                    shift += (outside * .034 if action.name in ('Death', 'Dead') else (forward + outside*.65) * .024)
                bone.matrix = Matrix.Translation(rig.matrix_world.to_3x3().inverted() @ shift) @ bone.matrix
            else:
                raise ValueError(f'{action.name} frame {frame} {s} floor {floor} contact {contact}')
            largest = max(largest, (bone.matrix.translation - matrices[s].translation).length)
            rotation = bone.rotation_quaternion.copy()
            if s in previous:
                rotation.make_compatible(previous[s])
                bone.rotation_quaternion = rotation
            previous[s] = rotation
            for key in ('rotation_quaternion', 'location'):
                bone.keyframe_insert(data_path=key, frame=frame, group=bone.name)
            occupied.append(skull)
    for curve in cb.fcurves:
        if curve.data_path in fit_paths:
            for point in curve.keyframe_points:
                point.interpolation = 'LINEAR'
            curve.update()
    print('MOTION_FIT', action.name, 'max neck translation m', round(largest, 3))

mesh.name = 'Cerberus'; mesh.data.name = 'Cerberus'
rig.data.pose_position = 'POSE'
rest = [mesh.matrix_world @ vertex.co for vertex in mesh.data.vertices]
print('BODY_DIMENSIONS', 'height', max(p.z for p in rest) - min(p.z for p in rest),
      'half_width', (max(p.x for p in rest) - min(p.x for p in rest)) / 2)
print('CERBERUS tris', len(mesh.data.polygons), 'glow tris', len(glow.data.polygons), 'bones', len(rig.data.bones))
bpy.ops.wm.save_as_mainfile(filepath=dst)
print('SAVED', dst)

if '--audit' in a:
    import runpy
    import json
    report = 'review/cerberus_gates.json'
    sys.argv = ['clip_gates.py', '--', a[1], 'Cerberus', report]
    runpy.run_path(os.path.join(HERE, 'scripts/clip_gates.py'), run_name='__main__')
    with open(os.path.join(HERE, report)) as stream:
        failed = [name for name, result in json.load(stream).items() if not result['pass']]
    if failed:
        raise ValueError(f'Cerberus animation gates failed: {failed}')
