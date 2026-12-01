"""Orc props in prop space, built from the HD prop references (textures/props/*, orc_prop_tex.py). Writes
work/props.blend with objects SpearMesh, SwordMesh, StaffMesh, ShieldMesh and HelmMesh, each with 'UVMap' and its own
image material, and prints triangle counts.
Long props (spear, sword, staff) are lofted from the reference silhouette: one ring per sampled column, the ring's
half-width in the view plane = the alpha half-height times a radial factor, its depth = the same capped per region
(flat blades and guards, round shafts and pommels), UVs = planar projection of the reference (both faces).
Prop space: origin at the grip centre, +Y along the grip axis toward the business end (spear head, sword point, staff
crystal), X across in the reference's view plane, Z the depth.
Shield: a round dished steel disc, face normal +Z (outward), +Y along the forearm, origin on the forearm line at the
back plate; outer face textured from shield_front.png, inner face from shield_back.png, two strap loops on the back.
Helm: the Meshy Smart Topology of the skull-helm reference (meshy/helm_smart_topology_v1), normalised (origin at the
hood's inner centre, +Z up, facing -Y), textured per face from the front or the side reference by its normal
(atlas helm_atlas.png = front | side)."""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(HERE, *p)
bpy.ops.wm.read_factory_settings(use_empty=True)

LONG = {
    # length m, grip column, +Y toward increasing column?, radial factor, regions [(col from, col to, depth cap m or
    # None = round, radial factor override)]
    'spear': dict(length=1.85, grip=717, forward=True, sides=8, regions=[(0, 1215, None, 0.72), (1215, 1285, None, 0.75),
                                                                       (1285, 2000, 0.006, 0.75)]),
    'sword': dict(length=0.95, grip=255, forward=True, sides=8, regions=[(0, 130, None, 0.75), (130, 388, None, 0.72),
                                                                       (388, 442, 0.009, 1.0), (442, 2000, 0.0045, 1.0)]),
    'staff': dict(length=1.75, grip=710, forward=False, sides=8, regions=[(0, 262, None, 0.75), (262, 2000, None, 0.68)]),
}


