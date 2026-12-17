"""List the connected components of a Smart Topology GLB with bounds (file units, Blender Z up) and find thin
strands: faces whose three edges are long against their area (needle triangles), grouped by connectivity.
Usage: run_creature_blender.sh ... st_components.py -- <glb> <out json>"""
import bpy, bmesh, sys, json
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args[0])
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
label = -np.ones(len(bm.verts), int); k = 0
for v in bm.verts:
    if label[v.index] >= 0:
        continue
    stack = [v]; label[v.index] = k
    while stack:
        x = stack.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if label[y.index] < 0:
                label[y.index] = k; stack.append(y)
    k += 1
co = np.array([v.co[:] for v in bm.verts])
comps = []
for c in range(k):
    m = label == c
    comps.append({'id': c, 'verts': int(m.sum()), 'min': co[m].min(0).round(3).tolist(),
                  'max': co[m].max(0).round(3).tolist()})
comps.sort(key=lambda d: -d['verts'])
# needle faces: max edge / sqrt(area) large
needles = []
for f in bm.faces:
    a = f.calc_area(); L = max(e.calc_length() for e in f.edges)
    if a > 0 and L > 0.02 and L / (a ** 0.5) > 25:
        needles.append((f.index, round(L, 3), [round(x, 3) for x in f.calc_center_median()]))
needles.sort(key=lambda t: -t[1])
json.dump({'components': comps, 'needles': needles[:200], 'needle_count': len(needles)}, open(args[1], 'w'), indent=1)
for c in comps:
    print(c)
print('needles', len(needles))
for n in needles[:30]:
    print(n)
