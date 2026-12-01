"""Hand-built Beholder Bat (Darkside of Xeen picture 18): mesh, rig and skin weights in one pass, no Meshy.

Parts (face attribute `part`):
  1 big eyeball      sphere R = 0.18 m, centre (0, 0, R): rigid on bone Eye (it turns inside the cap: the look node)
  2 cap              a thick fleshy hood over the eye's top third; its rim runs down both sides like a gripping claw
                     (rim at 50 deg from the top in front, 112 at the sides, 105 at the back): rigid on Body
  3 top eyeball      the small eye on the cap's front top (r 0.036): Body
  4 top eyelids      an almond lid ring round it: Body
  5 wing bones       tubes along UpperArm, ForeArm and the four fingers, knuckle balls at the joints: rigid per bone
  6 wing membrane    a constrained Delaunay sheet between the bones, billowing between them, 4 mm thick (solidify):
                     blended weights from the distance to each bone (and Body near the root)
  7 shoulder curl    the red root curl from the cap into the upper arm: Body / UpperArm blend
Forward is -Y, the creature's left is +X (bones *_L). Rest: wings spread, the leading edge raised 12 deg, the wing
sheet tilted down-back. Socket_Pupil (child of Eye) sits on the pupil; Socket_TopEye on the small eye.
Writes work/rig_v1.blend (objects Bat, Bat_Rig) and work/model_info.json."""
import bpy, bmesh, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix, geometry

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
R = 0.19
C0 = Vector((0, 0, R))
H_CAP = 0.10                       # dome height above the eye's rim thickness
T_RIM = 0.02
INFO = {}


def smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)


def new_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def set_part(o, value):
    a = o.data.attributes.new('part', 'INT', 'FACE')
    a.data.foreach_set('value', [value] * len(o.data.polygons))


# ---------------------------------------------------------------- big eyeball
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=R, matrix=Matrix.Translation(C0))
eye = new_obj('EyeBall', bm); set_part(eye, 1)

# ---------------------------------------------------------------- cap
def theta_max(phi):
    """Rim polar angle (deg from +Z) for azimuth phi (deg, 0 = front, +-90 = sides, 180 = back): a brow over the
    eye's top in front with a small point in the middle, side bands gripping the eye's flanks, the back covered."""
    a = abs(phi)
    if a <= 55:
        return 44
    if a <= 88:
        return 44 + (112 - 44) * smooth(55, 88, a)
    if a <= 122:
        return 112 - (112 - 72) * smooth(96, 122, a)
    return 72


_theta_max_plain = theta_max


def theta_max(phi):
    a = abs(phi)
    wave = 3.0 * math.sin(math.radians(phi) * 9) * smooth(40, 70, a)
    return _theta_max_plain(phi) + wave


def d_of(th, ph):
    th, ph = math.radians(th), math.radians(ph)
    return Vector((math.sin(th) * math.sin(ph), -math.sin(th) * math.cos(ph), math.cos(th)))


def lumps(th, ph):
    """Low-frequency muscle lumps of the cap (m); fine striations are in the normal map."""
    t, f = math.radians(th), math.radians(ph)
    return (0.006 * math.sin(3 * f + 1.3) * math.sin(2.2 * t + 0.4) + 0.004 * math.sin(5 * f - 0.7 + 3 * t)
            + 0.003 * math.cos(7 * f + 1.1)) * smooth(8, 30, th)


def r_out(th, ph):
    g = max(0.0, math.cos(math.radians(min(th, 90)))) ** 1.4
    back = 0.012 * smooth(90, 180, abs(ph))            # the back of the hood a little fuller
    return R + T_RIM + H_CAP * g + back + lumps(th, ph)


NU, NP = 14, 56
bm = bmesh.new()
outer, inner = [], []
pole_o = bm.verts.new(C0 + Vector((0, 0, r_out(0, 0))))
pole_i = bm.verts.new(C0 + Vector((0, 0, R + 0.004)))
for i in range(1, NU + 1):
    ro, ri = [], []
    for j in range(NP):
        ph = -180 + 360 * j / NP
        th = theta_max(ph) * (i / NU) ** 0.9
        d = d_of(th, ph)
        ro.append(bm.verts.new(C0 + d * r_out(th, ph)))
        ri.append(bm.verts.new(C0 + d * (R + 0.004)))
    outer.append(ro); inner.append(ri)