def material(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(R('textures', 'props', img))
    m.node_tree.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.6
    return m


def finish(bm, name, mat):
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return o


info = {}
for name, cfg in LONG.items():
    P = json.load(open(R('textures', 'props', name + '_profile.json')))
    x0, y0, x1, y1 = P['box']; cols = {int(k): v for k, v in P['cols'].items()}
    PX = cfg['length'] / (x1 - x0)
    shaft = [(cols[c][0] + cols[c][1]) / 2 for c in cols if abs(c - cfg['grip']) < 300]
    axis_row = float(np.median(shaft))

    def region(c):
        for a, b, cap, rf in cfg['regions']:
            if a <= c < b:
                return cap, rf
        return None, 1.0
    # sample columns: every 6 px, plus every region border and both ends
    cs = sorted(set(list(range(x0, x1, 6)) + [x1 - 1] + [r[0] for r in cfg['regions'] if x0 < r[0] < x1]
                    + [r[0] - 1 for r in cfg['regions'] if x0 < r[0] < x1]))
    cs = [c for c in cs if c in cols]
    keep, last = [], None                      # adaptive: a ring where the silhouette changes, else every 36 px
    borders = {r[0] for r in cfg['regions']} | {r[0] - 1 for r in cfg['regions']} | {cs[0], cs[-1]}
    for i, c in enumerate(cs):
        hw = (cols[c][1] - cols[c][0]) / 2; cen = (cols[c][1] + cols[c][0]) / 2
        nxt = cs[min(i + 1, len(cs) - 1)]; nhw = (cols[nxt][1] - cols[nxt][0]) / 2
        if (last is None or c in borders or abs(hw - last[1]) > 1.5 or abs(cen - last[2]) > 1.5 or c - last[0] >= 36
                or abs(nhw - hw) > 1.5):
            keep.append(c); last = (c, hw, cen)
    cs = keep
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    N = cfg['sides']; rings = []
    for c in cs:
        top, bot = cols[c]; cen = (top + bot) / 2; hw = max(0.6, (bot - top) / 2)
        cap, rf = region(c)
        a_m = hw * PX * rf; b_m = a_m if cap is None else min(a_m, cap)
        y = (c - cfg['grip']) * PX * (1 if cfg['forward'] else -1)
        xc = (axis_row - cen) * PX
        ring = []
        for k in range(N):
            th = 2 * math.pi * k / N
            v = bm.verts.new((xc + a_m * math.cos(th), y, b_m * math.sin(th)))
            row = cen - hw * math.cos(th)
            ring.append((v, ((c - x0) / (x1 - x0), 1.0 - (row - y0) / (y1 - y0))))
        rings.append(ring)
    for ra, rb in zip(rings[:-1], rings[1:]):
        for k in range(N):
            k2 = (k + 1) % N
            q = (ra[k], ra[k2], rb[k2], rb[k]) if cfg['forward'] else (ra[k], rb[k], rb[k2], ra[k2])
            f = bm.faces.new([p[0] for p in q])
            for loop, p in zip(f.loops, q):
                loop[uvl].uv = p[1]
    for ring, flip in ((rings[0], cfg['forward']), (rings[-1], not cfg['forward'])):
        cen = bm.verts.new(sum((p[0].co for p in ring), Vector()) / N)
        cuv = tuple(np.mean([p[1] for p in ring], 0))
        for k in range(N):
            a_, b_ = ring[k], ring[(k + 1) % N]
            tri = (cen, b_[0], a_[0]) if flip else (cen, a_[0], b_[0])
            uvs = (cuv, b_[1], a_[1]) if flip else (cuv, a_[1], b_[1])
            f = bm.faces.new(tri)
            for loop, t in zip(f.loops, uvs):
                loop[uvl].uv = t
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = finish(bm, name.capitalize() + 'Mesh', material(name.capitalize() + 'Mat', name + '.png'))
    ys = [v.co.y for v in o.data.vertices]
    info[name] = {'tris': len(o.data.polygons), 'y_min': round(min(ys), 3), 'y_max': round(max(ys), 3)}

# ------------------------------------------------------------------ shield
RAD, DOME, RIM = 0.30, 0.07, 0.012
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
NA, NR = 32, 7
front_uv = lambda x, y: (0.25 + 0.245 * x / RAD, 0.5 + 0.49 * y / RAD)          # atlas: left half front
back_uv = lambda x, y: (0.75 - 0.245 * x / RAD, 0.5 + 0.49 * y / RAD)           # right half back (seen from behind)
dome_z = lambda s: 0.03 + DOME * (1 - s * s)


def disc(zf, uvf, flip, s0=0.0):
    rings = [[bm.verts.new((RAD * s * math.cos(2 * math.pi * j / NA), RAD * s * math.sin(2 * math.pi * j / NA), zf(s)))
              for j in range(NA)] for s in np.linspace(max(s0, 0.08), 1.0, NR)]
    for ra, rb in zip(rings[:-1], rings[1:]):
        for j in range(NA):
            j2 = (j + 1) % NA; q = [ra[j], rb[j], rb[j2], ra[j2]]
            if flip: q.reverse()
            f = bm.faces.new(q)
            for loop, v in zip(f.loops, q):
                loop[uvl].uv = uvf(v.co.x, v.co.y)
    c = bm.verts.new((0, 0, zf(0.0)))
    for j in range(NA):
        q = [c, rings[0][j], rings[0][(j + 1) % NA]]
        if flip: q.reverse()
        f = bm.faces.new(q)
        for loop, v in zip(f.loops, q):
            loop[uvl].uv = uvf(v.co.x, v.co.y)
    return rings


outer = disc(dome_z, front_uv, False)
inner = disc(lambda s: 0.03 + (DOME - 0.008) * (1 - s * s) - 0.006, back_uv, True)
# rolled rim joining the outer edge (z 0.03) to the inner edge (z 0.024), bulging outward
rim = []
for t in np.linspace(0, 1, 5):
    rr = RAD + RIM * math.sin(math.pi * t); z = 0.03 - 0.006 * t - 0.004 * math.sin(math.pi * t)
    rim.append([bm.verts.new((rr * math.cos(2 * math.pi * j / NA), rr * math.sin(2 * math.pi * j / NA), z)) for j in range(NA)])
rim[0] = outer[-1]; rim[-1] = inner[-1]
for ra, rb in zip(rim[:-1], rim[1:]):
    for j in range(NA):
        j2 = (j + 1) % NA; q = [ra[j], ra[j2], rb[j2], rb[j]]
        f = bm.faces.new(q)
        for loop, v in zip(f.loops, q):
            loop[uvl].uv = front_uv(0.985 * v.co.x / v.co.xy.length * RAD, 0.985 * v.co.y / v.co.xy.length * RAD)
# two leather strap loops across the forearm (forearm along +Y, under the inner face at z 0)
for yc in (-0.07, 0.10):
    for side in (1, -1):
        off = 0.0 if side > 0 else 0.004
        vs = [[bm.verts.new(((s - 0.5) * 0.15, yc + (a - 0.5) * 0.045, 0.024 - off - 0.05 * math.sin(math.pi * s)))
               for a in (0, 1)] for s in np.linspace(0, 1, 7)]
        for i in range(6):
            q = [vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]]
            if side < 0: q.reverse()
            f = bm.faces.new(q)
            for loop in f.loops:
                loop[uvl].uv = back_uv(-0.06 + 0.12 * (loop.vert.co.x + 0.075) / 0.15, 0.0 + 0.01 * (loop.vert.co.y - yc) / 0.045)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
