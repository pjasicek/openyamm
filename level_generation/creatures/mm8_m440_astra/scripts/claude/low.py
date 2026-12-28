"""Blender: game mesh of the skin and the vest. low.py -- <out.npz> <in: work/c/pieces.npz> name:count[,count...] ...
Collapse decimation with a vertex group that protects face, hands, feet and the joints. Only positions and faces come back; weights, parts and normals are read off the dense mesh by finish.py."""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; d = dict(np.load(a[1])); out = {}
for job in a[2:]:
    name, counts = job.split(':'); v, f = d[name + '_vb'], d[name + '_f']; imp = d.get(name + '_imp')
    me = bpy.data.meshes.new(name); me.from_pydata((v / 100).tolist(), [], f.tolist()); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if imp is not None:
        g = ob.vertex_groups.new(name='imp')
        for w in np.unique(imp.round(2)): g.add(np.nonzero(imp.round(2) == w)[0].tolist(), float(w), 'REPLACE')
    for n in [int(x) for x in counts.split(',')]:
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = n / len(f); m.use_collapse_triangulate = True
        if imp is not None: m.vertex_group = 'imp'; m.vertex_group_factor = float(d.get(name + '_fac', 1.)); m.invert_vertex_group = True
        dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh(); q = np.array([p.vertices[:] for p in e.polygons if len(p.vertices) == 3]); vv = np.array([x.co[:] for x in e.vertices]) * 100
        out[f'{name}_{n}_v'], out[f'{name}_{n}_f'] = vv, q; print(name, n, len(q)); ob.modifiers.clear()
np.savez(a[0], **out)
