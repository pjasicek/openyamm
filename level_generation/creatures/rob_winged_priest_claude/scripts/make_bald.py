"""Variant geometry step 1: the Apostle is bald. Imports the copied base (work/base/mm6_cle.glb), keeps LOD0 + rig +
clips, welds the UV-seam splits (1e-5 m), and pulls the base's hair shell onto a skull ellipsoid: hair vertices are
those of the head that lie outside the skull, plus the crown and the back of the head, minus the face and the ears
(skin coloured in the base paint, sampled before the weld). Blended over two rings at the hairline, then smoothed
inside the region. Removes LOD1-3, shadow meshes and the old icosphere helper.
Usage: run_creature_blender.sh ... make_bald.py -- <base glb> <out blend> <render dir> [key=value ...]
Keys: cx cy cz rx ry rz (skull ellipsoid, m), smooth (iterations)."""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT, RDIR = args[:3]
opt = dict(a.split('=', 1) for a in args[3:])
C = np.array([float(opt.get('cx', 0.006)), float(opt.get('cy', -0.080)), float(opt.get('cz', 1.452))])
R = np.array([float(opt.get('rx', 0.076)), float(opt.get('ry', 0.092)), float(opt.get('rz', 0.112))])
SMOOTH = int(opt.get('smooth', 12))
os.makedirs(RDIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
rest_action = arm.animation_data.action if arm.animation_data else None
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.data.name == 'Cleric.005')
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'
body.data.name = 'Body'
me = body.data
assert body.matrix_world.to_3x3().is_identity or True

# colour per vertex from the base paint (before the weld)
uvl = me.uv_layers.active.data
img = next(nd.image for nd in body.active_material.node_tree.nodes if nd.type == 'TEX_IMAGE' and 'basecolor' in nd.image.name)
w, h = img.size
px = np.array(img.pixels[:]).reshape(h, w, 4)
n0 = len(me.vertices)
uv = np.zeros((n0, 2))
for p in me.polygons:
    for li in p.loop_indices:
        uv[me.loops[li].vertex_index] = uvl[li].uv
col = px[np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int), np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int), :3]
pos0 = np.array([tuple(v.co) for v in me.vertices])
col0 = col.copy()

# weld the seam splits
bm = bmesh.new(); bm.from_mesh(me)
before = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(me); bm.free()
me.update()
print('WELD', before, '->', len(me.vertices), 'faces', len(me.polygons))

n = len(me.vertices)
mw = body.matrix_world
co = np.array([tuple(mw @ v.co) for v in me.vertices])
from mathutils import kdtree
kd = kdtree.KDTree(n0)
for i in range(n0):
    kd.insert(Vector(pos0[i]), i)
kd.balance()
col = np.array([col0[kd.find(v.co)[1]] for v in me.vertices])
names = [g.name for g in body.vertex_groups]
gi = {nm: i for i, nm in enumerate(names)}
wh = np.zeros(n)
for v in me.vertices:
    for g in v.groups:
        if names[g.group] in ('Head', 'headfront'):
            wh[v.index] += g.weight
import colorsys
hsv = np.array([colorsys.rgb_to_hsv(*c) for c in col])
rel = (co - C) / R
rr = np.linalg.norm(rel, axis=1)            # 1 on the skull surface
head = (wh > 0.3) & (co[:, 2] > 1.36)
# the face: in front of the head centre and below the front hairline
face = head & (co[:, 1] < C[1] - 0.045) & (co[:, 2] < 1.508) & (np.abs(co[:, 0] - C[0]) < 0.062)
skin = (hsv[:, 2] > 0.66) & (hsv[:, 0] < 0.075)
ears = head & skin & (np.abs(co[:, 0] - C[0]) > 0.055) & (co[:, 2] < 1.49) & (co[:, 1] < C[1] + 0.03)
region = head & ~face & ~ears & ((rr > 1.0) | (co[:, 2] > 1.515) | ((co[:, 1] > C[1] + 0.02) & (co[:, 2] > 1.385)))
print('HAIR REGION', int(region.sum()), 'face', int(face.sum()), 'ears', int(ears.sum()))

# adjacency
adj = [[] for _ in range(n)]
for e in me.edges:
    a, b = e.vertices
    adj[a].append(b); adj[b].append(a)
# weight: 1 inside, 2-ring falloff at the boundary
wgt = region.astype(float)
ring = region.copy()
for k, val in ((1, 0.66), (2, 0.33)):
    nxt = ring.copy()
    for i in np.where(ring)[0]:
        for j in adj[i]:
            if not ring[j] and head[j]:
                nxt[j] = True
                if wgt[j] == 0:
                    wgt[j] = val
    ring = nxt
# boundary of region itself softened: vertices of region touching non-region take 0.8
for i in np.where(region)[0]:
    if any((not region[j]) for j in adj[i]):
        wgt[i] = 0.85
dirs = (co - C)
target = C + dirs / np.maximum(rr, 1e-6)[:, None]
new = co.copy()
# inside the region: onto the skull surface; in the falloff only pull inward (never push out)
pull = np.where(rr > 1.0, 1.0, np.where(region, 1.0, 0.0))
new += (target - co) * (wgt * pull)[:, None]
# smoothing inside the region (Laplacian, region weights), re-projected onto the skull at full weight
for it in range(SMOOTH):
    sm = new.copy()
    for i in np.where(wgt > 0)[0]:
        if adj[i]:
            m = new[adj[i]].mean(0)
            sm[i] = new[i] + (m - new[i]) * 0.5 * wgt[i]
    new = sm
    rel2 = (new - C) / R
    r2 = np.linalg.norm(rel2, axis=1)
    full = region & (wgt >= 0.99)
    new[full] = C + (new[full] - C) / r2[full, None]


def render(tag):
    sc = bpy.context.scene
    if 'cam' not in bpy.data.objects:
        try:
            sc.render.engine = 'BLENDER_EEVEE_NEXT'
        except TypeError:
            sc.render.engine = 'BLENDER_EEVEE'
        sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
        sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
        sun.data.energy = 3.0; sun.rotation_euler = (math.radians(40), 0, math.radians(200))
        sc.render.resolution_x = sc.render.resolution_y = 500
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
        sc.camera = cam
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.34
    cam = bpy.data.objects['cam']
    hc = Vector((C[0], C[1], 1.44))
    for name, d in (('front', Vector((0, 1, 0))), ('side', Vector((-1, 0, 0))), ('back', Vector((0, -1, 0))),
                    ('q34', Vector((-0.6, 0.8, -0.15))), ('top', Vector((0, 0.35, -1)))):
        d.normalize(); cam.location = hc - d * 3; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RDIR, f'{tag}_{name}.png'); bpy.ops.render.render(write_still=True)


render('pre')
inv = mw.inverted()
for i in np.where(wgt > 0)[0]:
    me.vertices[i].co = inv @ Vector(new[i])
me.update()
moved = np.linalg.norm(new - co, axis=1)
print('MOVED', int((moved > 1e-4).sum()), 'max', round(float(moved.max()), 4),
      'p90', round(float(np.percentile(moved[moved > 1e-4], 90)), 4))
np.save(os.path.join(RDIR, 'bald_weight.npy'), wgt)
np.save(os.path.join(RDIR, 'bald_region.npy'), region)
render('post')
for o in [o for o in bpy.data.objects if o.name in ('cam', 'sun')]:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('DONE')
