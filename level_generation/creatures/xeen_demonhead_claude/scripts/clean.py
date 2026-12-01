"""Clean, reduce and complete the Demon head. Reads work/clean_v1.blend (+ work/pieces.npy), writes work/clean_v2.blend
with one mesh 'Head' and a face attribute 'part':
  0 face shell (Meshy piece 0: face, lips, chin; one open shell)      6 cheek nubs (26, 27)
  1 back ridges (the ribbed hood behind the face: 1, 4, 9, 13-18)     7 tendrils under the chin (19-25, 28-35, 42, 43)
  2 horns (2, 3)                                                      8 upper teeth (hand-built)
  3 cheek spikes (5, 6, 7, 8, 11, 12)                                 9 lower teeth (hand-built)
  4 crest bulbs (10 big, 36 small)                                    10 mouth interior (faces of piece 0 behind the
  5 eyes (38, 40: slanted almond shapes)                                 lips inside the opening: gums, palate, gullet)
Dropped: every Meshy tooth (37, 39, 41, 44-65: small, uneven, a sliver and one broken diagonal fang across the gap),
the slivers 66, 67. Teeth are rebuilt by hand along the Meshy rows' lip curves: upper 10 (two long canines), lower 8
(two canines), blocky rounded crowns, the lower row 1.5 cm behind the upper one (overbite, so the jaw can close).
Reduction: collapse decimation per part, triangulated. Writes work/head_info.json (rows, sockets, eye centres)."""
import bpy, bmesh, os, json, math
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v1.blend'))
mesh = bpy.data.objects['Head']
label = np.load(os.path.join(HERE, 'work', 'pieces.npy'))
co = np.array([tuple(v.co) for v in mesh.data.vertices])

PART = {0: 0, 2: 2, 3: 2, 10: 4, 36: 4, 38: 5, 40: 5, 26: 6, 27: 6}
PART.update({k: 1 for k in (1, 4, 9, 13, 14, 15, 16, 17, 18)})
PART.update({k: 3 for k in (5, 6, 7, 8, 11, 12)})
PART.update({k: 7 for k in (19, 20, 21, 22, 23, 24, 25, 28, 29, 30, 31, 32, 33, 34, 35, 42, 43)})
EYES = {}
for k in (38, 40):
    c = co[label == k]
    EYES['L' if c[:, 0].mean() > 0 else 'R'] = (c.mean(0) + np.array([0, -0.006, 0])).tolist()
CREST = co[label == 10].mean(0).tolist()

# lip curves (front-view centre lines of the Meshy rows; README "Teeth")
def up_y(x): return -0.270 + 3.2 * x * x
def up_root(x): return 0.396 - 0.2 * x * x
def lo_y(x): return -0.231 + 2.8 * x * x
def lo_root(x): return 0.186 + 2.3 * x * x


def mouth_interior(c):
    """Centroid inside the opening's front ellipse and behind the lip line."""
    return (c[0] / 0.185) ** 2 + ((c[2] - 0.30) / 0.112) ** 2 < 1.0 and c[1] > up_y(c[0]) + 0.028


bm = bmesh.new(); bm.from_mesh(mesh.data)
part_layer = bm.faces.layers.int.new('part')
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
drop_v = [v for v in bm.verts if int(label[v.index]) not in PART]
n_in = 0
for f in bm.faces:
    k = int(label[f.verts[0].index])
    p = PART.get(k, -1)
    if p == 0 and mouth_interior(f.calc_center_median()):
        p = 10; n_in += 1
    f[part_layer] = p
# the shell's own thin fang slivers across the opening (a long diagonal shard on the left, ragged bits at the
# corners): every face-shell face whose centre lies inside the opening's inner ellipse, then the shell scraps they
# leave (islands under 40 faces), then small holes (up to 14 edges) on the shell
slivers = [f for f in bm.faces if f[part_layer] == 0 and
           (f.calc_center_median().x / 0.175) ** 2 + ((f.calc_center_median().z - 0.30) / 0.088) ** 2 < 1.0]
