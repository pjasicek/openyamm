"""The purple hood of the Evil Ranger (X35) as a rigid attachment for tiers B and C (README "Hood").
Built from the archer's own rest head (no Meshy): a lat-long shell round the head centre whose radius per direction is
the farthest head/hair surface hit along that ray (ray cast against the skin with B_Head weight > 0.5 and the hair and
eyes) plus CLEAR (1.6 cm) and a little fullness toward the back; below the ear line the shell is widened to clear the
neck and ends at the capelet collar's top (it drapes over the collar, outside it); a face opening (an oval from just
above the brows to under the chin, about 62 deg either side of straight ahead) is cut out; the back rises to a short
soft point. The shell is closed into a 7 mm thick cloth with a rolled rim (solidify, rim faces kept).
Placed in the rest pose; export_runtime.py weights it 100 % to the bone 'Hood' (child of B_Head) so
tools/split_attachment.py cuts it into its own GLB. Its UVs are a cylindrical projection into the inner rectangle of the
largest capelet island of the body atlas (work/hood_swatch.json from compose_archer.py), so it carries the capelet's
leather and takes the capelet region's tier ramps (B purple, C dark) through the body material's variants.
Writes work/hood.blend (object HoodMesh, UV 'UVMap' in body-set space 0..1) and work/hood_frame.json.
Args: -- <rig blend (rest body)>"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
blend = sys.argv[sys.argv.index('--') + 1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAR = float(os.environ.get('HOOD_CLEAR', '0.016'))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
gv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', gv)
pv = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pv)
hi = body.vertex_groups['B_Head'].index
hw = np.array([sum(e.weight for e in v.groups if e.group == hi) for v in me.vertices])
headv = ((gv == 0) & (hw > 0.5)) | (gv == 1)
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
hc = co[headv]
C = Vector((float(hc[:, 0].mean()), float(hc[:, 1].mean()), float(np.percentile(hc[:, 2], 60))))
top = float(hc[:, 2].max())
# collar top (capelet P06 ring within 13 cm of the neck axis)
cap = co[pv == 6]; cr = np.hypot(cap[:, 0] - C.x, cap[:, 1] - C.y)
collar = cap[cr < 0.13]
collar_top = float(np.percentile(collar[:, 2], 95)); collar_r = float(np.percentile(np.hypot(collar[:, 0] - C.x, collar[:, 1] - C.y), 90))
neck = co[(gv == 0) & (pv == 1) & (co[:, 2] > collar_top - 0.02) & (co[:, 2] < collar_top + 0.06)]
neck_r = float(np.percentile(np.hypot(neck[:, 0] - C.x, neck[:, 1] - C.y), 95)) if len(neck) else 0.07
# the reach the hood must clear: head and NECK skin (head/neck shell P01 above the collar's lower edge) and the hair
reach = (((gv == 0) & (pv == 1) & (co[:, 2] > collar_top - 0.05)) | headv)
bm = bmesh.new(); bm.from_mesh(me); bm.transform(body.matrix_world)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not reach[v.index]], context='VERTS')
TREE = BVHTree.FromBMesh(bm)
print('HOOD centre', [round(x, 3) for x in C], 'head top', round(top, 3), 'collar top', round(collar_top, 3),
      'collar r', round(collar_r, 3), 'neck r', round(neck_r, 3))
NLAT, NLON = 14, 28
LAT_BOT = -math.radians(float(os.environ.get('HOOD_LAT_BOT', '62')))   # lowest latitude of the shell (then the drape)


def direction(lat, lon):
    # lon 0 = straight ahead (-Y), positive toward his left (+X)
    return Vector((math.cos(lat) * math.sin(lon), -math.cos(lat) * math.cos(lon), math.sin(lat)))


rad = np.zeros((NLAT + 1, NLON))
for i in range(NLAT + 1):
    lat = math.pi / 2 - (math.pi / 2 - LAT_BOT) * i / NLAT
    for j in range(NLON):
        lon = 2 * math.pi * j / NLON
        d = direction(lat, lon)
        far = 0.0
        o = C + d * 0.4
        hit = TREE.ray_cast(o, -d, 0.4)                       # outermost surface along the ray, from outside
        if hit[0] is not None:
            far = (hit[0] - C).length
        back = max(0.0, -math.cos(lon)) * max(0.0, math.cos(lat))   # fuller toward the back
        rad[i, j] = far + CLEAR + 0.012 * back
# smooth the radius field (cloth does not follow every curl); smoothing only fills hollows
for _ in range(3):
    r2 = rad.copy()
    for i in range(NLAT + 1):
        for j in range(NLON):
            nb = [rad[i, (j - 1) % NLON], rad[i, (j + 1) % NLON]] + ([rad[i - 1, j]] if i else []) + ([rad[i + 1, j]] if i < NLAT else [])
            r2[i, j] = max(rad[i, j], 0.5 * rad[i, j] + 0.5 * np.mean(nb))   # never below the head's own reach (ears)
    rad = r2
bmh = bmesh.new()
grid = []
for i in range(NLAT + 1):
    lat = math.pi / 2 - (math.pi / 2 - LAT_BOT) * i / NLAT
    row = []
    for j in range(NLON):
        lon = 2 * math.pi * j / NLON
        p = C + direction(lat, lon) * float(rad[i, j])
        # back point: lift the crown's back a little into a soft point
        backness = max(0.0, -math.cos(lon)) ** 3
        if lat > 0:
            p.z += 0.025 * backness * math.sin(2 * lat) ** 2
            p.y += 0.03 * backness * math.sin(2 * lat) ** 2
        row.append(bmh.verts.new(p))
    grid.append(row)
# drape: from the lowest ring down to the collar top, flaring to clear the neck and sit outside the collar
DR = 3
last = grid[-1]
for k in range(1, DR + 1):
    t = k / DR; row = []
    for j, v in enumerate(last):
        p0 = v.co.copy()
        a = math.atan2(p0.y - C.y, p0.x - C.x)
        r0 = math.hypot(p0.x - C.x, p0.y - C.y)
        r1 = max(r0, collar_r + 0.012, neck_r + CLEAR + 0.01)
        z = p0.z + (collar_top - 0.005 - p0.z) * t
        r = r0 + (r1 - r0) * (t ** 0.7)
        row.append(bmh.verts.new((C.x + r * math.cos(a), C.y + r * math.sin(a), z)))
    grid.append(row)
for i in range(len(grid) - 1):
    for j in range(NLON):
        a, b, c, d_ = grid[i][j], grid[i][(j + 1) % NLON], grid[i + 1][(j + 1) % NLON], grid[i + 1][j]
        if i == 0:                                   # the pole ring is one point: a triangle fan on its first vertex
            bmh.faces.new((grid[0][0], c, d_))
            continue
        bmh.faces.new((a, b, c, d_))
bmesh.ops.delete(bmh, geom=[v for v in grid[0][1:]], context='VERTS')
# face opening: directions within FACE_LON of ahead, between the chin and the brows
FACE_LON = math.radians(float(os.environ.get('HOOD_FACE_LON', '62')))
brow = C.z + 0.055; chin = C.z - 0.15
cut = []
for f in bmh.faces:
    c = f.calc_center_median(); d = c - C
    lon = math.atan2(d.x, -d.y)
    ell = (lon / FACE_LON) ** 2 + ((c.z - (brow + chin) / 2) / ((brow - chin) / 2)) ** 2
    if ell < 1.0 and d.y < 0:
        cut.append(f)
bmesh.ops.delete(bmh, geom=cut, context='FACES')
bmesh.ops.delete(bmh, geom=[v for v in bmh.verts if not v.link_faces], context='VERTS')
bmesh.ops.recalc_face_normals(bmh, faces=bmh.faces[:])
hme = bpy.data.meshes.new('HoodMesh'); bmh.to_mesh(hme); bmh.free()
hood = bpy.data.objects.new('HoodMesh', hme); bpy.context.scene.collection.objects.link(hood)
# outward normals: the shell's faces must point away from the head centre
hme.update()
inward = sum(1 for p in hme.polygons if (p.center - C).dot(p.normal) < 0)
if inward > len(hme.polygons) / 2:
    for p in hme.polygons:
        p.flip()
mod = hood.modifiers.new('cloth', 'SOLIDIFY'); mod.thickness = 0.007; mod.offset = -1.0; mod.use_rim = True
bpy.context.view_layer.objects.active = hood
for o in bpy.data.objects:
    o.select_set(o == hood)
bpy.ops.object.modifier_apply(modifier='cloth')
for p in hme.polygons:
    p.use_smooth = True
# clearance against the head at rest
hco = np.array([tuple(v.co) for v in hme.vertices])
bs = bmesh.new(); bs.from_mesh(me); bs.transform(body.matrix_world)
bmesh.ops.delete(bs, geom=[v for v in bs.verts if not ((gv[v.index] == 0) & (pv[v.index] == 1))], context='VERTS')
SKIN = BVHTree.FromBMesh(bs)                        # inside test on the closed head skin only (the hair is an open shell)
ins = []
for p in hco:
    loc, n, _, dist = SKIN.find_nearest(Vector(p))
    if loc is not None and (Vector(p) - loc).dot(n) < 0 and dist < 0.05:
        ins.append(p)
inside = len(ins)
if ins:
    print('HOOD inside points z', round(float(np.min(np.array(ins)[:, 2])), 3), '..', round(float(np.max(np.array(ins)[:, 2])), 3),
          'mean', np.round(np.array(ins).mean(0), 3).tolist())
print('HOOD tris', sum(len(p.vertices) - 2 for p in hme.polygons), 'verts', len(hco), 'inside the head at rest', inside,
      'lowest z', round(float(hco[:, 2].min()), 3))
# UVs: cylindrical (angle about the head axis, height) into the capelet swatch rectangle of the body set
SW = json.load(open(os.path.join(HERE, 'work', 'hood_swatch.json')))
u0, v0, u1, v1 = SW['rect']
uvl = hme.uv_layers.new(name='UVMap')
zlo, zhi = float(hco[:, 2].min()), float(hco[:, 2].max())
for p in hme.polygons:
    for li in p.loop_indices:
        v = hme.vertices[hme.loops[li].vertex_index].co
        a = (math.atan2(v.x - C.x, -(v.y - C.y)) / (2 * math.pi)) % 1.0
        h = (v.z - zlo) / max(zhi - zlo, 1e-6)
        uvl.data[li].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * h)
json.dump({'centre': list(C), 'collar_top': collar_top, 'collar_r': collar_r, 'neck_r': neck_r},
          open(os.path.join(HERE, 'work', 'hood_frame.json'), 'w'), indent=1)
for o in list(bpy.data.objects):
    if o is not hood:
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'hood.blend'))
