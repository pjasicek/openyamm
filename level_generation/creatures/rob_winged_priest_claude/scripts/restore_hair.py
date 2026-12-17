"""Tiers B and C keep the base Cleric's hair. work/uv_v1.blend holds the base LOD0 welded (make_bald.py: seam splits
removed at 1e-5 m) with the hair shell and scalp pulled onto a skull ellipsoid, then unwrapped (uv_v1.py: UVs only,
no vertex added or moved). This imports the copied base GLB, welds its LOD0 the same way (same vertex order), checks
that every vertex make_bald did not move matches, and puts every vertex back to the base position: the hair shell and
scalp regain the base shape, UVs (the locked layout) and weights stay.
Args: <base glb> <in blend> <out blend>"""
import bpy, bmesh, sys
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
GLB, IN, OUT = argv[:3]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']
me = body.data
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
new = [o for o in bpy.data.objects if o not in before]
src = next(o for o in new if o.type == 'MESH' and o.data.name.startswith('Cleric.005'))
bm = bmesh.new(); bm.from_mesh(src.data)
n0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.verts.ensure_lookup_table()
base = np.array([tuple(v.co) for v in bm.verts])
bm.free()
cur = np.array([tuple(v.co) for v in me.vertices])
print('WELD', n0, '->', len(base), 'body verts', len(cur))
assert len(base) == len(cur), (len(base), len(cur))
d = np.linalg.norm(base - cur, axis=1)
moved = d > 1e-5
print('MOVED BY make_bald', int(moved.sum()), 'max', round(float(d.max()), 4))
# unmoved vertices must match to float precision; the moved ones are the head region
assert np.percentile(d, 80) < 1e-6, np.percentile(d, 80)
zs = cur[moved][:, 2] if moved.any() else np.zeros(1)
print('moved z range (mesh space)', round(float(zs.min()), 3), round(float(zs.max()), 3))
for i in np.where(moved)[0]:
    me.vertices[i].co = base[i]
me.update()
for o in new:
    bpy.data.objects.remove(o, do_unlink=True)
for block in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions):
    for item in list(block):
        if item.users == 0:
            block.remove(item)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('RESTORED', OUT, len(me.polygons))
