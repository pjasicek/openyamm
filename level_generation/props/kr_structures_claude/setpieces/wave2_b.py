"""Wave 2's Blender-made decorations for lane D (route B, no Meshy):

- kr_fungus_cap (D06 the Hollow's four shelf-fungus landings, lane D's request 19:45): a bracket fungus 1,280 along the
  wall, 1,024 out from it and 448 tall, in three overlapping lobes, its back flat (Blender +Y, glTF -Z: the back on
  the wall, the front toward glTF +Z), its top flat at 448 so lane D's landing slab lies on it and reads as the cap,
  the underside ribbed in lane T's kr_hwfung (shelf-fungus steps), the rim lighter. Origin at the bottom centre of its
  footprint (the back 512 behind the origin). No collision (the slab carries the party).
- kr_impeller (D03 Pump hall, four, lane D's request 19:40): a five-bladed alloy impeller 1,024 across with a hub and
  a rim ring, its axis along Blender -Y (glTF +Z, the front out of the recess); one rigid mesh node, so the clip
  `spin` (tools/add_spin.py: one turn in 4 s about its axis, looping; the binding's `idle: spin`) turns the whole
  model. Origin at the rim's bottom.
Pictures are lane T's finished faces, read in place.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402

FIN = os.path.join(_sp.KORE_ART, 'textures', 'finished')


def pic(name):
    for suffix in ('_x2.png', '.png'):
        p = os.path.join(FIN, name + suffix)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def planar_uvs(ob, scale, axis='z'):
    """Box-projected UVs, one picture every `scale` units."""
    me = ob.data
    layer = me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
    for poly in me.polygons:
        n = poly.normal
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) > 0.6:
                u, v = co.x, co.y
            elif abs(n.x) > abs(n.y):
                u, v = co.y, co.z
            else:
                u, v = co.x, co.z
            layer.data[li].uv = (u / scale, v / scale)


def fungus_cap():
    _sp.reset()
    fung = _sp.material('kr_capfung', base=pic('kr_hwfung'), roughness=0.9)
    rim = _sp.material('kr_caprim', base=pic('kr_hwfung'), tint=(1.18, 1.12, 1.0), roughness=0.9)
    verts, faces, mats = [], [], []
    # Three lobes (centre x, half-width, reach out from the wall, top z, thickness): the middle one widest and highest.
    lobes = [(0.0, 420.0, 1024.0, 448.0, 448.0), (-330.0, 330.0, 820.0, 380.0, 280.0), (330.0, 330.0, 860.0, 400.0, 290.0)]
    back = 512.0
    steps = 9
    for cx, hw, reach, ztop, thick in lobes:
        base = len(verts)
        # rings round the lobe's half-ellipse (back at y = +512, out to y = 512 - reach): top rim, lip, belly, foot
        rings = [(1.0, ztop), (1.04, ztop - thick * 0.22), (0.86, ztop - thick * 0.6), (0.5, ztop - thick)]
        for f, z in rings:
            for i in range(steps + 1):
                a = math.pi * i / steps
                verts.append((cx + hw * f * math.cos(a) * -1.0, back - reach * f * math.sin(a), z))
        n = steps + 1
        for k in range(len(rings) - 1):
            for i in range(steps):
                a0, a1 = base + k * n + i, base + k * n + i + 1
                b0, b1 = base + (k + 1) * n + i, base + (k + 1) * n + i + 1
                faces.append((a0, a1, b1, b0))
                mats.append(1 if k == 0 else 0)
        # the flat top and the back wall face
        faces.append(tuple(base + i for i in range(n)))
        mats.append(1)
        last = base + (len(rings) - 1) * n
        faces.append(tuple(last + i for i in reversed(range(n))))
        mats.append(0)
    me = bpy.data.meshes.new('kr_fungus_cap')
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(fung)
    me.materials.append(rim)
    for poly, m in zip(me.polygons, mats):
        poly.material_index = m
    # every face outward: the lobes are convex, so test against the lobe's middle
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('kr_fungus_cap', me)
    bpy.context.scene.collection.objects.link(ob)
    me.uv_layers.new()
    planar_uvs(ob, 512.0)
    _sp.export('kr_fungus_cap')


def impeller():
    _sp.reset()
    alloy = _sp.material('kr_impalloy', base=pic('kr_rawall'), roughness=0.5, metallic=0.6)
    trim = _sp.material('kr_imptrim', base=pic('kr_ratrim'), roughness=0.45, metallic=0.7)
    R, depth = 512.0, 192.0
    cz = R                                            # the axis 512 over the origin (the rim's bottom)
    verts, faces, mats = [], [], []

    def quad_box(pts, m):
        b = len(verts)
        verts.extend(pts)
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            faces.append(tuple(b + i for i in f))
            mats.append(m)

    def ring(r_out, r_in, y0, y1, m, sides=20):
        b = len(verts)
        for r in (r_out, r_in):
            for y in (y0, y1):
                for i in range(sides):
                    a = 2 * math.pi * i / sides
                    verts.append((r * math.cos(a), y, cz + r * math.sin(a)))
        oa, ob_, ia, ib = b, b + sides, b + 2 * sides, b + 3 * sides
        for i in range(sides):
            j = (i + 1) % sides
            faces.extend([(oa + i, oa + j, ob_ + j, ob_ + i), (ia + j, ia + i, ib + i, ib + j),
                          (oa + j, oa + i, ia + i, ia + j), (ob_ + i, ob_ + j, ib + j, ib + i)])
            mats.extend([m] * 4)

    ring(R, R - 72, -depth / 2, depth / 2, 1)                          # the rim
    ring(150, 60, -depth / 2 - 40, depth / 2, 1, sides=12)             # the hub (open at its eye)
    for k in range(5):                                                 # five pitched blades
        a = 2 * math.pi * k / 5
        ca, sa = math.cos(a), math.sin(a)
        pitch = math.radians(28)
        pts = []
        for r, w in ((140, 150), (450, 240)):
            for s in (-1, 1):
                for t in (-1, 1):       # t: the blade's two faces (thickness 24)
                    x = r * ca - s * w / 2 * sa * math.cos(pitch)
                    z = r * sa + s * w / 2 * ca * math.cos(pitch)
                    y = s * w / 2 * math.sin(pitch) + t * 12
                    pts.append((x, y, cz + z))
        # order as a box: (root -s -t, root +s -t, root +s +t, root -s +t, tip ...)
        p = pts
        quad_box([p[0], p[2], p[3], p[1], p[4], p[6], p[7], p[5]], 0)
    me = bpy.data.meshes.new('kr_impeller')
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(alloy)
    me.materials.append(trim)
    for poly, m in zip(me.polygons, mats):
        poly.material_index = m
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.01)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('kr_impeller', me)
    bpy.context.scene.collection.objects.link(ob)
    me.uv_layers.new()
    planar_uvs(ob, 256.0)
    _sp.export('kr_impeller')


fungus_cap()
impeller()