bmesh.ops.delete(bm, geom=drop_v, context='VERTS')
bmesh.ops.delete(bm, geom=[f for f in slivers if f.is_valid], context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.faces.ensure_lookup_table()
seen = set(); scraps = []
for f in bm.faces:
    if f.index in seen or f[part_layer] not in (0, 10):
        continue
    stack = [f]; seen.add(f.index); isl = []
    while stack:
        x = stack.pop(); isl.append(x)
        for e in x.edges:
            for g in e.link_faces:
                if g.index not in seen and g[part_layer] in (0, 10):
                    seen.add(g.index); stack.append(g)
    if len(isl) < 40:
        scraps += isl
bmesh.ops.delete(bm, geom=scraps, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# peel fins (shell faces with two or more open edges: the flaps the cut leaves) until none are left near the mouth
peeled = 0
for it in range(12):
    fins = [f for f in bm.faces if f[part_layer] in (0, 10) and sum(1 for e in f.edges if e.is_boundary) >= 2
            and (f.calc_center_median().x / 0.26) ** 2 + ((f.calc_center_median().z - 0.30) / 0.18) ** 2 < 1.0]
    if not fins:
        break
    peeled += len(fins)
    bmesh.ops.delete(bm, geom=fins, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('FINS peeled', peeled)
# the crumpled stub on the lower lip's left (an 18-edge loop of folded triangles round (-0.08, -0.24, 0.19)): cut
# everything within 3.2 cm of it and let the hole fill below close it
stub = Vector((-0.08, -0.242, 0.192))
cut = [f for f in bm.faces if f[part_layer] in (0, 10) and (f.calc_center_median() - stub).length < 0.032]
bmesh.ops.delete(bm, geom=cut, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('STUB faces cut', len(cut))
# the holes the fang stubs leave on both lip edges (19-40 edges) and small ones elsewhere on the shell
edges = [e for e in bm.edges if e.is_boundary and e.link_faces[0][part_layer] in (0, 10)]
res = bmesh.ops.holes_fill(bm, edges=edges, sides=44)
res = bmesh.ops.triangulate(bm, faces=res['faces'])
for f in res['faces']:
    f[part_layer] = 0
bm.to_mesh(mesh.data); bm.free()
print('MOUTH interior faces', n_in, 'slivers cut', len(slivers), 'scrap faces', len(scraps), 'holes', len(res['faces']))

bpy.context.view_layer.objects.active = mesh
for o in bpy.data.objects: o.select_set(o == mesh)
tris0 = sum(len(p.vertices) - 2 for p in mesh.data.polygons)
# split by part (not by loose piece: the face shell and its interior stay one connected surface)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
RATIO = {0: 0.7, 1: 0.35, 2: 0.45, 3: 0.42, 4: 0.5, 5: 1.0, 6: 0.6, 7: 0.42, 10: 0.7}
parts_now = np.zeros(len(mesh.data.polygons), np.int32); mesh.data.attributes['part'].data.foreach_get('value', parts_now)
# face shell + interior are decimated together so their shared border stays welded
groups = {0: (0, 10), 1: (1,), 2: (2,), 3: (3,), 4: (4,), 5: (5,), 6: (6,), 7: (7,)}
objs = []
for g, members in groups.items():
    src = mesh.copy(); src.data = mesh.data.copy(); bpy.context.scene.collection.objects.link(src)
    bm = bmesh.new(); bm.from_mesh(src.data)
    pl = bm.faces.layers.int.get('part')
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[pl] not in members], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(src.data); bm.free()
    bpy.context.view_layer.objects.active = src
    if RATIO[g] < 1.0:
        m = src.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = RATIO[g]
        m.use_collapse_triangulate = True
        if g == 0:
            m.use_symmetry = False
        bpy.ops.object.modifier_apply(modifier='dec')
    objs.append(src)
bpy.data.objects.remove(mesh, do_unlink=True)
for o in bpy.data.objects: o.select_set(o in objs)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.join()
mesh = bpy.context.view_layer.objects.active; mesh.name = mesh.data.name = 'Head'


def relax_lips():
    """Flaps and pinched spikes the shell keeps along both lip edges (stubs of Meshy's fused teeth): in a band round
    the opening, vertices far from their neighbours' mean (over 0.45 of the mean edge length) are pulled onto it,
    25 rounds, then two light passes over the whole band. Border vertices of the shell stay put."""
    bm = bmesh.new(); bm.from_mesh(mesh.data); pl = bm.faces.layers.int.get('part')
    band = []
    for v in bm.verts:
        if not v.link_faces or any(f[pl] not in (0, 10) for f in v.link_faces) or v.is_boundary:
            continue
        c = v.co
        if (c.x / 0.24) ** 2 + ((c.z - 0.30) / 0.16) ** 2 < 1.0 and c.y < up_y(c.x) + 0.06:
            band.append(v)
    moved = set()
    for it in range(25):
        n = 0
        for v in band:
            nb = [e.other_vert(v).co for e in v.link_edges]
            m = sum(nb, Vector()) / len(nb)
            el = sum(((x - v.co).length for x in nb)) / len(nb)
            if (v.co - m).length > 0.45 * el:
                v.co = v.co.lerp(m, 0.7); n += 1; moved.add(v.index)
        if n == 0:
            break
    for it in range(2):
        new = {}
        for v in band:
            nb = [e.other_vert(v).co for e in v.link_edges]
            new[v] = v.co.lerp(sum(nb, Vector()) / len(nb), 0.35)
        for v, c in new.items():
            v.co = c
    bm.to_mesh(mesh.data); bm.free()
    print('LIPS relaxed', len(moved), 'of', len(band), 'band vertices')


relax_lips()


def add_geometry(build, part, smooth):
    bm2 = bmesh.new(); build(bm2)
    me2 = bpy.data.meshes.new('tmp'); bm2.to_mesh(me2); bm2.free()
    o2 = bpy.data.objects.new('tmp', me2); bpy.context.scene.collection.objects.link(o2)
    a = me2.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', [part] * len(me2.polygons))
    for p in me2.polygons: p.use_smooth = smooth
    for o in bpy.data.objects: o.select_set(o in (mesh, o2))
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.join()


SEG = 8


def tooth(bm, root, axis, tangent, length, half_w, half_d, canine, curl):
    """A crown lofted from root (embedded in the gum) along axis: superellipse sections (boxy molar, rounder canine),
    width along tangent, depth along axis x tangent; a closed root cap and a tip vertex. curl bends the tip backward
    (toward the gullet) by curl metres."""
    a = axis.normalized(); t = (tangent - a * tangent.dot(a)).normalized(); n = a.cross(t)
    back = n if n.dot(Vector((0, 1, 0))) > 0 else -n
    expo = 2.6 if canine else 5.0
    rings = []
    S = [0.0, 0.3, 0.6, 0.82, 0.94] if not canine else [0.0, 0.3, 0.55, 0.75, 0.9]
    for s in S:
        if canine:
            k = (1 - s) ** 0.85
        else:
            k = 1.0 - 0.12 * s if s < 0.8 else (1.0 - 0.12 * 0.8) * math.sqrt(max(0.0, 1 - ((s - 0.8) / 0.2) ** 2))
            k = max(k, 0.35)
        centre = root + a * (length * s) + back * (curl * s * s)
        ring = []
        for i in range(SEG):
            th = 2 * math.pi * (i + 0.5) / SEG
            c, si = math.cos(th), math.sin(th)
            u = math.copysign(abs(c) ** (2 / expo), c); v = math.copysign(abs(si) ** (2 / expo), si)
            ring.append(bm.verts.new(centre + t * (half_w * k * u) + n * (half_d * k * v)))
        rings.append(ring)
    tip = bm.verts.new(root + a * length + back * curl)
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for i in range(SEG):
            j = (i + 1) % SEG
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for i in range(SEG):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % SEG], tip))
    bm.faces.new(list(reversed(rings[0])))


