"""Replaces the left hand's staff fist with the relaxed right hand, mirrored. The Apostle carries no staff, and the
rig has no finger bones (the base's MPFB hands are posed in the mesh: left fist around the staff, right hand relaxed),
so the grip cannot be opened by a pose. The right-hand piece (loose part, mostly RightHand weight, its forearm stub
inside the cuff) is mirrored in x, fitted rigidly onto the left piece by trimmed ICP over the stub and back of the
hand (vertices within REGION of the wrist joint, which the fist and the open hand share), and replaces the left piece:
faces reversed (the mirror flips them), UVs copied (both hands use the right hand's texels), skin weights renamed
Right* -> Left*, custom split normals mirrored and rotated with it (every other corner keeps its normal).
Renders before/after close-ups of the left hand. Args: <in blend> <out blend> <render dir>"""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index('--') + 1:]
src, dst, rdir = argv[:3]
REGION = 0.06
os.makedirs(rdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
body = bpy.data.objects['Body']; me = body.data
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if rig.animation_data:
    rig.animation_data.action = None
    for t in rig.animation_data.nla_tracks:
        t.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
names = {g.index: g.name for g in body.vertex_groups}
index_of = {g.name: g.index for g in body.vertex_groups}

# --- render setup
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 2.5; sun.rotation_euler = (math.radians(50), 0, math.radians(20))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.28
sc.render.resolution_x = sc.render.resolution_y = 400


def shots(tag, centre):
    for name, az, el in (('front', 0, 0), ('out', -90, 0), ('back', 180, 0), ('in', 90, 0), ('under', 0, -60)):
        r, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(r) * math.cos(e), math.cos(r) * math.cos(e), math.sin(e) * -1)); d.normalize()
        cam.location = Vector(centre) - d * 3; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(rdir, f'{tag}_{name}.png'); bpy.ops.render.render(write_still=True)


# --- pieces
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
seen = set(); pieces = []
for f in bm.faces:
    if f.index in seen:
        continue
    stack = [f]; part = []; seen.add(f.index)
    while stack:
        g = stack.pop(); part.append(g.index)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index); stack.append(h)
    pieces.append(part)


def dominant(part):
    tot = {}
    for vi in {v.index for fi in part for v in bm.faces[fi].verts}:
        for gr in me.vertices[vi].groups:
            tot[names[gr.group]] = tot.get(names[gr.group], 0) + gr.weight
    return max(tot, key=tot.get), tot


left = [p for p in pieces if dominant(p)[0] == 'LeftHand' and 300 < len(p) < 1500]
right = [p for p in pieces if dominant(p)[0] == 'RightHand' and 300 < len(p) < 1500]
assert len(left) == 1 and len(right) == 1, (len(left), len(right))
left, right = left[0], right[0]
lv = sorted({v.index for fi in left for v in bm.faces[fi].verts})
rv = sorted({v.index for fi in right for v in bm.faces[fi].verts})
P = np.array([tuple(v.co) for v in me.vertices])
wl = np.array(rig.data.bones['LeftHand'].head_local); wr = np.array(rig.data.bones['RightHand'].head_local)
S = np.diag([-1.0, 1, 1])
L = P[lv]; Rm = P[rv] @ S                       # right piece mirrored in x
centre_l = L.mean(0)
shots('pre', centre_l)

# --- rigid fit: trimmed ICP over the stub and back of the hand, several starts around the hand axis
regL = L[np.linalg.norm(L - wl, axis=1) < REGION]
regR = Rm[np.linalg.norm(Rm - wr @ S, axis=1) < REGION]
treeL = KDTree(len(regL))
for _i, _p in enumerate(regL):
    treeL.insert(Vector(_p), _i)
treeL.balance()


def query(points):
    res = [treeL.find(Vector(p)) for p in points]
    return np.array([r[2] for r in res]), np.array([r[1] for r in res])


def kabsch(a, b):
    ca, cb = a.mean(0), b.mean(0)
    u, _, vt = np.linalg.svd((a - ca).T @ (b - cb))
    d = np.sign(np.linalg.det(vt.T @ u.T))
    rot = vt.T @ np.diag([1, 1, d]) @ u.T
    return rot, cb - rot @ ca


