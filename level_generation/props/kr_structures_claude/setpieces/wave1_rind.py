"""Wave 1 set pieces (route B; P_INVENTORY.md section 2; wave1.py sizes): the Rind's ice and the monorail.

- kr_ice_shelf: a slab of blue ice 768 x 384 x 256 with a ragged front lip and five short icicles under it (R00's
  shelves over the leaks, 150 hit points); origin at its bottom (the lowest icicle tip), hung from the ridge.
- kr_icicle: a six-sided cone 96 across at the top, 320 long, origin at its tip (place it 320 under the hang point).
- kr_ice_blister: a dome of clear ice 768 across and 320 high (R00 room 6; a Rime Walker stands inside, so it is
  thin and clear: alpha 0.35, both sides drawn).
- kr_ice_case: a faceted block of ice 512 x 384 x 352 round a canister (loot canisters 6 and 7).
- kr_rail_pylon: the monorail's pylon, 768 tall, a tapering alloy column (192 to 128) with a saddle along x under
  the beam; collides by its row's radius.
- kr_rail_beam: the beam, 1,024 long along x, 128 wide, 96 tall, alloy with the cyan light strip (kr_ratrim) on both
  sides; out of reach (place its foot 768 up, on the pylons).

Pictures: lane T's finished faces (kore/art/textures/finished/): kr_raice (ice), kr_rawall (alloy), kr_ratrim
(the rail with its cyan strip), embedded at x2. Ice is alpha-blended with openyamm_translucency (the sky through it).
Map units, origin at the bottom centre, front toward -Y (glTF +Z).
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sp  # noqa: E402

FIN = os.path.join(_sp.KORE_ART, 'textures', 'finished')
REP = 256.0   # map units a picture repeat (a 256 logical tile)


def ice_mat(name, alpha, double=False):
    m = _sp.material(name, base=os.path.join(FIN, 'kr_raice_x2.png'), roughness=0.15, blend=True, double=double,
                     extras={'openyamm_translucency': 0.4, 'openyamm_specular': 0.6})
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Alpha'].default_value = alpha
    return m


def alloy_mat(name, pic='kr_rawall_x2.png'):
    return _sp.material(name, base=os.path.join(FIN, pic), roughness=0.45, metallic=0.3)


def box_uv(ob, rep=REP):
    """Planar UVs by each face's dominant axis, in map units / rep (one texel a unit at x2 for 256 tiles)."""
    me = ob.data
    layer = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u, v = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][ax]
            layer.data[li].uv = (u / rep, v / rep)


def from_bmesh(name, bm, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    box_uv(ob)
    return ob


def cone(bm, cx, cy, ztop, length, r, sides=6, jitter=0.15, seed=0):
    import random
    rng = random.Random(seed)
    ring = []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        rr = r * (1 + rng.uniform(-jitter, jitter))
        ring.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), ztop)))
    tip = bm.verts.new((cx + rng.uniform(-0.1, 0.1) * r, cy + rng.uniform(-0.1, 0.1) * r, ztop - length))
    bm.faces.new(list(reversed(ring)))
    for i in range(sides):
        bm.faces.new((ring[(i + 1) % sides], ring[i], tip))


def icicle():
    _sp.reset()
    bm = bmesh.new()
    cone(bm, 0, 0, 320.0, 320.0, 48.0, sides=6, seed=3)
    from_bmesh('kr_icicle', bm, ice_mat('kr_ice', 0.7))
    _sp.export('kr_icicle')


def ice_shelf():
    _sp.reset()
    import random
    rng = random.Random(11)
    bm = bmesh.new()
    w, d, t, hang = 768.0, 384.0, 112.0, 144.0      # slab thickness; the icicles hang 144 under it
    z0 = hang
    # The slab: a ragged front edge (seven points), a straight back edge against the ridge.
    front = [(-w / 2 + w * i / 6, -d / 2 + rng.uniform(-24, 24)) for i in range(7)]
    bot = [bm.verts.new((x, y, z0 + rng.uniform(0, 16))) for x, y in front] + \
          [bm.verts.new((w / 2, d / 2, z0)), bm.verts.new((-w / 2, d / 2, z0))]
    top = [bm.verts.new((v.co.x * 0.96, v.co.y * 0.96 + 8, z0 + t + rng.uniform(-8, 8))) for v in bot]
    n = len(bot)
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    for k, x in enumerate((-288, -150, -20, 120, 260)):
        cone(bm, x, -d / 2 + 60 + rng.uniform(0, 40), z0 + 8, rng.uniform(90, hang + 8), rng.uniform(26, 40), seed=k)
    from_bmesh('kr_ice_shelf', bm, ice_mat('kr_ice', 0.7))
    _sp.export('kr_ice_shelf')


