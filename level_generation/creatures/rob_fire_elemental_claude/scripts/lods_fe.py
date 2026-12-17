"""Body LODs from the locked LOD0 (work/uv_v1s.blend): Blender collapse with every UV-seam vertex held (decimate
vertex group weight 0 on vertices whose corners carry more than one UV), so no lower-LOD face spans two charts and
the LOD0 paint stays valid; weights interpolate through the collapse and are renormalised. Writes one npz per LOD
(export_npz.py's layout) for splice_fe.py.
Usage: run_creature_blender.sh ... lods_fe.py -- <blend> <out prefix> <triangles LOD1> [<triangles LOD2> ...]
       [<protect.json>]  (points [x, y, z, r] in the mesh frame: LOD0 vertices within r are held too)"""
import bpy, bmesh, json, sys
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
blend, out = args[0], args[1]
targets = [int(a) for a in args[2:] if not a.endswith(".json")]
# protected points [x, y, z, radius] (mesh frame) from lod_escape_points.py: LOD0 vertices within reach stay
protect_files = [a for a in args[2:] if a.endswith('.json')]
protect = json.load(open(protect_files[0])) if protect_files else []
bpy.ops.wm.open_mainfile(filepath=blend)
src = bpy.data.objects['Body']
me0 = src.data
uv0 = me0.uv_layers[0].data
seen = {}
for p in me0.polygons:
    for li in p.loop_indices:
        v = me0.loops[li].vertex_index
        seen.setdefault(v, set()).add((round(uv0[li].uv[0], 6), round(uv0[li].uv[1], 6)))
seam = {v for v, s in seen.items() if len(s) > 1}
# the leg-split closing fans (leg_split.py) carry one UV point: zero UV area. Held too, or the far collapse stretches
# them into dark shards across the leg charts (LOD2 escapes at the crotch, review/lod2_escapes/, 2026-12-11)
fan = set()
for p in me0.polygons:
    (a, b, c) = [uv0[li].uv for li in list(p.loop_indices)[:3]]
    if abs((b - a).cross(c - a)) < 1e-9:
        fan |= set(p.vertices)
seam |= fan
print('FAN vertices held', len(fan))
if protect:
    V0 = np.array([tuple(v.co) for v in me0.vertices])
    for x, y, z, r in protect:
        seam |= set(np.flatnonzero(np.linalg.norm(V0 - (x, y, z), axis=1) <= r).tolist())
    print("PROTECTED points", len(protect))
print('SEAM vertices', len(seam), 'of', len(me0.vertices))


def export(ob, path):
    me = ob.data
    co = np.array([tuple(ob.matrix_world @ v.co) for v in me.vertices], np.float64)
    tris = np.array([tuple(p.vertices) for p in me.polygons], np.int64)
    names = [vg.name for vg in ob.vertex_groups if vg.name != 'decimate']
    gi = {vg.index: names.index(vg.name) for vg in ob.vertex_groups if vg.name in names}
    W = np.zeros((len(co), len(names)), np.float32)
    for v in me.vertices:
        for g in v.groups:
            if g.group in gi:
                W[v.index, gi[g.group]] = g.weight
    tot = W.sum(1, keepdims=True)
    assert (tot > 1e-4).all(), int((tot <= 1e-4).sum())
    W /= tot
    uv = me.uv_layers[0].data
    cuv = np.array([tuple(uv[li].uv) for p in me.polygons for li in p.loop_indices], np.float64).reshape(-1, 3, 2)
    np.savez(path, co=co, tris=tris, W=W, names=np.array(names), corner_uv=cuv)
    print('NPZ', path, len(tris), 'triangles')


for k, target in enumerate(targets):
    ob = src.copy(); ob.data = src.data.copy(); bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.clear()
    vg = ob.vertex_groups.new(name='decimate')
    vg.add([v.index for v in ob.data.vertices if v.index not in seam], 1.0, 'REPLACE')
    vg.add(sorted(seam), 0.0, 'REPLACE')
    n0 = len(ob.data.polygons)
    ratio = target / n0
    for it in range(10):
        mod = ob.modifiers.new('dec', 'DECIMATE'); mod.decimate_type = 'COLLAPSE'; mod.ratio = ratio
        mod.vertex_group = 'decimate'; mod.vertex_group_factor = 1.0; mod.use_collapse_triangulate = True
        n = len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
        ob.modifiers.remove(mod)
        if abs(n - target) < 0.03 * target:
            break
        ratio = min(1.0, ratio * target / n)
    mod = ob.modifiers.new('dec', 'DECIMATE'); mod.decimate_type = 'COLLAPSE'; mod.ratio = ratio
    mod.vertex_group = 'decimate'; mod.vertex_group_factor = 1.0; mod.use_collapse_triangulate = True
    for o in bpy.data.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier='dec')
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    print('LOD', k + 1, 'target', target, 'got', len(ob.data.polygons), 'ratio', round(ratio, 4))
    export(ob, f'{out}_lod{k + 1}.npz')
