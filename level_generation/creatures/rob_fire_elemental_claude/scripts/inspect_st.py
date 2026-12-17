"""Inspect a Smart Topology GLB: counts, bounds, connected components, and, per height slice, how many separate
pieces the cross-section has (two = legs apart, one = fused). Renders clay views (front, 3/4, side, back) and a
leg close-up from the front and from below.
Usage: run_creature_blender.sh ... inspect_st.py -- <glb> <out_prefix>"""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
if len(objs) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data
co = np.array([v.co[:] for v in me.vertices])
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
# components
seen = np.zeros(len(bm.verts), bool); comps = []
for v in bm.verts:
    if seen[v.index]:
        continue
    stack = [v]; seen[v.index] = True; n = 0
    while stack:
        x = stack.pop(); n += 1
        for e in x.link_edges:
            y = e.other_vert(x)
            if not seen[y.index]:
                seen[y.index] = True; stack.append(y)
    comps.append(n)
tris = sum(len(f.verts) - 2 for f in bm.faces)
lo, hi = co.min(0), co.max(0)
H = hi[2] - lo[2]
# cross-section pieces per height (edges crossing the plane, clustered by edge connectivity of crossing faces)
slices = []
for frac in np.linspace(0.02, 0.5, 25):
    z = lo[2] + frac * H
    faces = [f for f in bm.faces if min(v.co.z for v in f.verts) <= z <= max(v.co.z for v in f.verts)]
    fset = set(f.index for f in faces)
    fidx = {f.index: f for f in faces}
    seenf = set(); pieces = []
    for f in faces:
        if f.index in seenf:
            continue
        stack = [f]; seenf.add(f.index); xs = []
        while stack:
            g = stack.pop(); xs.append(np.mean([v.co.x for v in g.verts]))
            for e in g.edges:
                if not (min(e.verts[0].co.z, e.verts[1].co.z) <= z <= max(e.verts[0].co.z, e.verts[1].co.z)):
                    continue
                for h in e.link_faces:
                    if h.index in fset and h.index not in seenf:
                        seenf.add(h.index); stack.append(h)
        pieces.append((round(float(min(xs)), 3), round(float(max(xs)), 3)))
    slices.append({'frac': round(float(frac), 3), 'z': round(float(z), 3), 'pieces': sorted(pieces)})
info = {'verts': len(me.vertices), 'tris': tris, 'faces': len(me.polygons),
        'quads': sum(1 for p in me.polygons if len(p.vertices) == 4), 'components': sorted(comps, reverse=True)[:12],
        'min': lo.round(4).tolist(), 'max': hi.round(4).tolist(), 'slices': slices,
        'non_manifold_edges': sum(1 for e in bm.edges if not e.is_manifold)}
json.dump(info, open(out + '_info.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in info.items() if k != 'slices'}))
for s in slices:
    print(s['frac'], len(s['pieces']), s['pieces'])
# clay renders
mat = bpy.data.materials.new('clay'); mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = (0.6, 0.55, 0.5, 1); bsdf.inputs['Roughness'].default_value = 0.7
me.materials.clear(); me.materials.append(mat)
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(45), 0, math.radians(200))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
ctr = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2))
sc.render.resolution_x = 560; sc.render.resolution_y = 800
cam.data.ortho_scale = H * 1.08
for name, az in (('front', 0), ('q', 45), ('side', 90), ('back', 180), ('left', 270)):
    a = math.radians(az)
    d = Vector((math.sin(a), math.cos(a), -0.03)); d.normalize()
    cam.location = ctr - d * 6; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
# legs close-up front and from below
sc.render.resolution_x = sc.render.resolution_y = 700
cam.data.ortho_scale = H * 0.5
legc = Vector((ctr.x, ctr.y, lo[2] + H * 0.22))
for name, d in (('legs_front', Vector((0, 1, -0.02))), ('legs_side', Vector((1, 0, -0.02))),
                ('legs_below', Vector((0, 0.15, 1)))):
    d.normalize()
    cam.location = legc - d * 6; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
print('DONE')