for j in range(NP):
    k = (j + 1) % NP
    bm.faces.new((pole_o, outer[0][j], outer[0][k]))
    bm.faces.new((pole_i, inner[0][k], inner[0][j]))
    for i in range(NU - 1):
        bm.faces.new((outer[i][j], outer[i + 1][j], outer[i + 1][k], outer[i][k]))
        bm.faces.new((inner[i][k], inner[i + 1][k], inner[i + 1][j], inner[i][j]))
# rolled rim: two rows between the outer and inner last rings
rim = []
for j in range(NP):
    ph = -180 + 360 * j / NP
    th = theta_max(ph)
    o, n = outer[-1][j].co, inner[-1][j].co
    d = d_of(th + 3.0, ph)
    mid_r = (o - C0).length * 0.55 + (n - C0).length * 0.45
    rim.append(bm.verts.new(C0 + d * mid_r))
for j in range(NP):
    k = (j + 1) % NP
    bm.faces.new((outer[-1][j], rim[j], rim[k], outer[-1][k]))
    bm.faces.new((rim[j], inner[-1][j], inner[-1][k], rim[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
cap = new_obj('Cap', bm); set_part(cap, 2)

# ---------------------------------------------------------------- small top eye and lids
TE_TH = 34.0
te_dir = d_of(TE_TH, 0)
te_r = 0.036
te_c = C0 + te_dir * (r_out(TE_TH, 0) - 0.012)
te_axis = (te_dir + Vector((0, -1.6, 0))).normalized()          # looks forward, a little up
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=te_r, matrix=Matrix.Translation(te_c))
top_eye = new_obj('TopEye', bm); set_part(top_eye, 3)
# lids: a torus ring flattened to an almond, opening facing te_axis
bm = bmesh.new()
NL, NS = 32, 10
ring = []
basis = te_axis.to_track_quat('Z', 'Y').to_matrix()             # local Z = gaze
for a in range(NL):
    u = 2 * math.pi * a / NL
    row = []
    # almond: wide (x), narrow (y); the lid tube thicker above
    ax, ay = te_r * 1.45, te_r * 0.62
    cx, cy = ax * math.cos(u), ay * math.sin(u)
    tube = 0.015 + 0.006 * max(0.0, math.sin(u))
    radial = Vector((math.cos(u) / ax, math.sin(u) / ay, 0)).normalized()
    for b in range(NS):
        v = 2 * math.pi * b / NS
        p = Vector((cx, cy, 0.006)) + radial * (tube * math.cos(v)) + Vector((0, 0, tube * 0.8 * math.sin(v)))
        row.append(bm.verts.new(te_c + basis @ p))
    ring.append(row)
for a in range(NL):
    for b in range(NS):
        bm.faces.new((ring[a][b], ring[(a + 1) % NL][b], ring[(a + 1) % NL][(b + 1) % NS], ring[a][(b + 1) % NS]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
lids = new_obj('Lids', bm); set_part(lids, 4)

# ---------------------------------------------------------------- wing layout (left wing; the right one mirrors x)
DIH = math.radians(12)
S_AX = Vector((math.cos(DIH), 0, math.sin(DIH)))
C_AX = Vector((0, 0.55, -0.835)).normalized()                     # chord: down and back
N_AX = S_AX.cross(C_AX).normalized()
ROOT = Vector((0.215, 0.02, 0.42))                               # shoulder just outside the cap's upper side
W2 = {'root': (0.0, 0.0), 'elbow': (0.21, -0.05), 'wrist': (0.42, -0.03),
      'f1': (0.74, 0.03), 'f2': (0.69, 0.21), 'f3': (0.56, 0.33), 'f4': (0.37, 0.36), 'body': (0.03, 0.25)}
BONES2 = {'UpperArm': ('root', 'elbow'), 'ForeArm': ('elbow', 'wrist'), 'Finger1': ('wrist', 'f1'),
          'Finger2': ('wrist', 'f2'), 'Finger3': ('wrist', 'f3'), 'Finger4': ('wrist', 'f4')}


def w3(s, v, side=1, bulge=0.0):
    p = ROOT + S_AX * s + C_AX * v + N_AX * bulge
    return Vector((p.x * side, p.y, p.z))


def seg_dist(p, a, b):
    """Distances of 2D points p (n, 2) to segment ab, and the segment parameter."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t


# membrane outline (s, v): leading edge root->elbow->wrist->f1, scalloped trailing edge f1->f2->f3->f4->body, body->root
def scallop(a, b, depth, n):
    a, b = np.array(a), np.array(b)
    d = b - a; nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    if nrm @ np.array([0.0, 1.0]) > 0:     # inward = toward smaller v (toward the leading edge)
        nrm = -nrm
    return [tuple(a + d * (k / n) + nrm * depth * math.sin(math.pi * k / n)) for k in range(n)]


def line(a, b, n):
    a, b = np.array(a), np.array(b)
    return [tuple(a + (b - a) * (k / n)) for k in range(n)]




outline = (line(W2['root'], W2['elbow'], 7) + line(W2['elbow'], W2['wrist'], 7) + line(W2['wrist'], W2['f1'], 10)
           + scallop(W2['f1'], W2['f2'], 0.04, 6) + scallop(W2['f2'], W2['f3'], 0.045, 6)
           + scallop(W2['f3'], W2['f4'], 0.05, 7) + scallop(W2['f4'], W2['body'], 0.06, 10)
           + line(W2['body'], W2['root'], 7))
outline = np.array(outline)
INFO['outline_points'] = len(outline)
json.dump({'outline': outline.tolist(), 'joints': {k: list(v) for k, v in W2.items()}, 'bones': BONES2,
           'root': list(ROOT), 'S': list(S_AX), 'C': list(C_AX), 'N': list(N_AX), 'R': R, 'C0': list(C0),
           'top_eye': {'centre': list(te_c), 'axis': list(te_axis), 'r': te_r}},
          open(os.path.join(HERE, 'work', 'geometry.json'), 'w'), indent=1)


def index_of(key):
    return int(np.argmin(np.linalg.norm(outline - np.array(W2[key]), axis=1)))


def inside_poly(p, poly):
    x, y = p[:, 0], p[:, 1]; res = np.zeros(len(p), bool)
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % len(poly)]
        cond = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
        res ^= cond
    return res


pts = [tuple(p) for p in outline]
edges = [(i, (i + 1) % len(outline)) for i in range(len(outline))]
for name in ('Finger2', 'Finger3', 'Finger4'):
    a, b = BONES2[name]
    ia, ib = index_of(a), index_of(b)
    chain = [ia]
    for q in line(W2[a], W2[b], 9)[1:]:
        pts.append(tuple(q)); chain.append(len(pts) - 1)
    chain.append(ib)
    edges += [(chain[k], chain[k + 1]) for k in range(len(chain) - 1)]
# interior points on a jittered grid, kept away from the outline and the finger lines
gx, gy = np.meshgrid(np.arange(-0.05, 0.8, 0.032), np.arange(-0.1, 0.45, 0.032))
grid = np.stack([gx.ravel() + (gy.ravel() * 7.3 % 0.01), gy.ravel()], 1)
grid = grid[inside_poly(grid, outline)]
cons_pts = np.array(pts)
dmin = np.min(np.linalg.norm(grid[:, None] - cons_pts[None], axis=2), axis=1)
grid = grid[dmin > 0.018]
pts += [tuple(p) for p in grid]
res = geometry.delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-6)
V2, F2 = np.array([tuple(v) for v in res[0]]), [tuple(f) for f in res[2]]
F2 = [f for f in F2 if inside_poly(V2[list(f)].mean(0)[None], outline)[0]]
INFO['membrane_tris_one_side'] = len(F2)

# 2D distances to each bone and to the body edge -> weights and billow
seg_names = list(BONES2) + ['Body']
segs = [(W2[a], W2[b]) for a, b in BONES2.values()] + [(W2['body'], W2['root'])]
D = np.stack([seg_dist(V2, a, b)[0] for a, b in segs], 1)            # (n, 7)
billow = np.minimum(D.min(1), 0.09) * 0.22
W = 1.0 / (D + 0.012) ** 3
W[:, -1] *= 0.6
order = np.argsort(-W, 1)
Wk = np.zeros_like(W)
for r in range(len(W)):
    top = order[r, :3]; Wk[r, top] = W[r, top]
Wk /= Wk.sum(1, keepdims=True)


def build_wing(side):
    sfx = '_L' if side > 0 else '_R'
    objs = []
    # membrane sheet
    bm = bmesh.new()
    vs = [bm.verts.new(w3(p[0], p[1], side, billow[i])) for i, p in enumerate(V2)]
    for f in F2:
        try:
            bm.faces.new([vs[k] for k in f])
        except ValueError:
            pass
    bm.normal_update()
    mem = new_obj('Membrane' + sfx, bm)
    for gi, gname in enumerate(seg_names):
        g = mem.vertex_groups.new(name=gname if gname == 'Body' else gname + sfx)
        for vi in range(len(V2)):
            if Wk[vi, gi] > 1e-4:
                g.add([vi], float(Wk[vi, gi]), 'REPLACE')
    sol = mem.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.004; sol.offset = 0.0
    sol.use_even_offset = True
    bpy.context.view_layer.objects.active = mem
    bpy.ops.object.modifier_apply(modifier='sol')
    set_part(mem, 6); objs.append(mem)
    # bone tubes and knuckles
    radii = {'UpperArm': (0.021, 0.016), 'ForeArm': (0.016, 0.012), 'Finger1': (0.011, 0.004),
             'Finger2': (0.0105, 0.0035), 'Finger3': (0.010, 0.0035), 'Finger4': (0.0095, 0.0035)}
    for name, (a, b) in BONES2.items():
        pa, pb = w3(*W2[a], side), w3(*W2[b], side)
        d = pb - pa
        m = Matrix.Translation((pa + pb) / 2) @ d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bm = bmesh.new()
        r1, r2 = radii[name]
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r1, radius2=r2, depth=d.length + r2, matrix=m)
        # the cone's base is at -depth/2 along local Z; long thin tubes need rings for bending: subdivide
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().dot(d.normalized())) > 0.9],
                                  cuts=3, use_grid_fill=False)
        bm.normal_update()
        o = new_obj(f'Bone_{name}{sfx}', bm)
        g = o.vertex_groups.new(name=name + sfx); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        set_part(o, 5); objs.append(o)
    knobs = [('elbow', 0.023, 'UpperArm', W2['elbow']), ('wrist', 0.02, 'ForeArm', W2['wrist'])]
    for f, r in (('Finger1', 0.011), ('Finger2', 0.0105), ('Finger3', 0.0095), ('Finger4', 0.009)):
        a2, b2 = np.array(W2['wrist']), np.array(W2[BONES2[f][1]])
        knobs.append((f + 'mid', r, f, tuple(a2 + (b2 - a2) * 0.48)))
    for key, r, bone, at in knobs:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=r, matrix=Matrix.Translation(w3(*at, side)))
        o = new_obj(f'Knuckle_{key}{sfx}', bm)
        g = o.vertex_groups.new(name=bone + sfx); g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        set_part(o, 5); objs.append(o)
    # shoulder curl: from inside the cap, arching up, into the upper arm root
    p0 = C0 + d_of(30, 80 * side) * 0.26
    p3 = w3(0.0, 0.0, side)
    p1 = p0 + Vector((-0.01 * side, 0.0, 0.15))
    p2 = p3 + Vector((0.05 * side, -0.01, 0.13))
    n = 14
    curve = [geometry.interpolate_bezier(p0, p1, p2, p3, n + 1)][0]
    bm = bmesh.new(); rings = []
    for k, c in enumerate(curve):
        t = k / n
        tang = (curve[min(k + 1, n)] - curve[max(k - 1, 0)]).normalized()
        q = tang.to_track_quat('Z', 'Y').to_matrix()
        r = 0.026 - 0.008 * t - 0.004 * math.sin(math.pi * t)
        rings.append([bm.verts.new(c + q @ Vector((r * math.cos(2 * math.pi * j / 10), r * math.sin(2 * math.pi * j / 10), 0)))
                      for j in range(10)])
    for k in range(n):
        for j in range(10):
            bm.faces.new((rings[k][j], rings[k][(j + 1) % 10], rings[k + 1][(j + 1) % 10], rings[k + 1][j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = new_obj('Shoulder' + sfx, bm)
    gb = o.vertex_groups.new(name='Body'); gu = o.vertex_groups.new(name='UpperArm' + sfx)
    for k in range(n + 1):
        t = smooth(0.45, 1.0, k / n)
        ids = [k * 10 + j for j in range(10)]
        gb.add(ids, 1 - t, 'REPLACE'); gu.add(ids, t, 'REPLACE')
    set_part(o, 7); objs.append(o)
    return objs


wing_objs = build_wing(1) + build_wing(-1)
for o in (eye,):
    o.vertex_groups.new(name='Eye').add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
for o in (cap, top_eye, lids):
    o.vertex_groups.new(name='Body').add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')

# ---------------------------------------------------------------- armature
arm = bpy.data.armatures.new('Bat_Rig'); rig = bpy.data.objects.new('Bat_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, parent=None, connect=False):
    b = eb.new(name); b.head = head; b.tail = tail
    if parent:
        b.parent = eb[parent]; b.use_connect = connect
    return b


bone('Body', C0, C0 + Vector((0, 0, 0.14)))
bone('Eye', C0, C0 + Vector((0, -0.12, 0)), 'Body')
bone('Socket_Pupil', C0 + Vector((0, -R, 0)), C0 + Vector((0, -R - 0.04, 0)), 'Eye')
bone('Socket_TopEye', te_c + te_axis * te_r, te_c + te_axis * (te_r + 0.03), 'Body')
for side, sfx in ((1, '_L'), (-1, '_R')):
    bone('UpperArm' + sfx, w3(*W2['root'], side), w3(*W2['elbow'], side), 'Body')
    bone('ForeArm' + sfx, w3(*W2['elbow'], side), w3(*W2['wrist'], side), 'UpperArm' + sfx, True)
    for f in ('Finger1', 'Finger2', 'Finger3', 'Finger4'):
        bone(f + sfx, w3(*W2['wrist'], side), w3(*W2[BONES2[f][1]], side), 'ForeArm' + sfx)
for b in eb:
    b.roll = 0.0
for b in ('Socket_Pupil', 'Socket_TopEye'):
    eb[b].use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- join, triangulate, bind
parts = [eye, cap, top_eye, lids] + wing_objs
for o in bpy.data.objects:
    o.select_set(o in parts)
bpy.context.view_layer.objects.active = eye
bpy.ops.object.join()
bat = bpy.context.view_layer.objects.active; bat.name = 'Bat'; bat.data.name = 'Bat'
bm = bmesh.new(); bm.from_mesh(bat.data)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(bat.data); bm.free()
for p in bat.data.polygons:
    p.use_smooth = True
part = np.zeros(len(bat.data.polygons), np.int32)
bat.data.attributes['part'].data.foreach_get('value', part)
# flat-ish shading for the membrane edges is fine; auto smooth by angle keeps creases on the knuckles
try:
    bpy.ops.object.shade_auto_smooth(angle=math.radians(50))
except Exception as e:     # noqa
    print('NOTE auto smooth', e)
bat.parent = rig
mod = bat.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
# clean unused/empty groups and check every vertex is weighted
groups = {g.index: g.name for g in bat.vertex_groups}
unweighted = sum(1 for v in bat.data.vertices if not any(g.weight > 0 for g in v.groups))
INFO.update({'tris': len(bat.data.polygons), 'tris_per_part': {int(k): int(v) for k, v in zip(*np.unique(part, return_counts=True))},
             'unweighted': unweighted, 'groups': sorted(groups.values()), 'R': R, 'top_eye_centre': list(te_c),
             'cap_top_z': C0.z + r_out(0, 0), 'root': list(ROOT)})
co = np.array([v.co for v in bat.data.vertices])
INFO['bbox'] = [co.min(0).round(4).tolist(), co.max(0).round(4).tolist()]
print('MODEL', json.dumps(INFO))
os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
json.dump(INFO, open(os.path.join(HERE, 'work', 'model_info.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v1.blend'))
print('SAVED rig_v1.blend')
