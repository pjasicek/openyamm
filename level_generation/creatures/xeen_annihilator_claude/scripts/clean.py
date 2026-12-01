"""Clean the Smart Topology return and complete the Annihilator with hand-built hard-surface parts.

Reads work/clean_v1.blend (prep.py: 2.00 m wide, forward -Y, ground z 0, face attribute 'piece') and writes
work/clean_v2.blend with one mesh 'Annihilator' and face attributes:
  part  0 Meshy torso (chest, hood, pauldrons, shoulders), 1 Meshy pelvis, 2 Meshy gun housing and elbow,
        10 barrel tubes and hub rod, 11 barrel clamp ring, 12 red barrel band, 13 muzzle plate, 14 muzzle bores (the
        lit holes), 20 red hip cap, 21 leg tubes, 22 knee and ankle joints, 23 blue cable, 24 blade foot
  bone  index into BONES (rigid skinning: every face, so every vertex, belongs to one bone)
and work/joints.json (bone heads, tails and parents; leg geometry; gun axes; socket points).

Dropped from Meshy (`review/pieces_*.png`): every leg piece (Meshy laid the legs out left/right/front/back with ball
joints and a floating rear blade; the masters show four legs at the corners), the barrel cluster, band and muzzle of
both guns (soft tubes, many slivers), and slivers of 1-2 triangles. Kept: the torso, hood, pauldrons, shoulders, the gun
housings with their collars, and the pelvis core.

Built (crisp, flat caps and sharp edges where hard surfaces meet):
  guns   per side 6 barrels (10 sides) on a ring around a hub rod from inside the housing collar to the muzzle, a dark
         clamp ring, the red band near the muzzle, a muzzle plate and a lit bore at each barrel's end; all on Barrel_s,
         which spins about the gun axis.
  legs   four legs at the corners (L1 front left, R1 front right, L2 back left, R2 back right; L = +X), each in its
         vertical plane: a red hip cap on the pelvis, a femur tube down and out to a low knee, a tibia up and out to a
         raised ankle knuckle, and a long curved blade (diamond section, sharp edges) arcing out and down to its point
         on the floor; a blue cable along femur and tibia (native D2 and the masters)."""
import bpy, bmesh, os, json, math
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v1.blend'))
mesh = bpy.data.objects['Annihilator']
me = mesh.data
pieces = json.load(open(os.path.join(HERE, 'work', 'pieces_prep.json')))
piece_attr = me.attributes['piece']
co = np.array([v.co[:] for v in me.vertices])

BONES = ['Body', 'Torso', 'Gun_L', 'Gun_R', 'Barrel_L', 'Barrel_R']
LEGS = ['L1', 'R1', 'L2', 'R2']
for k in LEGS:
    BONES += [f'Femur_{k}', f'Tibia_{k}', f'Blade_{k}']
BI = {b: i for i, b in enumerate(BONES)}

# ------------------------------------------------------------------ classify Meshy pieces
# Meshy's small rods from the pelvis to its own leg sockets (they point between the new legs)
STUBS = {43, 49, 100, 107, 63, 48, 70, 66}
keep = {}           # piece -> (part, bone)
barrel_pts = {'L': [], 'R': []}
for p in pieces:
    c = p['c']; mn = p['min']; mx = p['max']; i = p['i']
    side = 'L' if c[0] > 0 else 'R'
    if p['tris'] <= 2:
        continue
    if abs(c[0]) > 0.3 and mn[1] < -0.5 and c[2] > 0.6:          # barrel cluster, band, muzzle, barrel slivers
        barrel_pts[side].append((mn, mx))
        continue
    if c[2] < 0.7 and (abs(c[0]) > 0.2 or abs(c[1]) > 0.25):       # legs, hip balls, blades, front/back stubs
        continue
    if c[2] < 0.44 or i in STUBS:
        continue
    if abs(c[0]) > 0.38 and c[2] < 0.96 and c[1] < 0.15:            # gun housing, collar, elbow block
        keep[i] = (2, BI['Gun_' + side])
    elif c[2] < 0.76 and abs(c[0]) < 0.25:
        keep[i] = (1, BI['Body'])
    else:
        keep[i] = (0, BI['Torso'])
print('KEEP pieces', len(keep), 'of', len(pieces))

GUN = {}
for s, lst in barrel_pts.items():
    mn = np.min([a for a, b in lst], 0); mx = np.max([b for a, b in lst], 0)
    GUN[s] = {'x': float((mn[0] + mx[0]) / 2), 'z': float((mn[2] + mx[2]) / 2), 'front': float(mn[1]),
              'radius': float(max(mx[0] - mn[0], mx[2] - mn[2]) / 2)}
