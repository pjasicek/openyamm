"""The Succubus's staff (TIERS.md: "The staff is a prop"; Maestro xm1222: a silver staff about 0.9 m long, a knob at the
butt, a spring-like coil above the grip and a purple glowing orb in a cage at the head, held a little above the butt).
Replaces the witch's wand in the witch's blend: the wand's faces (part 10), its vertex group and bone go; the staff is a
turned solid round the same rest fist axis (rob_witch_claude/scripts/add_wand.py, copied here), head out of the thumb
side as the wand's:
- PROFILE: metres along the axis from the fist centre, radius factors of the grip radius, v in the texture
  (staff_texture.py paints the coil, the cage's prongs over the orb and the glow mask); 12 sides;
- a bone `Staff` (child of Bip01 L Hand, her right in MM9's raw space) at the fist centre along the axis; every staff
  vertex weighted 1.0 to it (tools/split_attachment.py splits it out at build time); faces part 10.
Args: <in blend> <out blend> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
IN, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
SIDE = 'L'
LENGTH_UP, LENGTH_DOWN = 0.70, 0.15
# (s metres along the axis from the fist centre, radius factor of the grip radius, v in the texture)
PROFILE = [(-0.150, 0.0, 0.00), (-0.147, 1.3, 0.01), (-0.140, 2.2, 0.025), (-0.128, 2.4, 0.04), (-0.116, 2.0, 0.055),
           (-0.108, 1.1, 0.07), (-0.100, 1.0, 0.08), (0.080, 1.0, 0.25), (0.084, 1.6, 0.26), (0.300, 1.6, 0.50),
           (0.304, 1.0, 0.51), (0.480, 1.0, 0.68), (0.520, 2.2, 0.72), (0.548, 3.6, 0.75), (0.556, 4.8, 0.77),
           (0.580, 6.6, 0.81), (0.610, 7.2, 0.86), (0.640, 6.6, 0.91), (0.662, 4.6, 0.95), (0.672, 2.0, 0.97),
           (0.700, 0.0, 1.00)]
SIDES = 12
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
# the witch's wand out: its faces (part 10), loose vertices, vertex group and bone
bm0 = bmesh.new(); bm0.from_mesh(body.data); pa = bm0.faces.layers.int.get('part')
bmesh.ops.delete(bm0, geom=[f for f in bm0.faces if f[pa] == 10], context='FACES')
bmesh.ops.delete(bm0, geom=[v for v in bm0.verts if not v.link_faces], context='VERTS')
bm0.to_mesh(body.data); bm0.free(); body.data.update()
if 'Wand' in body.vertex_groups: body.vertex_groups.remove(body.vertex_groups['Wand'])
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT'); rig.data.edit_bones.remove(rig.data.edit_bones['Wand']); bpy.ops.object.mode_set(mode='OBJECT')
print('WAND removed, body faces', len(body.data.polygons))
J = {b.name: np.array(tuple(rig.matrix_world @ b.head_local)) for b in rig.data.bones}


def circumcentre(a, b, c):
    ab, ac = b - a, c - a; n = np.cross(ab, ac)
    return a + (np.cross(n, ab) * ac.dot(ac) + np.cross(ac, n) * ab.dot(ab)) / (2 * n.dot(n))


cs = [circumcentre(*(J[f'Bip01 {SIDE} {f}{k}'] for k in (1, 2, 3))) for f in ('Index', 'Middle', 'Ring', 'Pinky')]
cs = np.array(cs); C = cs.mean(0)
ax = J[f'Bip01 {SIDE} Index1'] - J[f'Bip01 {SIDE} Pinky1']; ax /= np.linalg.norm(ax)
# refine the axis by the centres' own line when they spread
if np.linalg.norm(cs[0] - cs[-1]) > 0.02:
    a2 = cs[0] - cs[-1]; a2 /= np.linalg.norm(a2)
    if a2.dot(ax) > 0.8: ax = a2
# grip radius from the hand vertices inside the fist
me = body.data
hand_groups = {g.index for g in body.vertex_groups if g.name.startswith(f'Bip01 {SIDE} ') and
               any(k in g.name for k in ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky'))}
P = np.array([tuple(v.co) for v in me.vertices])
hw = np.array([sum(g.weight for g in v.groups if g.group in hand_groups) for v in me.vertices])
rel = P - C; s = rel @ ax; rad = np.linalg.norm(rel - np.outer(s, ax), axis=1)
inside = (hw > 0.5) & (np.abs(s) < 0.035)
r_clear = float(np.percentile(rad[inside], 15))
R = min(0.85 * r_clear, 0.013)
# frame round the axis
u0 = np.cross(ax, [0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.cross(ax, [1.0, 0, 0]); u0 /= np.linalg.norm(u0)
u1 = np.cross(ax, u0)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
rings = []
for (sp, rf, v) in PROFILE:
    if rf == 0:
        rings.append([bm.verts.new(Vector((C + sp * ax).tolist()))]); continue
    ring = []
    for k in range(SIDES):
        a = 2 * math.pi * k / SIDES
        ring.append(bm.verts.new(Vector((C + sp * ax + R * rf * (math.cos(a) * u0 + math.sin(a) * u1)).tolist())))
    rings.append(ring)
faces = []
for i in range(len(PROFILE) - 1):
    A, B = rings[i], rings[i + 1]; va, vb = PROFILE[i][2], PROFILE[i + 1][2]
    for k in range(SIDES):
        k2 = (k + 1) % SIDES
        if len(A) == 1:
            f = bm.faces.new((A[0], B[k2], B[k])); uvs = [((k + 0.5) / SIDES, va), ((k + 1) / SIDES, vb), (k / SIDES, vb)]
        elif len(B) == 1:
            f = bm.faces.new((A[k], A[k2], B[0])); uvs = [(k / SIDES, va), ((k + 1) / SIDES, va), ((k + 0.5) / SIDES, vb)]
        else:
            f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
            uvs = [(k / SIDES, va), ((k + 1) / SIDES, va), ((k + 1) / SIDES, vb), (k / SIDES, vb)]
        for l, uv in zip(f.loops, uvs): l[uvl].uv = uv
        faces.append(f)
bmesh.ops.triangulate(bm, faces=faces)
bm.normal_update()
# outward normals: the turned solid's faces point away from the axis
for f in bm.faces:
    c = np.array(f.calc_center_median()); r = (c - C) - ((c - C) @ ax) * ax
    if np.dot(np.array(f.normal), r) < 0 and np.linalg.norm(r) > 1e-6: f.normal_flip()
wm = bpy.data.meshes.new('Staff'); bm.to_mesh(wm); bm.free()
wo = bpy.data.objects.new('Staff', wm); bpy.context.scene.collection.objects.link(wo)
nf = len(wm.polygons)
for name, val in (('part', 10), ('hand', 0), ('head', 0)):
    if name in me.attributes:
        a = wm.attributes.new(name, 'INT', 'FACE'); a.data.foreach_set('value', [val] * nf)
# the body's other UV layers exist on the wand too (zero)
for uvn in [u.name for u in me.uv_layers if u.name not in wm.uv_layers]: wm.uv_layers.new(name=uvn)
# bone
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
Mi = rig.matrix_world.inverted()
wb = eb.new('Staff'); wb.head = Mi @ Vector(C.tolist()); wb.tail = Mi @ Vector((C + 0.1 * ax).tolist())
wb.align_roll(Mi.to_3x3() @ Vector(u0.tolist())); wb.parent = eb[f'Bip01 {SIDE} Hand']; wb.use_connect = False
wb.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
g = wo.vertex_groups.new(name='Staff'); g.add(list(range(len(wm.vertices))), 1.0, 'REPLACE')
for o in bpy.data.objects: o.select_set(o in (body, wo))
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
rep = dict(centre=C.round(4).tolist(), axis=ax.round(4).tolist(), r_clear=round(r_clear, 4), grip_radius=round(R, 4),
           finger_centres=cs.round(4).tolist(), staff_tris=nf, length=LENGTH_UP + LENGTH_DOWN)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('STAFF ' + json.dumps(rep))
