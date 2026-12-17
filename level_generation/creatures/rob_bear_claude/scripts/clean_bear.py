"""Clean the Smart Topology bear: one object, transforms applied, grounded (min z = 0), forward -Y.

1. Straighten the midline: Meshy read the three-quarter master as a slight yaw (upper-body centre +3 cm at the head,
   -4.5 cm at the rump; the leg pairs offset the same way). Every vertex is shifted in X by the smoothed upper-body
   centre of its Y slice (a shear; at most 5 cm over the 1 m body).
2. Narrow the leg stance to the front master: legs splayed 15-24 % wider than 01_front below 40 % of the height.
   Vertices move toward the midline by LEG_IN (2 cm) at the floor, fading to 0 at LEG_TOP of the height (smoothstep), and
   to 0 within 8 cm of the midline so the belly stays continuous. Leg cross-sections only translate.
3. Report non-manifold edges by region and the small pieces (eyes, nose, ears).

    clean_bear.py <in.glb> <out.blend> <out.glb>
"""
import bmesh
import bpy
import numpy as np
import sys

argv = sys.argv[sys.argv.index('--') + 1:]
src, out_blend, out_glb = argv
LEG_IN = 0.02
LEG_TOP = 0.55

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
for o in list(bpy.data.objects):
    if o is not mesh:
        bpy.data.objects.remove(o, do_unlink=True)
mesh.parent = None
bpy.context.view_layer.objects.active = mesh
mesh.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
mesh.name = mesh.data.name = 'Bear'

me = mesh.data
co = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)
co[:, 2] -= co[:, 2].min()
h = co[:, 2].max()

# 1. midline: upper-body centre per 5 cm slice, smoothed, interpolated per vertex.
ys = np.arange(co[:, 1].min(), co[:, 1].max() + 0.05, 0.05)
centres = []
for y in ys:
    s = (co[:, 1] >= y - 0.05) & (co[:, 1] < y + 0.05) & (co[:, 2] > 0.55 * h)
    centres.append((co[s, 0].min() + co[s, 0].max()) / 2 if s.sum() > 10 else np.nan)
centres = np.array(centres)
ok = ~np.isnan(centres)
centres = np.interp(ys, ys[ok], centres[ok])
kernel = np.array([1, 2, 3, 2, 1], float)
kernel /= kernel.sum()
smooth = np.convolve(np.pad(centres, 2, mode='edge'), kernel, mode='valid')
shift = np.interp(co[:, 1], ys, smooth)
print('MIDLINE', ' '.join(f'{y:+.2f}:{c:+.3f}' for y, c in zip(ys[::2], smooth[::2])))
co[:, 0] -= shift

# 2. leg stance.
t = np.clip(1 - co[:, 2] / (LEG_TOP * h), 0, 1)
t = t * t * (3 - 2 * t)
ax = np.abs(co[:, 0])
w = np.clip((ax - 0.02) / 0.06, 0, 1)
w = w * w * (3 - 2 * w)
co[:, 0] -= np.sign(co[:, 0]) * LEG_IN * t * w
co[:, 2] -= co[:, 2].min()
me.vertices.foreach_set('co', co.ravel())
me.update()
for p in me.polygons:
    p.use_smooth = True

bm = bmesh.new()
bm.from_mesh(me)
nm = [e for e in bm.edges if not e.is_manifold]
regions = {}
for e in nm:
    c = (e.verts[0].co + e.verts[1].co) / 2
    key = ('head' if c.y < -0.3 else 'front' if c.y < 0 else 'rear') + ('_low' if c.z < 0.2 else '_high')
    regions[key] = regions.get(key, 0) + 1
print('NONMANIFOLD', len(nm), regions, 'boundary', sum(1 for e in nm if e.is_boundary),
      'wire', sum(1 for e in nm if e.is_wire))
# Boundary loops: walk boundary edges into loops; report length and centre.
left = set(e.index for e in nm if e.is_boundary)
bm.edges.ensure_lookup_table()
loops = []
while left:
    start = bm.edges[left.pop()]
    loop = [start]
    stack = [start]
    while stack:
        e = stack.pop()
        for v in e.verts:
            for f in v.link_edges:
                if f.index in left:
                    left.discard(f.index)
                    loop.append(f)
                    stack.append(f)
    pts = [(e.verts[0].co + e.verts[1].co) / 2 for e in loop]
    c = sum(pts, pts[0] * 0) / len(pts)
    loops.append((len(loop), tuple(round(v, 3) for v in c), loop))
# The main piece (largest connected component): its holes are filled; small pieces keep their open bases.
bm.verts.ensure_lookup_table()
comp = {}
cid = 0
for v in bm.verts:
    if v.index in comp:
        continue
    stack = [v]
    comp[v.index] = cid
    while stack:
        c = stack.pop()
        for e in c.link_edges:
            w = e.other_vert(c)
            if w.index not in comp:
                comp[w.index] = cid
                stack.append(w)
    cid += 1
sizes = np.bincount(np.array([comp[v.index] for v in bm.verts]))
main = int(np.argmax(sizes))
fill = []
for n, c, loop in sorted(loops, key=lambda x: -x[0]):
    on_main = comp[loop[0].verts[0].index] == main
    print('LOOP edges', n, 'centre', c, 'main' if on_main else 'piece')
    if on_main:
        fill.extend(loop)
res = bmesh.ops.holes_fill(bm, edges=fill, sides=64)
bmesh.ops.triangulate(bm, faces=res['faces'])
print('FILLED', len(res['faces']), 'faces in', sum(1 for n, c, l in loops if comp[l[0].verts[0].index] == main),
      'body holes; pieces', int(len(sizes) - 1), 'sizes', sorted(sizes.tolist(), reverse=True))
bm.to_mesh(me)
me.update()
bm.free()
lo = np.array(co.min(0))
hi = np.array(co.max(0))
print('CLEAN size', tuple(round(float(v), 4) for v in hi - lo), 'verts', len(me.vertices), 'faces', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', use_selection=False, export_yup=True,
                          export_materials='NONE')
print('SAVED', out_blend, out_glb)