print('GUN axes', GUN)

bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
pl = bm.faces.layers.int.get('piece')
part_l = bm.faces.layers.int.new('part'); bone_l = bm.faces.layers.int.new('bone')
drop = [f for f in bm.faces if f[pl] not in keep]
bmesh.ops.delete(bm, geom=drop, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
for f in bm.faces:
    f[part_l], f[bone_l] = keep[f[pl]]
    f.smooth = True
meshy_tris = sum(len(f.verts) - 2 for f in bm.faces)
print('MESHY kept tris', meshy_tris)
orb = [p for p in pieces if p['i'] in keep and abs(p['c'][0]) < 0.05 and p['c'][1] < -0.1 and 0.8 < p['c'][2] < 0.95
       and p['tris'] < 200]
orb = min(orb, key=lambda p: p['c'][1]) if orb else None
print('ORB piece', orb['i'] if orb else None, orb['c'] if orb else None)


# ------------------------------------------------------------------ builders
def frame(axis):
    """Two unit vectors perpendicular to axis (u, v) with u as close to world up as possible."""
    a = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((1, 0, 0))
    u = (ref - a * ref.dot(a)).normalized(); v = a.cross(u).normalized()
    return a, u, v


def ring(center, axis, radius, segs, phase=0.0):
    a, u, v = frame(axis)
    return [bm.verts.new(Vector(center) + (u * math.cos(phase + 2 * math.pi * k / segs)
                                            + v * math.sin(phase + 2 * math.pi * k / segs)) * radius)
            for k in range(segs)]


def bridge(r0, r1, part, bone, smooth=True, flip=False):
    faces = []
    n = len(r0)
    for k in range(n):
        q = [r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]]
        if flip:
            q = q[::-1]
        f = bm.faces.new(q); f[part_l] = part; f[bone_l] = bone; f.smooth = smooth; faces.append(f)
    return faces


def cap(r, part, bone, flip=False):
    """Closed with an inner ring and strip quads plus a small centre fan (no high-valence fan over the whole disc)."""
    n = len(r)
    if n <= 12:                              # small discs: one polygon (valence stays at or under 12)
        f = bm.faces.new(r if not flip else r[::-1]); f[part_l] = part; f[bone_l] = bone; f.smooth = False
        return f
    c = sum((v.co for v in r), Vector()) / n
    inner = [bm.verts.new(c + (v.co - c) * 0.45) for v in r]
    for k in range(n):
        q = [r[k], r[(k + 1) % n], inner[(k + 1) % n], inner[k]]
        if flip:
            q = q[::-1]
        f = bm.faces.new(q); f[part_l] = part; f[bone_l] = bone; f.smooth = False
    f = bm.faces.new(inner[::-1] if not flip else inner); f[part_l] = part; f[bone_l] = bone; f.smooth = False
    return f


def sharpen(r):
    n = len(r)
    for k in range(n):
        e = bm.edges.get((r[k], r[(k + 1) % n]))
        if e:
            e.smooth = False


def cylinder(p0, p1, radius, segs, part, bone, caps=(True, True), radius1=None, phase=0.0):
    """Closed tube p0 -> p1 (outward normals), hard edges at the caps."""
    axis = Vector(p1) - Vector(p0)
    r0 = ring(p0, axis, radius, segs, phase); r1 = ring(p1, axis, radius if radius1 is None else radius1, segs, phase)
    bridge(r0, r1, part, bone)
    if caps[0]:
        cap(r0, part, bone, flip=False); sharpen(r0)
    if caps[1]:
        cap(r1, part, bone, flip=True); sharpen(r1)
    return r0, r1


def lathe(points, axis_p, axis_d, segs, part, bone, sharp=()):
    """Surface of revolution of (offset along axis, radius) points, closed at both ends when the radius is 0 there.
    `sharp` lists profile indices whose ring is a hard edge."""
    a = Vector(axis_d).normalized()
    lo = 1 if points[0][1] < 1e-6 else 0
    hi = len(points) - 1 if points[-1][1] < 1e-6 else len(points)
    rings = {i: ring(Vector(axis_p) + a * points[i][0], a, points[i][1], segs) for i in range(lo, hi)}
    for i in range(lo, hi - 1):
        bridge(rings[i], rings[i + 1], part, bone)
    cap(rings[lo], part, bone, flip=False); cap(rings[hi - 1], part, bone, flip=True)
    sharpen(rings[lo]); sharpen(rings[hi - 1])
    for i in sharp:
        if i in rings:
            sharpen(rings[i])


