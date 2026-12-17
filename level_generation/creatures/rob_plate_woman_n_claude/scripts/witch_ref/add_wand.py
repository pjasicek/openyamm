"""The witch's wand (Maestro xm1220/xm1221 attack frames: a short gold rod with ringed bands, a knob at the butt and a
sparkling head, held in her right fist, the head out of the thumb side). Built in Blender as a turned solid round the
axis of the rest fist (graft_wi.json `grip`), after the paint (UVs frozen; the wand has its own material and texture,
so it never enters the body atlas or the Meshy upload):
- fist axis: per finger (index..pinky) the circle through the MCP, PIP and DIP heads; the axis runs through their centres,
  pinky -> index (her thumb side); the grip radius is 0.85 x the 15th percentile of the hand vertices' distance from
  that axis inside the fist (at most 13 mm);
- the solid: knob, grip, two ring bands, a cup and a diamond crystal at the head (PROFILE, metres along the axis from the
  fist centre, radius factors of the grip radius); 12 sides; UVs: u round the axis, v along it into textures/wand_*.png
  (wand_texture.py paints them);
- a bone `Wand` (child of Bip01 L Hand, her right in MM9's raw space) at the fist centre along the axis; every wand
  vertex weighted 1.0 to it (tools/split_attachment.py splits it out at build time); faces part 10.
Args: <in blend> <out blend> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
IN, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
SIDE = 'L'
LENGTH_UP, LENGTH_DOWN = 0.40, 0.068
# (s metres along the axis from the fist centre, radius factor of the grip radius, v in the texture). v2: the butt
# shortened from 11 to 6.8 cm below the fist centre (run_gates v2: the knob went 5.5 cm into the thigh in Running and
# 4.2 cm in Fidget); the knob now sits just under the little finger.
PROFILE = [(-0.068, 0.0, 0.0), (-0.065, 0.9, 0.02), (-0.060, 1.55, 0.04), (-0.055, 1.65, 0.06), (-0.050, 1.4, 0.08),
           (-0.046, 1.0, 0.10), (0.070, 1.0, 0.40), (0.074, 1.45, 0.42), (0.086, 1.45, 0.44), (0.090, 1.0, 0.46),
           (0.200, 0.95, 0.60), (0.204, 1.35, 0.62), (0.214, 1.35, 0.64), (0.218, 0.95, 0.66), (0.300, 0.95, 0.76),
           (0.330, 1.5, 0.80), (0.352, 2.0, 0.83), (0.358, 1.7, 0.85), (0.362, 1.2, 0.87), (0.385, 1.4, 0.91),
           (0.400, 0.0, 1.0)]
SIDES = 12
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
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
wm = bpy.data.meshes.new('Wand'); bm.to_mesh(wm); bm.free()
wo = bpy.data.objects.new('Wand', wm); bpy.context.scene.collection.objects.link(wo)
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
wb = eb.new('Wand'); wb.head = Mi @ Vector(C.tolist()); wb.tail = Mi @ Vector((C + 0.1 * ax).tolist())
wb.align_roll(Mi.to_3x3() @ Vector(u0.tolist())); wb.parent = eb[f'Bip01 {SIDE} Hand']; wb.use_connect = False
wb.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
g = wo.vertex_groups.new(name='Wand'); g.add(list(range(len(wm.vertices))), 1.0, 'REPLACE')
for o in bpy.data.objects: o.select_set(o in (body, wo))
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
rep = dict(centre=C.round(4).tolist(), axis=ax.round(4).tolist(), r_clear=round(r_clear, 4), grip_radius=round(R, 4),
           finger_centres=cs.round(4).tolist(), wand_tris=nf, length=LENGTH_UP + LENGTH_DOWN)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('WAND ' + json.dumps(rep))