def blister():
    _sp.reset()
    bm = bmesh.new()
    rx, h, rings, sides = 384.0, 320.0, 4, 16
    verts = []
    for k in range(rings + 1):
        phi = (math.pi / 2) * k / rings
        rr, z = rx * math.cos(phi), h * math.sin(phi)
        if k == rings:
            verts.append([bm.verts.new((0, 0, h))])
            break
        verts.append([bm.verts.new((rr * math.cos(2 * math.pi * i / sides), rr * math.sin(2 * math.pi * i / sides), z))
                      for i in range(sides)])
    for k in range(rings - 1):
        a, b = verts[k], verts[k + 1]
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    a, top = verts[rings - 1], verts[rings][0]
    for i in range(sides):
        bm.faces.new((a[i], a[(i + 1) % sides], top))
    from_bmesh('kr_ice_blister', bm, ice_mat('kr_ice_clear', 0.35, double=True), smooth=True)
    _sp.export('kr_ice_blister')


def ice_case():
    _sp.reset()
    import random
    rng = random.Random(7)
    bm = bmesh.new()
    w, d, h = 512.0, 384.0, 352.0
    bot = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    vb = [bm.verts.new((x + rng.uniform(-16, 16), y + rng.uniform(-16, 16), 0.0)) for x, y in bot]
    vt = [bm.verts.new((x * 0.82 + rng.uniform(-20, 20), y * 0.8 + rng.uniform(-20, 20), h + rng.uniform(-24, 0)))
          for x, y in bot]
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    from_bmesh('kr_ice_case', bm, ice_mat('kr_ice', 0.55))
    _sp.export('kr_ice_case')


def pylon():
    _sp.reset()
    bm = bmesh.new()
    H, rb, rt = 768.0, 96.0, 64.0
    ring_b = [bm.verts.new((sx * rb, sy * rb, 0.0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ring_t = [bm.verts.new((sx * rt, sy * rt, H - 64)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(list(reversed(ring_b)))
    bm.faces.new(ring_t)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))
    from_bmesh('pylon_column', bm, alloy_mat('kr_pylon_alloy'))
    # The saddle along x: 256 long, 160 wide, 64 tall, under the beam (the column's top at H - 64).
    sad = bmesh.new()
    bmesh.ops.create_cube(sad, size=1.0)
    for v in sad.verts:
        v.co.x *= 256.0
        v.co.y *= 160.0
        v.co.z = v.co.z * 64.0 + H - 32.0
    from_bmesh('pylon_saddle', sad, alloy_mat('kr_pylon_trim', 'kr_ratrim_x2.png'))
    _sp.export('kr_rail_pylon')


def beam():
    _sp.reset()
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= 1024.0
        v.co.y *= 128.0
        v.co.z = (v.co.z + 0.5) * 96.0
    ob = from_bmesh('kr_rail_beam', bm, alloy_mat('kr_beam_trim', 'kr_ratrim_x2.png'))
    # The cyan strip along the middle of each side: v across the 96 tall side once (the trim's 256 x 64 picture),
    # u along the beam every 256.
    me = ob.data
    layer = me.uv_layers[0]
    for poly in me.polygons:
        n = poly.normal
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(n.y) > 0.5:
                layer.data[li].uv = (co.x / 256.0, co.z / 96.0)
            else:
                layer.data[li].uv = (co.x / 256.0, 0.1 + 0.05 * (co.y / 64.0))
    _sp.export('kr_rail_beam')


if __name__ == '__main__':
    icicle()
    ice_shelf()
    blister()
    ice_case()
    # kr_rail_pylon and kr_rail_beam: setpieces/wave1_rail2.py since stint 3 (slender, cream, after first_v2).