# ------------------------------------------------------------------ guns
J = {'bones': {}, 'guns': {}, 'legs': {}, 'sockets': {}}
for s, g in GUN.items():
    gx, gz, front = g['x'], g['z'], g['front']
    bone = BI['Barrel_' + s]
    axis = Vector((0, -1, 0))
    rear = -0.40
    tip = front + 0.005                      # the bores' front plane (Meshy's muzzle front)
    ring_r, br = 0.048, 0.019
    for k in range(6):
        ang = math.radians(30 + 60 * k)
        cx = gx + ring_r * math.cos(ang); cz = gz + ring_r * math.sin(ang)
        # barrel: outer tube, a front lip (annulus), a short bore inside and its lit bottom
        r_back = ring((cx, rear, cz), axis, br, 10); r_front = ring((cx, tip, cz), axis, br, 10)
        bridge(r_back, r_front, 10, bone)
        sharpen(r_back)                                  # open at the rear: always inside the housing collar
        r_in = ring((cx, tip, cz), axis, br * 0.6, 10)
        bridge(r_front, r_in, 10, bone, smooth=False); sharpen(r_front)
        r_deep = ring((cx, tip + 0.014, cz), axis, br * 0.6, 10)
        bridge(r_in, r_deep, 14, bone, flip=True); sharpen(r_in)
        cap(r_deep, 14, bone, flip=True)
    cylinder((gx, rear, gz), (gx, tip + 0.01, gz), 0.022, 10, 10, bone, caps=(False, True))   # hub rod
    lathe([(0.0, 0.0), (0.0, 0.074), (0.022, 0.074), (0.022, 0.0)], (gx, -0.53, gz), axis, 24, 11, bone,
          sharp=(1, 2))                                                                         # clamp ring
    band0 = -0.655
    lathe([(0.0, 0.0), (0.0, 0.074), (0.006, 0.082), (0.064, 0.082), (0.070, 0.074), (0.070, 0.0)],
          (gx, band0, gz), axis, 24, 12, bone, sharp=(2, 3))                                    # red band
    mp0 = front + 0.045
    lathe([(0.0, 0.0), (0.0, 0.072), (0.035, 0.072), (0.035, 0.0)], (gx, mp0, gz), axis, 24, 13, bone,
          sharp=(1, 2))                                                                         # muzzle plate
    J['guns'][s] = {'x': gx, 'z': gz, 'front': front, 'rear': rear, 'muzzle': [gx, front - 0.02, gz]}
    J['bones']['Gun_' + s] = {'head': [gx, 0.02, gz], 'tail': [gx, -0.30, gz], 'parent': 'Torso'}
    J['bones']['Barrel_' + s] = {'head': [gx, rear, gz], 'tail': [gx, front, gz], 'parent': 'Gun_' + s}
    J['sockets']['Socket_Muzzle_' + s] = {'head': [gx, front - 0.03, gz], 'tail': [gx, front - 0.08, gz],
                                          'parent': 'Gun_' + s}