def row(upper):
    rng = np.random.default_rng(7 if upper else 11)
    n = 10 if upper else 8
    span = 0.158 if upper else 0.124
    # positions by arc length along the lip curve
    xs = np.linspace(-span, span, 400)
    ys = np.array([up_y(x) if upper else lo_y(x) for x in xs])
    arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))])
    at = np.interp(np.linspace(0, arc[-1], n), arc, xs)
    canines = {1, n - 2}
    out = []

    def build(bm):
        for i, x in enumerate(at):
            x = float(x)
            y = up_y(x) if upper else lo_y(x)
            z = up_root(x) if upper else lo_root(x)
            dydx = 2 * (3.2 if upper else 2.8) * x
            tangent = Vector((1.0, dydx, 0.0)).normalized()
            canine = i in canines
            outer = i in (0, n - 1)
            jit = 1.0 + 0.06 * float(rng.standard_normal())
            if upper:
                length = (0.095 if canine else (0.058 if outer else 0.074)) * jit
                hw = (0.0150 if canine else (0.0140 if outer else 0.0168)) * jit
                hd = 0.0110
                axis = Vector((0.0, 0.10 + 0.25 * abs(x), -1.0))     # a little backward toward the sides
            else:
                length = (0.082 if canine else (0.055 if outer else 0.066)) * jit
                hw = (0.0145 if canine else (0.0135 if outer else 0.0160)) * jit
                hd = 0.0105
                axis = Vector((0.0, -0.06 + 0.25 * abs(x), 1.0))
            tilt = float(rng.uniform(-0.06, 0.06))
            axis = axis + Vector((tilt, 0, 0))
            tooth(bm, Vector((x, y, z)), axis, tangent, length, hw, hd, canine, 0.006 if canine else 0.0)
            out.append({'x': x, 'y': y, 'root_z': z, 'length': length, 'canine': canine})
    return build, out


ub, up_rows = row(True)
lb, lo_rows = row(False)
add_geometry(ub, 8, True)
add_geometry(lb, 9, True)
tri = mesh.modifiers.new('tri', 'TRIANGULATE'); tri.quad_method = 'SHORTEST_DIAGONAL'
bpy.ops.object.modifier_apply(modifier='tri')
for p in mesh.data.polygons:
    p.use_smooth = True
mesh.data.update()
parts = np.zeros(len(mesh.data.polygons), np.int32); mesh.data.attributes['part'].data.foreach_get('value', parts)
counts = {int(k): int((parts == k).sum()) for k in np.unique(parts)}
print('TRIS', tris0, '->', len(mesh.data.polygons), 'per part', counts)
json.dump({'eye_left': EYES['L'], 'eye_right': EYES['R'], 'crest': CREST, 'upper_teeth': up_rows,
           'lower_teeth': lo_rows,
           'curves': {'up_y': [-0.270, 3.2], 'up_root': [0.396, -0.2], 'lo_y': [-0.231, 2.8], 'lo_root': [0.186, 2.3]}},
          open(os.path.join(HERE, 'work', 'head_info.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v2.blend'))
