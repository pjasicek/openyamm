"""Procedural flesh grafts (Blender): metaball flesh masses and surface veins, bone spurs, chitin egg-sac nodules,
placed on a host mesh by rays from a centre, skinned to the host's nearest bones. Every graft face carries the integer
face attribute 'graft' (1 flesh, 2 bone spur, 3 chitin nodule); host faces get 0 when joined."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree

FLESH, SPUR, NODULE = 1, 2, 3
MB = 0.575   # a metaball's surface radius / its radius (stiffness 2, threshold 0.6, measured)


class Host:
    def __init__(self, obj):
        self.obj = obj
        dg = bpy.context.evaluated_depsgraph_get()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.faces.ensure_lookup_table()
        self.bm = bm
        self.bvh = BVHTree.FromBMesh(bm)
        self.groups = {g.index: g.name for g in obj.vertex_groups}

    def hit(self, centre, direction, reach=4.0):
        d = Vector(direction).normalized()
        loc, nrm, idx, dist = self.bvh.ray_cast(Vector(centre) + d * reach, -d)
        if loc is None:
            raise RuntimeError(f'no surface along {tuple(direction)}')
        if nrm.dot(d) < 0:
            nrm = -nrm
        return loc, nrm, idx

    def surface(self, p):
        loc, nrm, idx, dist = self.bvh.find_nearest(Vector(p))
        return loc, nrm, idx

    def signed(self, p):
        loc, nrm, idx, dist = self.bvh.find_nearest(Vector(p))
        return (Vector(p) - loc).dot(nrm)

    def bone_at(self, p):
        """Dominant bone (vertex group name) of the host face nearest p."""
        loc, nrm, idx, dist = self.bvh.find_nearest(Vector(p))
        face = self.obj.data.polygons[idx]
        acc = {}
        for vi in face.vertices:
            for g in self.obj.data.vertices[vi].groups:
                acc[g.group] = acc.get(g.group, 0.0) + g.weight
        return self.groups[max(acc, key=acc.get)]


def basis(n):
    n = Vector(n).normalized()
    t1 = n.cross(Vector((0, 0, 1)))
    if t1.length < 1e-3:
        t1 = n.cross(Vector((1, 0, 0)))
    t1.normalize()
    return t1, n.cross(t1).normalized(), n


class Flesh:
    """One metaball system; add masses and veins, then build() a decimated mesh."""

    def __init__(self, name, resolution=0.018):
        self.mb = bpy.data.metaballs.new(name)
        self.mb.resolution = resolution
        self.mb.render_resolution = resolution
        self.mb.threshold = 0.6
        self.obj = bpy.data.objects.new(name, self.mb)
        bpy.context.scene.collection.objects.link(self.obj)

    def blob(self, c, n, r, flat=0.55, stretch=1.0, t_dir=None, stiffness=2.0):
        el = self.mb.elements.new(type='ELLIPSOID')
        t1, t2, nn = basis(n)
        if t_dir is not None:
            t1 = (Vector(t_dir) - nn * Vector(t_dir).dot(nn)).normalized()
            t2 = nn.cross(t1)
        m = Matrix((t1, t2, nn)).transposed()
        el.co = Vector(c)
        el.rotation = m.to_quaternion()
        el.radius = r / MB
        el.size_x, el.size_y, el.size_z = stretch, 1.0, flat
        el.stiffness = stiffness
        return el

    def capsule(self, a, b, r, stiffness=2.0):
        a, b = Vector(a), Vector(b)
        el = self.mb.elements.new(type='CAPSULE')
        d = b - a
        el.co = (a + b) / 2
        el.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
        el.radius = r / MB
        el.size_x = d.length / 2
        el.stiffness = stiffness
        return el

    def mass(self, host, centre, direction, r, lobes=3, flat=0.6, spread=0.8, rise=0.25, seed=0, along=None):
        """A lumpy mass bursting from the host where the ray along direction meets it."""
        rnd = random.Random(seed)
        p, n, _ = host.hit(centre, direction)
        t1, t2, _ = basis(n)
        if along is not None:
            t1 = (Vector(along) - n * Vector(along).dot(n)).normalized()
            t2 = n.cross(t1)
        self.blob(p + n * r * rise, n, r, flat, 1.15, t1)
        for k in range(lobes):
            a = 2 * math.pi * (k + rnd.random() * 0.6) / max(lobes, 1)
            off = t1 * math.cos(a) * r * spread * (1.0 if along is None else 1.6) + t2 * math.sin(a) * r * spread
            q, qn, _ = host.surface(p + off)
            rr = r * (0.45 + 0.35 * rnd.random())
            self.blob(q + qn * rr * rise, qn, rr, flat * (0.8 + 0.4 * rnd.random()), 1.0 + 0.5 * rnd.random())
        return p, n

    def roots(self, host, centre, direction, count, length, r, seed=0):
        """Short tapering veins radiating from a mass across the surface (the graft 'growing through')."""
        rnd = random.Random(seed + 100)
        d0 = Vector(direction).normalized()
        t1, t2, _ = basis(d0)
        for k in range(count):
            a = 2 * math.pi * (k + rnd.random() * 0.7) / count
            d1 = (d0 + (t1 * math.cos(a) + t2 * math.sin(a)) * length * (0.7 + 0.6 * rnd.random())).normalized()
            self.vein(host, centre, d0, d1, r * (0.8 + 0.4 * rnd.random()), r * 0.35, steps=6, wiggle=0.12,
                      seed=seed * 10 + k)

    def vein(self, host, centre, d0, d1, r0, r1=None, steps=10, wiggle=0.08, seed=1, lift=0.35):
        rnd = random.Random(seed)
        r1 = r0 * 0.55 if r1 is None else r1
        d0, d1 = Vector(d0).normalized(), Vector(d1).normalized()
        pts = []
        side = d0.cross(d1)
        side = side.normalized() if side.length > 1e-4 else basis(d0)[0]
        for i in range(steps + 1):
            t = i / steps
            d = d0.slerp(d1, t) if d0.angle(d1) > 1e-3 else d0
            d = (d + side * wiggle * math.sin(t * math.pi * 2.3 + rnd.random() * 6) * math.sin(t * math.pi)).normalized()
            try:
                p, n, _ = host.hit(centre, d)
            except RuntimeError:
                continue
            r = r0 + (r1 - r0) * t
            if pts and (p - pts[-1][0]).length > 0.25 * (d0.angle(d1) + 0.2) * (p - Vector(centre)).length:
                continue        # the ray jumped to another part: skip the point
            pts.append((p + n * r * lift, r))
        for (a, ra), (b, rb) in zip(pts, pts[1:]):
            self.capsule(a, b, (ra + rb) / 2)
        return pts

    def clear(self, points, radius):
        """Remove elements that would reach within `radius` of any point (keep flesh off moving joints)."""
        from mathutils.kdtree import KDTree
        kd = KDTree(len(points))
        for i, p in enumerate(points):
            kd.insert(Vector(p), i)
        kd.balance()
        gone = 0
        for el in list(self.mb.elements):
            reach = el.radius * MB * max(el.size_x, el.size_y, el.size_z, 1.0)
            if el.type == 'CAPSULE':
                reach = el.radius * MB + el.size_x
            if kd.find(el.co)[2] < radius + reach:
                self.mb.elements.remove(el)
                gone += 1
        print('FLESH clear', self.mb.name, gone, 'elements removed')

    def clear_swept(self, host_obj, bone, pivot, degrees, radius, step=4):
        """clear() against every vertex of `bone` (dominant) turned about the vertical axis through pivot by
        -degrees..+degrees (a scanning head)."""
        import math as m
        gi = host_obj.vertex_groups[bone].index
        pts = []
        pv = Vector(pivot)
        for v in host_obj.data.vertices:
            g = max(v.groups, key=lambda x: x.weight, default=None)
            if g is None or g.group != gi:
                continue
            q = host_obj.matrix_world @ v.co - pv
            for a in range(-degrees, degrees + 1, step):
                c, s_ = m.cos(m.radians(a)), m.sin(m.radians(a))
                pts.append(pv + Vector((q.x * c - q.y * s_, q.x * s_ + q.y * c, q.z)))
        self.clear(pts, radius)
        return pts

    def chain(self, points, r0, r1):
        """A free tendril through explicit points (for arms)."""
        n = len(points) - 1
        for i in range(n):
            self.capsule(points[i], points[i + 1], r0 + (r1 - r0) * (i + 0.5) / n)

    def build(self, host, target_tris, seed=3, amp=0.012, freq=9.0, cull_depth=0.03):
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(self.obj.evaluated_get(dg))
        ob = bpy.data.objects.new(self.obj.name + '_mesh', me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.data.objects.remove(self.obj, do_unlink=True)
        print('FLESH raw', self.mb.name, len(me.polygons))
        # lumpy, ridged surface (veins and folds), along the normal
        me.calc_loop_triangles()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.normal_update()
        off = Vector((seed * 3.1, seed * 1.7, seed * 0.3))
        for v in bm.verts:
            p = v.co * freq + off
            lump = noise.noise(p * 0.45)
            ridge = 1.0 - abs(noise.noise(p * 1.3 + off))
            v.co += v.normal * amp * (1.2 * lump + 0.8 * ridge * ridge)
        bm.to_mesh(me)
        bm.free()
        # decimate to the budget, then drop faces buried deep inside the host
        mod = ob.modifiers.new('dec', 'DECIMATE')
        ntri = sum(len(f.vertices) - 2 for f in me.polygons)
        mod.ratio = min(1.0, target_tris * 1.1 / max(ntri, 1))
        apply(ob)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        dead = [f for f in bm.faces if host.signed(f.calc_center_median()) < -cull_depth
                and all(host.signed(v.co) < -cull_depth * 0.5 for v in f.verts)]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()
        for p in ob.data.polygons:
            p.use_smooth = True
        tag(ob, FLESH)
        print('FLESH', ob.name, len(ob.data.polygons), 'tris after cull')
        return ob


def apply(ob):
    for o in bpy.context.scene.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def tag(ob, value):
    a = ob.data.attributes.get('graft') or ob.data.attributes.new('graft', 'INT', 'FACE')
    a.data.foreach_set('value', [value] * len(ob.data.polygons))


def spur(name, root, direction, length, r0, bend=(0, 0, 0), sides=7, rings=7, sink=0.05):
    """A curved, tapering bone horn; open root ring buried `sink` behind root."""
    d = Vector(direction).normalized()
    bend = Vector(bend)
    t1, t2, _ = basis(d)
    verts, faces = [], []
    for i in range(rings):
        t = i / (rings - 1)
        c = Vector(root) - d * sink + d * (length + sink) * t + bend * (t * t) * length
        r = r0 * (1 - t) ** 0.85 if i < rings - 1 else 0.0
        if i == rings - 1:
            verts.append(c)
            break
        # flatten the section a little along the bend (a horn, not a cone)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(c + t1 * math.cos(a) * r * 1.15 + t2 * math.sin(a) * r * 0.85)
    for i in range(rings - 2):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides))
            faces.append((a, b + sides, a + sides))
    tip = len(verts) - 1
    base = (rings - 2) * sides
    for k in range(sides):
        faces.append((base + k, base + (k + 1) % sides, tip))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    fix_outward(ob)
    for p in me.polygons:
        p.use_smooth = True
    tag(ob, SPUR)
    return ob


def nodule(name, centre, normal, r, flat=0.8, seg=10, ring=7, seed=0):
    """A chitin egg sac: an ellipsoid, slightly lumpy, half sunk along -normal."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    t1, t2, n = basis(normal)
    m = Matrix((t1 * r, t2 * r * 0.92, n * r * flat)).transposed()
    off = Vector((seed * 2.3, seed * 0.7, 1.1))
    for v in bm.verts:
        v.co = Vector(centre) + m @ (v.co * (1 + 0.06 * noise.noise(v.co * 2.5 + off)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    tag(ob, NODULE)
    return ob


def fix_outward(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def skin(ob, host, rigid=False, smooth=3):
    """Vertex groups from the host's nearest faces; rigid=True gives every vertex the bone at the object's root
    (its first vertex) at weight 1."""
    for g in host.obj.vertex_groups:
        if g.name not in ob.vertex_groups:
            ob.vertex_groups.new(name=g.name)
    if rigid:
        root = ob.matrix_world @ ob.data.vertices[0].co
        bone = rigid if isinstance(rigid, str) else host.bone_at(root)
        ob.vertex_groups[bone].add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        return bone
    mod = ob.modifiers.new('dt', 'DATA_TRANSFER')
    mod.object = host.obj
    mod.use_vert_data = True
    mod.data_types_verts = {'VGROUP_WEIGHTS'}
    mod.vert_mapping = 'POLYINTERP_NEAREST'
    mod.layers_vgroup_select_src = 'ALL'
    mod.layers_vgroup_select_dst = 'NAME'
    apply(ob)
    if smooth:
        bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
        bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=smooth)
        bpy.ops.object.vertex_group_normalize_all(lock_active=False)
        bpy.ops.object.mode_set(mode='OBJECT')
    return None


def join_into(host_obj, parts, material_index=0):
    for ob in parts:
        for p in ob.data.polygons:
            p.material_index = 0
        if not ob.data.materials:
            ob.data.materials.append(host_obj.data.materials[material_index])
        else:
            ob.data.materials[0] = host_obj.data.materials[material_index]
    for o in bpy.context.scene.objects:
        o.select_set(o in parts or o == host_obj)
    bpy.context.view_layer.objects.active = host_obj
    bpy.ops.object.join()