# ------------------------------------------------------------------ legs
HIP_R, HIP_Z = 0.12, 0.52
CAP_R1 = 0.20
KNEE_R, KNEE_Z = 0.40, 0.40
ANK_R, ANK_Z = 0.60, 0.64
BLADE = [(0.60, 0.64), (0.92, 0.68), (0.90, 0.0)]       # quadratic Bezier in (radial, z)
AZ = {'L1': -40.0, 'R1': -140.0, 'L2': 40.0, 'R2': 140.0}  # degrees from +X toward +Y (front = -Y)
for k, az in AZ.items():
    a = math.radians(az)
    out = Vector((math.cos(a), math.sin(a), 0.0)); nrm = out.cross(Vector((0, 0, 1))).normalized()
    P = lambda r, z: Vector((0, 0.05, 0)) + out * r + Vector((0, 0, z))
    fb, tb, bb = BI[f'Femur_{k}'], BI[f'Tibia_{k}'], BI[f'Blade_{k}']
    hip = P(HIP_R, HIP_Z); knee = P(KNEE_R, KNEE_Z); ank = P(ANK_R, ANK_Z)
    # red hip cap: a short drum along the leg direction with a lip
    lathe([(0.0, 0.0), (0.0, 0.050), (0.012, 0.056), (0.068, 0.056), (0.080, 0.048), (0.080, 0.0)],
          P(HIP_R - 0.02, HIP_Z), out, 12, 20, fb, sharp=(2, 3))
    fdir = (knee - hip).normalized()
    cylinder(P(HIP_R + 0.06, HIP_Z) - fdir * 0.0, knee, 0.032, 8, 21, fb, radius1=0.029)
    tdir = (ank - knee).normalized()
    cylinder(knee, ank, 0.029, 8, 21, tb, radius1=0.026)
    # joints: axles across the leg plane, with a hard rim
    for c, b, rad in ((knee, tb, 0.046), (ank, bb, 0.044)):
        lathe([(-0.034, 0.0), (-0.034, rad * 0.8), (-0.030, rad), (0.030, rad), (0.034, rad * 0.8), (0.034, 0.0)],
              c, nrm, 12, 22, b, sharp=(2, 3))
    # blue cable along the top of the femur and the outer side of the tibia
    for p0, p1, b in ((hip + Vector((0, 0, 0.040)) + fdir * 0.10, knee + Vector((0, 0, 0.036)), fb),
                      (knee + out * 0.036, ank + out * 0.038 - tdir * 0.035, tb)):
        cylinder(p0, p1, 0.0075, 6, 23, b)
    # blade: quadratic Bezier, diamond section (width in the leg plane, thickness across it), sharp edges
    n_seg = 18
    pts = []
    for i in range(n_seg + 1):
        t = i / n_seg
        r = (1 - t) ** 2 * BLADE[0][0] + 2 * (1 - t) * t * BLADE[1][0] + t * t * BLADE[2][0]
        z = (1 - t) ** 2 * BLADE[0][1] + 2 * (1 - t) * t * BLADE[1][1] + t * t * BLADE[2][1]
        pts.append(P(r, z))
    rings_b = []
    for i, p in enumerate(pts):
        t = i / n_seg
        tan = (pts[min(i + 1, n_seg)] - pts[max(i - 1, 0)]).normalized()
        side = tan.cross(nrm).normalized()            # in the leg plane, perpendicular to the blade
        w = 0.052 * (1 - t) ** 0.8 + 0.002; th = 0.016 * (1 - t) + 0.002
        if i == n_seg:
            rings_b.append([bm.verts.new(p)] * 4)
            continue
        rings_b.append([bm.verts.new(p + side * w), bm.verts.new(p + nrm * th),
                        bm.verts.new(p - side * w * 0.55), bm.verts.new(p - nrm * th)])
    for i in range(n_seg):
        r0, r1 = rings_b[i], rings_b[i + 1]
        for q in range(4):
            if i == n_seg - 1:
                f = bm.faces.new([r0[q], r0[(q + 1) % 4], r1[0]])
            else:
                f = bm.faces.new([r0[q], r0[(q + 1) % 4], r1[(q + 1) % 4], r1[q]])
            f[part_l] = 24; f[bone_l] = bb; f.smooth = False
    f = bm.faces.new(rings_b[0][::-1]); f[part_l] = 24; f[bone_l] = bb; f.smooth = False
    tip = pts[-1]
    J['legs'][k] = {'az': az, 'hip': list(hip), 'knee': list(knee), 'ankle': list(ank), 'tip': list(tip),
                    'out': list(out), 'normal': list(nrm)}
    J['bones'][f'Femur_{k}'] = {'head': list(hip), 'tail': list(knee), 'parent': 'Body'}
    J['bones'][f'Tibia_{k}'] = {'head': list(knee), 'tail': list(ank), 'parent': f'Femur_{k}'}
    J['bones'][f'Blade_{k}'] = {'head': list(ank), 'tail': list(tip), 'parent': f'Tibia_{k}'}

J['bones']['Body'] = {'head': [0.0, 0.05, HIP_Z], 'tail': [0.0, 0.05, 0.70], 'parent': None}
J['bones']['Torso'] = {'head': [0.0, 0.05, 0.74], 'tail': [0.0, 0.05, 1.0], 'parent': 'Body'}
if orb:
    J['sockets']['Socket_Core'] = {'head': [orb['c'][0], orb['min'][1] - 0.02, orb['c'][2]],
                                   'tail': [orb['c'][0], orb['min'][1] - 0.06, orb['c'][2]], 'parent': 'Torso'}
J['order'] = BONES

bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f[part_l] >= 10])
bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='SHORT_EDGE')
bm.to_mesh(me); bm.free()
me.update()
tris = len(me.polygons)
parts = np.array([me.attributes['part'].data[i].value for i in range(tris)])
print('TRIS total', tris, {int(p): int((parts == p).sum()) for p in np.unique(parts)})
co = np.array([v.co[:] for v in me.vertices])
print('BOX', co.min(0).round(3).tolist(), co.max(0).round(3).tolist())
json.dump(J, open(os.path.join(HERE, 'work', 'joints.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v2.blend'))
print('SAVED clean_v2.blend')
