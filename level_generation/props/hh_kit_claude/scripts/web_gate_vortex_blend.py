"""The Ancient gate's vortex card (lane PG), added by blend_stage.py's export stage for hh_web_gate.

Finds the ring's opening in LOD0 (the gate stands in Blender's X/Z plane, its faces along -Y/+Y): the triangles are
drawn onto a front-on grid, the empty region round the ring's middle is flood-filled, and its extent gives the oval.
An oval fan in the frame's middle plane covers it; texture coordinates span one flipbook frame, the frame's rim
circle (web_gate_vortex.RIM of 0.5) on the opening's edge. Material: the 4 x 4 lightning flipbook, additive, unlit
(finalize.py sets blend, both faces and unlit for flipbook materials).
"""
import math
import os

import bmesh
import bpy
import numpy as np

RIM = 0.47
FRAMES = (4, 4, 12)        # columns, rows, frames per second


def opening(obj, cell=0.02):
    """(centre x, centre z, half width, half height, middle y) of the ring's opening, in Blender metres."""
    me = obj.data
    co = np.array([v.co[:] for v in me.vertices])
    tris = np.array([p.vertices[:] for p in me.polygons if len(p.vertices) == 3])
    lo, hi = co.min(0), co.max(0)
    nx, nz = int((hi[0] - lo[0]) / cell) + 3, int((hi[2] - lo[2]) / cell) + 3
    grid = np.zeros((nz, nx), bool)
    gx_all = (co[:, 0] - lo[0]) / cell + 1
    gz_all = (co[:, 2] - lo[2]) / cell + 1
    for t in tris:
        px, pz = gx_all[t], gz_all[t]
        i0, i1 = int(math.floor(px.min())), int(math.ceil(px.max()))
        j0, j1 = int(math.floor(pz.min())), int(math.ceil(pz.max()))
        xs, zs = np.meshgrid(np.arange(i0, i1 + 1) + 0.5, np.arange(j0, j1 + 1) + 0.5)
        inside = np.ones(xs.shape, bool)
        area = (px[1] - px[0]) * (pz[2] - pz[0]) - (px[2] - px[0]) * (pz[1] - pz[0])
        if abs(area) < 1e-9:
            continue
        for a, b in ((0, 1), (1, 2), (2, 0)):
            edge = (px[b] - px[a]) * (zs - pz[a]) - (pz[b] - pz[a]) * (xs - px[a])
            inside &= edge * math.copysign(1.0, area) >= -0.5 * math.hypot(px[b] - px[a], pz[b] - pz[a])
        block = grid[j0:j1 + 1, i0:i1 + 1]
        block |= inside[:block.shape[0], :block.shape[1]]
    empty = ~grid
    # The opening: the empty region round the middle of the ring's upper part (the ring is above the platform).
    upper = co[co[:, 2] > lo[2] + 0.35 * (hi[2] - lo[2])]
    cx = (upper[:, 0].min() + upper[:, 0].max()) / 2
    cz = lo[2] + 0.5 * (hi[2] - lo[2])
    gx, gz = int((cx - lo[0]) / cell) + 1, int((cz - lo[2]) / cell) + 1
    if not empty[gz, gx]:
        raise SystemExit('VORTEX: the ring middle is not empty')
    region = np.zeros_like(empty)
    region[gz, gx] = True
    while True:
        grown = region.copy()
        grown[1:] |= region[:-1]
        grown[:-1] |= region[1:]
        grown[:, 1:] |= region[:, :-1]
        grown[:, :-1] |= region[:, 1:]
        grown &= empty
        if (grown == region).all():
            break
        region = grown
    zs, xs = np.nonzero(region)
    if xs.min() == 0 or zs.min() == 0 or xs.max() >= nx - 1 or zs.max() >= nz - 1:
        raise SystemExit('VORTEX: the opening is not closed by the ring')
    x0, x1 = lo[0] + (xs.min() - 1) * cell, lo[0] + (xs.max() - 1 + 1) * cell
    z0, z1 = lo[2] + (zs.min() - 1) * cell, lo[2] + (zs.max() - 1 + 1) * cell
    # Middle plane: the median depth of the vertices round the opening's edge.
    near = co[(np.abs(co[:, 0] - (x0 + x1) / 2) < (x1 - x0) / 2 + 0.4)
              & (co[:, 2] > z0 - 0.4) & (co[:, 2] < z1 + 0.4)]
    y = float(np.median(near[:, 1]))
    return (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, y


def material(atlas):
    mat = bpy.data.materials.new('HHWebGateVortex')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(atlas)
    tex.image.colorspace_settings.name = 'sRGB'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    try:
        mat.blend_method = 'BLEND'
    except (AttributeError, TypeError):
        pass
    mat['openyamm_flipbook'] = list(FRAMES)
    mat['openyamm_additive'] = True
    mat['openyamm_specular'] = 0.0
    return mat


def add(obj, atlas, overlap=1.0, segments=64):
    cx, cz, hx, hz, y = opening(obj)
    # The frame's rim circle (RIM) lands on the opening's edge (times overlap); the fan covers the whole circle.
    ax, az = hx * overlap * 0.5 / RIM, hz * overlap * 0.5 / RIM
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    centre = bm.verts.new((cx, y, cz))
    ring = [bm.verts.new((cx + ax * math.cos(2 * math.pi * k / segments), y,
                          cz + az * math.sin(2 * math.pi * k / segments))) for k in range(segments)]
    for k in range(segments):
        a, b = ring[k], ring[(k + 1) % segments]
        face = bm.faces.new((centre, a, b))
        for loop in face.loops:
            co = loop.vert.co
            loop[uv].uv = (0.5 + (co.x - cx) / (2 * ax), 0.5 + (co.z - cz) / (2 * az))
    me = bpy.data.meshes.new('Vortex')
    bm.to_mesh(me)
    bm.free()
    vortex = bpy.data.objects.new('Vortex', me)
    bpy.context.scene.collection.objects.link(vortex)
    me.materials.append(material(atlas))
    print(f'VORTEX centre ({cx:.3f}, {y:.3f}, {cz:.3f}) opening {2 * hx:.3f} x {2 * hz:.3f} m, card {2 * ax:.3f} x '
          f'{2 * az:.3f} m')
    add_studs(obj, (cx, cz, hx, hz, y))
    return vortex


# The loading screen's light studs: pale-blue glowing ovals in a row round the inner band, on both faces. Meshy's
# paint has none, so they are geometry: flattened ellipsoids sunk into the band's face, long along the ring.
STUDS = 16
STUD_OFFSET = 0.13          # from the opening's edge out onto the inner band (m)
STUD_SIZE = (0.34, 0.18, 0.08)   # along the ring, across it, proud of the face (m)


def stud_material():
    mat = bpy.data.materials.new('HHWebGateStud')
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.2, 0.5, 1.0, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.25
    bsdf.inputs['Emission Color'].default_value = (0.12, 0.42, 1.0, 1.0)
    bsdf.inputs['Emission Strength'].default_value = 2.5
    mat['openyamm_pulse'] = [0.25, 2.2]
    mat['openyamm_specular'] = 0.6
    return mat


def add_studs(obj, op):
    from mathutils import Matrix, Vector
    cx, cz, hx, hz, mid_y = op
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    bm.loops.layers.uv.verify()
    placed = 0
    for side in (-1, 1):                       # -1: the front face (glTF +Z), +1: the back
        for k in range(STUDS):
            a = 2 * math.pi * (k + 0.5) / STUDS
            x = cx + (hx + STUD_OFFSET) * math.cos(a)
            z = cz + (hz + STUD_OFFSET) * math.sin(a)
            hit, location, normal, _ = obj.ray_cast(Vector((x, mid_y + side * 5.0, z)), Vector((0, -side, 0)),
                                                    depsgraph=depsgraph)
            if not hit or abs(location.y - mid_y) > 1.2:
                continue
            # Long axis along the ring's tangent, flat against the face.
            tx, tz = -(hx + STUD_OFFSET) * math.sin(a), (hz + STUD_OFFSET) * math.cos(a)
            tangent = Vector((tx, 0, tz)).normalized()
            across = Vector((0, 1, 0)).cross(tangent).normalized()
            basis = Matrix((tangent * STUD_SIZE[0] / 2, across * STUD_SIZE[1] / 2,
                            Vector((0, side, 0)) * STUD_SIZE[2] / 2)).transposed()
            centre = location + Vector((0, side * 0.01, 0))
            sphere = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=5, radius=1.0, calc_uvs=True)
            bmesh.ops.transform(bm, verts=sphere['verts'], matrix=Matrix.Translation(centre) @ basis.to_4x4())
            placed += 1
    me = bpy.data.meshes.new('Studs')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    studs = bpy.data.objects.new('Studs', me)
    bpy.context.scene.collection.objects.link(studs)
    me.materials.append(stud_material())
    print(f'STUDS {placed} of {2 * STUDS}, {len(me.polygons)} faces')
    return studs
