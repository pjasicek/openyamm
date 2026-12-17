"""Faces with long edges in a Smart Topology GLB (Blender Z up), grouped by connectivity, to locate strands.
Usage: run_creature_blender.sh ... st_long_edges.py -- <glb> <min edge length>"""
import bpy, bmesh, sys
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args[0])
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
lim = float(args[1])
lens = np.array([e.calc_length() for e in bm.edges])
print('edge length p50 %.4f p99 %.4f max %.4f' % (np.percentile(lens, 50), np.percentile(lens, 99), lens.max()))
sel = {f.index for f in bm.faces if max(e.calc_length() for e in f.edges) > lim}
seen = set()
for i in sorted(sel):
    if i in seen:
        continue
    stack = [i]; seen.add(i); grp = []
    while stack:
        j = stack.pop(); grp.append(j)
        for e in bm.faces[j].edges:
            for g in e.link_faces:
                if g.index in sel and g.index not in seen:
                    seen.add(g.index); stack.append(g.index)
    pts = np.array([v.co[:] for j in grp for v in bm.faces[j].verts])
    area = sum(bm.faces[j].calc_area() for j in grp)
    print(len(grp), 'faces area %.5f' % area, 'min', pts.min(0).round(3), 'max', pts.max(0).round(3))
