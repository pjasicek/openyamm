"""The Apostle's crescent fan (rigid back attachment), modelled from the prop master's outline (0 credits):
the outline of prop_wings/01_front.png (wings_contour.py) filled as a flat plate, extruded to PLATE m, with 45 degree
chamfers (BEVEL) on both faces; UVs map the front face to the top half (front master) and the back face to the bottom
half (back master, fitted, wings_texture.py) of one texture; chamfers and side take the plain silver rim strip.

Size and place (Maestro xm1016 standing frames, H = head top to sole = 296 px): the fan's top 0.172 H above the head
top, its lower horn tips (the widest row) 0.169 H below it; uniform scale from those two rows; centred on the
Socket_Back bone in x; its front face PLATE_GAP behind the body's back (mantle, cape, head) between 1.05 and 1.62 m.
The plate object is parented to the bone Socket_Back (rigid).
Args: <body blend (uv_v1)> <contour json> <uvmap json> <texture dir> <out blend> <render dir> [key=value]
Keys: plate (m, default 0.024), gap (m, 0.02), bevel (m, 0.003: two 45 degree chamfers), head_top (m; default measured), top_ratio 0.172, horn_ratio 0.169"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
BODY, CONTOUR, UVMAP, TEXDIR, OUT, RDIR = argv[:6]
opt = dict(a.split('=', 1) for a in argv[6:])
PLATE = float(opt.get('plate', 0.024))
GAP = float(opt.get('gap', 0.02))
BEVEL = float(opt.get('bevel', 0.003))
TOP_R = float(opt.get('top_ratio', 0.172))
HORN_R = float(opt.get('horn_ratio', 0.169))
os.makedirs(RDIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BODY)
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = bpy.data.objects['Body']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
co = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
head_top = float(opt['head_top']) if 'head_top' in opt else float(co[:, 2].max())
H = head_top - float(co[:, 2].min())
sock = rig.matrix_world @ rig.data.bones['Socket_Back'].head_local
band = co[(co[:, 2] > 1.05) & (co[:, 2] < 1.62) & (np.abs(co[:, 0] - sock.x) < 0.6)]
y_front = float(band[:, 1].max()) + GAP
z_top = head_top + TOP_R * H
z_horn = head_top - HORN_R * H

C = json.load(open(CONTOUR))
U = json.load(open(UVMAP))
x0b, y0b, x1b, y1b = C['bbox']
k = (z_horn - z_top) / (C['horn_row'] - y0b)          # metres per master pixel (negative: y down)
k = -k
xc = 0.5 * (x0b + x1b)
loop = np.array(C['loops'][0]['points'])
if C['loops'][0]['area'] > 0:
    loop = loop[::-1]


def to_world(X, Y, yy):
    return Vector((sock.x + (X - xc) * k, yy, z_top - (Y - y0b) * k))


fx0, fy0 = U['frame'][0], U['frame'][1]
S = U['scale']


def uv_front(X, Y):
    return ((X - fx0) * S / 2048.0, 1.0 - (Y - fy0) * S / 2048.0)


def uv_back(X, Y):
    u, v = uv_front(X, Y)
    return (u, v - 0.5)


LX, LY = loop[:, 0], loop[:, 1]
LX2, LY2 = np.roll(LX, -1), np.roll(LY, -1)


def inside(p):
    """Even-odd point-in-polygon test against the outline."""
    x, y = p
    cond = (LY > y) != (LY2 > y)
    xs = LX + (y - LY) * (LX2 - LX) / np.where(LY2 - LY == 0, 1e-12, LY2 - LY)
    return bool(np.sum(cond & (x < xs)) % 2)


# Rings (2026-12-10, rim review): R0 the outline inset by BEVEL on the front face, R1 the outline BEVEL behind it, R2
# the outline BEVEL before the back face, R3 the inset outline on the back face: two 45 degree chamfers and the side,
# all mapped to the plain silver rim strip of the texture (wings_texture.py RIM), u across the depth, v along the
# outline. The faces take the master by their (inset) master position.
n = len(loop)
b_px = BEVEL / k
inset = np.zeros_like(loop, dtype=float)
for i in range(n):
    p, q, r = loop[i - 1], loop[i], loop[(i + 1) % n]
    t = r - p
    nrm = np.array([t[1], -t[0]]); nrm /= max(np.linalg.norm(nrm), 1e-9)
    if not inside(q + nrm * 1.0):
        nrm = -nrm
    inset[i] = q + nrm * b_px
seg = np.linalg.norm(np.roll(loop, -1, axis=0) - loop, axis=1)
arc = np.concatenate([[0.0], np.cumsum(seg)])            # arc[n] = perimeter (closing vertex)
arc /= arc[-1]
RIMS = U['rim_strip']
ACROSS = (0.0, 0.25, 0.75, 1.0)


def uv_rim(ring, s):
    u = (RIMS['x0'] + ACROSS[ring] * (RIMS['x1'] - RIMS['x0'])) / 2048.0
    v = 1.0 - (RIMS['y0'] + s * (RIMS['y1'] - RIMS['y0'])) / 2048.0
    return (u, v)


me = bpy.data.meshes.new('Crescents')
bm = bmesh.new()
depth = (y_front, y_front + BEVEL, y_front + PLATE - BEVEL, y_front + PLATE)
rings = []
for ring in range(4):
    pts = inset if ring in (0, 3) else loop
    rings.append([bm.verts.new(to_world(X, Y, depth[ring])) for X, Y in pts])
where = {}
for ring in range(4):
    for i, v in enumerate(rings[ring]):
        where[v] = (ring, i)
fe = [bm.edges.new((rings[0][i], rings[0][(i + 1) % n])) for i in range(n)]
res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=fe)
front_faces = {f for f in res['geom'] if isinstance(f, bmesh.types.BMFace)}
be = [bm.edges.new((rings[3][i], rings[3][(i + 1) % n])) for i in range(n)]
res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=be)
back_faces = {f for f in res['geom'] if isinstance(f, bmesh.types.BMFace)}
strip = {}
for ring in range(3):
    a, c = rings[ring], rings[ring + 1]
    for i in range(n):
        j = (i + 1) % n
        for tri in ((a[i], a[j], c[j]), (a[i], c[j], c[i])):
            f = bm.faces.new(tri)
            strip[f] = i
bm.normal_update()
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
uvl = bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    for l in f.loops:
        ring, i = where[l.vert]
        if f in front_faces:
            l[uvl].uv = uv_front(*inset[i])
        elif f in back_faces:
            l[uvl].uv = uv_back(*inset[i])
        else:
            s = arc[i]
            if i == 0 and strip[f] == n - 1:
                s = 1.0                                   # the closing quad runs to the end of the strip
            l[uvl].uv = uv_rim(ring, s)
    f.smooth = f not in front_faces and f not in back_faces
bm.to_mesh(me)
bm.free()
obj = bpy.data.objects.new('Crescents', me)
bpy.context.scene.collection.objects.link(obj)
# sharp edges between faces and rim: mark via the angle (flat faces keep face normals)
for p in me.polygons:
    pass   # smooth flags set per face above (faces flat, chamfers and side smooth)
try:
    obj.modifiers.new('smooth', 'EDGE_SPLIT').split_angle = math.radians(50)
except Exception as error:
    print('EDGE_SPLIT', error)
# material
mat = bpy.data.materials.new('Crescents'); mat.use_nodes = True
nt = mat.node_tree
bsdf = next(nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED')
tex = nt.nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.load(os.path.join(TEXDIR, 'wings_basecolor.png'))
nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
ntex = nt.nodes.new('ShaderNodeTexImage')
ntex.image = bpy.data.images.load(os.path.join(TEXDIR, 'wings_normal.png'))
ntex.image.colorspace_settings.name = 'Non-Color'
nmap = nt.nodes.new('ShaderNodeNormalMap')
nt.links.new(ntex.outputs['Color'], nmap.inputs['Color'])
nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
bsdf.inputs['Metallic'].default_value = 0.0
bsdf.inputs['Roughness'].default_value = 0.55
obj.data.materials.append(mat)
# rigid on the socket bone (keep world transform)
mw = obj.matrix_world.copy()
obj.parent = rig
obj.parent_type = 'BONE'
obj.parent_bone = 'Socket_Back'
bpy.context.view_layer.update()
obj.matrix_world = mw
bpy.context.view_layer.update()
info = {'head_top': head_top, 'H': H, 'z_top': z_top, 'z_horn': z_horn, 'm_per_px': k, 'y_front': y_front,
        'plate': PLATE, 'width_m': (x1b - x0b) * k, 'height_m': (C['bbox'][3] - y0b) * k,
        'bottom_z': z_top - (C['bbox'][3] - y0b) * k, 'triangles': len(me.polygons),
        'socket': list(sock)}
print('WINGS', json.dumps(info))
json.dump(info, open(os.path.join(os.path.dirname(OUT), 'wings_v1_info.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)

# review renders: full figure, Maestro's five views + a close 3/4
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(45), 0, math.radians(200))
sc.render.resolution_x = 500; sc.render.resolution_y = 700
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.05
ctr = Vector((0.0, 0.0, 0.95))
for name, az in (('v0', 0), ('v1', 45), ('v2', 90), ('v3', 135), ('v4', 180)):
    # Maestro's views turn the priest's RIGHT side (-X) toward the camera
    a = math.radians(az)
    d = Vector((-math.sin(a) * -1, math.cos(a), -0.02))   # camera looks along d
    d = Vector((math.sin(a), math.cos(a), -0.02))
    d.normalize(); cam.location = ctr - d * 5; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RDIR, f'wings_{name}.png'); bpy.ops.render.render(write_still=True)
print('DONE')
