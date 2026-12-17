"""Rounds the bald skull. The cranium under the base Cleric's hair is coarse (about 50 vertices above the brow) and
make_bald.py left it narrow and pointed from the front (an egg, not the masters' broad dome). The cranium faces are
subdivided (`cuts` passes of one cut; UVs and skin weights interpolated, so the paint keeps its place), then every
cranium vertex is moved along its direction from the skull centre onto a superellipsoid
|x/a|^p + |y/b|^p + |z/c|^p = 1 (p > 2: fuller crown and temples), blended in above the brow (smoothstep z 1.47 ->
1.50 at the sides and back, 1.505 -> 1.545 in front) and kept off the face and ears. Renders front/side/back/quarter head views before and after into <render dir>.
Args: <in blend> <out blend> <render dir> [a b c p cuts]"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
src, dst, rdir = argv[:3]
a, b, c, p = (float(x) for x in (argv[3:7] if len(argv) >= 7 else (0.080, 0.094, 0.104, 2.2)))
CUTS = int(argv[7]) if len(argv) >= 8 else 1
os.makedirs(rdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
body = bpy.data.objects['Body']
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if rig.animation_data:
    rig.animation_data.action = None
    for t in rig.animation_data.nla_tracks:
        t.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
C = np.array([0.006, -0.080, 1.452]); R = np.array([0.076, 0.092, 0.112])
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
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.32
sc.render.resolution_x = sc.render.resolution_y = 500
hc = Vector((C[0], C[1], 1.45))
me = body.data
mw = np.array(body.matrix_world)
inv = np.linalg.inv(mw)
gi = {g.index for g in body.vertex_groups if g.name in ('Head', 'headfront')}


def shots(tag):
    for name, az in (('front', 0), ('side', 90), ('back', 180), ('q', 40)):
        r = math.radians(az)
        d = Vector((math.sin(r), math.cos(r), -0.02)); d.normalize()
        cam.location = hc - d * 3; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(rdir, f'{tag}_{name}.png'); bpy.ops.render.render(write_still=True)


def region():
    """World positions and the blend weight of every vertex (cranium above the brow, off the face and ears)."""
    co = np.array([tuple(v.co) for v in me.vertices])
    W = co @ mw[:3, :3].T + mw[:3, 3]
    rr = np.sqrt((((W - C) / R) ** 2).sum(1))
    hw = np.array([sum(g.weight for g in v.groups if g.group in gi) for v in me.vertices])
    on = (rr > 0.7) & (rr < 1.3) & (hw > 0.3)
    x, y, z = W[:, 0], W[:, 1], W[:, 2]
    face = (y < C[1] - 0.045) & (z < 1.508)
    ears = (np.abs(x - C[0]) > 0.062) & (z < 1.495) & (y > -0.115) & (y < -0.02)
    # the blend starts above the brow at the sides and back, and above the face paint's top edge in front (a cut at
    # the face border left a ridge across the forehead)
    frontness = np.clip((C[1] - 0.02 - y) / 0.04, 0, 1)
    z0 = 1.47 + frontness * 0.035
    t = np.clip((z - z0) / (0.03 + frontness * 0.01), 0, 1)
    return W, np.where(on & ~face & ~ears, t * t * (3 - 2 * t), 0.0)


shots('pre')
faces_before = len(me.polygons)
for _ in range(CUTS):
    W, w = region()
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    edges = [e for e in bm.edges if w[e.verts[0].index] > 0 and w[e.verts[1].index] > 0]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, use_single_edge=False)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me); bm.free(); me.update()
W, w = region()
u = W - C
s = (np.abs(u / np.array([a, b, c])) ** p).sum(1) ** (-1.0 / p)
out = W + (C + u * s[:, None] - W) * w[:, None]
loc = out @ inv[:3, :3].T + inv[:3, 3]
for i in np.nonzero(w > 0)[0]:
    me.vertices[i].co = Vector(loc[i])
me.update()
moved = np.linalg.norm(out - W, axis=1)
print('RESHAPED faces', faces_before, '->', len(me.polygons), 'vertices moved', int((w > 0).sum()), 'max move mm',
      round(float(moved.max()) * 1000, 1), 'p90 mm', round(float(np.percentile(moved[w > 0], 90)) * 1000, 1),
      'top z', round(float(out[:, 2].max()), 4))
bpy.context.view_layer.update()
shots('post')
bpy.ops.wm.save_as_mainfile(filepath=dst)