def axis_rot(axis, ang):
    axis = axis / np.linalg.norm(axis); k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(ang) * k + (1 - math.cos(ang)) * k @ k


hand_l = np.array(rig.data.bones['LeftHand'].tail_local) - wl
hand_r = (np.array(rig.data.bones['RightHand'].tail_local) - wr) @ S
best = None
for start in range(12):
    rot0 = axis_rot(np.cross(hand_r, hand_l), math.acos(np.clip(hand_r @ hand_l / np.linalg.norm(hand_r) /
                                                                    np.linalg.norm(hand_l), -1, 1)))
    rot0 = axis_rot(hand_l, start * math.pi / 6) @ rot0
    rot, tr = rot0, wl - rot0 @ (wr @ S)
    for _ in range(60):
        moved = regR @ rot.T + tr
        dist, nn = query(moved)
        keep = dist <= np.percentile(dist, 80)
        rot, tr = kabsch(regR[keep], regL[nn[keep]])
    dist, _ = query(regR @ rot.T + tr)
    score = float(np.sqrt(np.mean(np.sort(dist)[:int(0.8 * len(dist))] ** 2)))
    if best is None or score < best[0]:
        best = (score, rot, tr)
score, rot, tr = best
print('ICP rms of the best 80 % (mm)', round(score * 1000, 2), 'region verts', len(regL), len(regR))

# --- loop normals before the edit (custom split normals)
old_normals = [[tuple(me.corner_normals[li].vector) for li in poly.loop_indices] for poly in me.polygons]
uv_layer = bm.loops.layers.uv.active
deform = bm.verts.layers.deform.active
right_faces = [bm.faces[fi] for fi in right]
left_faces = [bm.faces[fi] for fi in left]
lverts = {bm.verts[vi] for vi in lv}
rverts = [bm.verts[vi] for vi in rv]
right_set = set(right)
left_set = set(left)
# new vertices
new_vert = {}
for v in rverts:
    co = (np.array(v.co) @ S) @ rot.T + tr
    nv = bm.verts.new(Vector(co))
    for gi, w in v[deform].items():
        name = names[gi]
        mapped = name.replace('Right', 'Left') if name.startswith('Right') else name
        if mapped not in index_of:
            body.vertex_groups.new(name=mapped); index_of[mapped] = body.vertex_groups[mapped].index
            names[index_of[mapped]] = mapped
        nv[deform][index_of[mapped]] = w
    new_vert[v] = nv
bm.verts.ensure_lookup_table()
new_normals = []
for f in right_faces:
    loops = list(f.loops)[::-1]
    nf = bm.faces.new([new_vert[l.vert] for l in loops])
    nf.material_index = f.material_index; nf.smooth = f.smooth
    for nl, l in zip(nf.loops, loops):
        nl[uv_layer].uv = l[uv_layer].uv
    fn = old_normals[f.index][::-1]
    new_normals.append([tuple(rot @ (S @ np.array(n))) for n in fn])
kept_normals = [old_normals[i] for i in range(len(old_normals)) if i not in left_set]
bmesh.ops.delete(bm, geom=left_faces, context="FACES")
bmesh.ops.delete(bm, geom=[v for v in lverts if v.is_valid and not v.link_faces], context='VERTS')
bm.to_mesh(me); bm.free(); me.update()
flat = [n for face in kept_normals + new_normals for n in face]
assert len(flat) == len(me.loops), (len(flat), len(me.loops))
me.normals_split_custom_set(flat)
me.update()
print('SWAPPED left hand', len(left), 'faces ->', len(right), 'faces; body faces', len(me.polygons))
json.dump({'icp_rms_mm': round(score * 1000, 2), 'rot': rot.tolist(), 'tr': tr.tolist()},
          open(os.path.join(rdir, 'swap_left_hand.json'), 'w'), indent=1)
bpy.context.view_layer.update()
shots('post', centre_l)
bpy.ops.wm.save_as_mainfile(filepath=dst)