shield = finish(bm, 'ShieldMesh', material('ShieldMat', 'shield_atlas.png'))
info['shield'] = {'tris': len(shield.data.polygons)}

# ------------------------------------------------------------------ skull helm (Meshy Smart Topology)
bpy.ops.import_scene.gltf(filepath=R('meshy', 'helm_smart_topology_v1', 'model_urls_glb.glb'))
src = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('SpearMesh', 'SwordMesh', 'StaffMesh', 'ShieldMesh'))
for o in bpy.data.objects:
    o.select_set(o == src)
bpy.context.view_layer.objects.active = src
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
src.parent = None
me = src.data; me.materials.clear()
co = np.array([tuple(v.co) for v in me.vertices]); lo, hi = co.min(0), co.max(0)
B = json.load(open(R('textures', 'props', 'boxes.json')))
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
for l in list(me.uv_layers):
    pass
uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    n = f.normal
    front = (-n.y) > abs(n.x) * 0.9
    for loop in f.loops:
        v = loop.vert.co
        vz = (v.z - lo[2]) / (hi[2] - lo[2])
        if front:      # camera at -Y: image right = +X
            u = (v.x - lo[0]) / (hi[0] - lo[0]); loop[uvl].uv = (0.5 * u, vz)
        else:          # side reference = view from -X (face to image right): image right = -Y; +X side mirrored
            u = (hi[1] - v.y) / (hi[1] - lo[1]); loop[uvl].uv = (0.5 + 0.5 * u, vz)
# normalise: origin at the hood's inner centre (x/y centre, z at the eye-socket line ~ 45 % up), metres, scale later
H = hi[2] - lo[2]
for v in bm.verts:
    v.co = Vector(((v.co.x - (lo[0] + hi[0]) / 2) / H, (v.co.y - (lo[1] + hi[1]) / 2) / H, (v.co.z - lo[2]) / H - 0.45))
bm.to_mesh(me); bm.free()
for l in [l.name for l in me.uv_layers if l.name != 'UVMap']:
    me.uv_layers.remove(me.uv_layers[l])
src.name = me.name = 'HelmMesh'; me.materials.append(material('HelmMat', 'helm_atlas.png'))
for p in me.polygons:
    p.use_smooth = True
info['helm'] = {'tris': len(me.polygons), 'note': 'unit height; scaled at export'}
for o in [o for o in bpy.data.objects if o.type != 'MESH']:
    bpy.data.objects.remove(o, do_unlink=True)
print('PROPS', json.dumps(info))
bpy.ops.wm.save_as_mainfile(filepath=R('work', 'props.blend'))
