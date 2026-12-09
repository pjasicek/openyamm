"""kr_planter_urn_broken: the finished urn (export/kr_planter_urn.glb, LOD0 with its paint) broken off along a jagged
line round its upper body (no Booleans: the Meshy shell is not closed), the stump left open and drawn double-sided (a broken
pot shows its hollow inside), and three fragments of the lost wall lying flat on the floor
beside it, inside the urn's own height. Same texture, scale and origin as the urn. Writes
work/kr_planter_urn_broken/kr_planter_urn_broken_raw.glb (LOD0 + LOD1, 2) for finalize.py.
Usage: blender -b --factory-startup --python break_urn.py"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
SRC = os.path.join(KIT, 'export', 'kr_planter_urn.glb')
NAME = 'kr_planter_urn_broken'
OUT = os.path.join(KIT, 'work', NAME)
os.makedirs(OUT, exist_ok=True)
random.seed(40)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
urn = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and '_LOD' not in o.name)
for o in list(bpy.context.scene.objects):
    if o != urn:
        bpy.data.objects.remove(o, do_unlink=True)
urn.parent = None
# The imported mesh carries the urn's glTF extras (openyamm_lods): drop them, or every LOD copy exported below would
# point at meshes that do not exist (finalize.py links the new chain on the base mesh only).
for key in list(urn.data.keys()):
    del urn.data[key]
for key in list(urn.keys()):
    del urn[key]
bpy.context.view_layer.objects.active = urn
urn.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
h = max(v.co.z for v in urn.data.vertices)
r = max(math.hypot(v.co.x, v.co.y) for v in urn.data.vertices)

bm = bmesh.new()
bm.from_mesh(urn.data)
uv = bm.loops.layers.uv.active
# The soil's UV: the upward face nearest the top middle.
best, soil_uv = 1e9, Vector((0.5, 0.5))
for f in bm.faces:
    c = f.calc_center_median()
    d = math.hypot(c.x, c.y) + abs(c.z - 0.93 * h) * 3
    if f.normal.z > 0.8 and d < best:
        best, soil_uv = d, f.loops[0][uv].uv.copy()


def break_z(a):
    """The jagged break line: low on the front right, high at the back, with a ragged tooth pattern."""
    base = 0.50 + 0.16 * (0.5 + 0.5 * math.cos(a - math.radians(-35) + math.pi))
    tooth = 0.05 * math.sin(7 * a + 1.3) + 0.035 * math.sin(13 * a + 0.4) + 0.02 * math.sin(23 * a)
    return (base + tooth) * h


lost = [f for f in bm.faces if any(v.co.z > break_z(math.atan2(v.co.y, v.co.x)) for v in f.verts)]
# Three fragments: patches of the lost outer wall, one per angular sector on the front right.
frags = []
for k in range(3):
    lo, hi = math.radians(-95 + 32 * k), math.radians(-95 + 32 * k + 26)
    patch = [f for f in lost if lo <= math.atan2(f.calc_center_median().y, f.calc_center_median().x) < hi
             and math.hypot(f.calc_center_median().x, f.calc_center_median().y) > 0.6 * r
             and f.calc_center_median().z < break_z(0.5 * (lo + hi)) + 0.18 * h]
    frags.append(patch)
frag_bms = []
for k, patch in enumerate(frags):
    if not patch:
        continue
    fb = bmesh.new()
    fuv = fb.loops.layers.uv.new('UVMap')
    vmap = {}
    for f in patch:
        vs = []
        for v in f.verts:
            if v.index not in vmap:
                vmap[v.index] = fb.verts.new(v.co)
            vs.append(vmap[v.index])
        try:
            nf = fb.faces.new(vs)
        except ValueError:
            continue
        for l_new, l_old in zip(nf.loops, f.loops):
            l_new[fuv].uv = l_old[uv].uv
    pts = np.array([v.co[:] for v in fb.verts])
    cen = pts.mean(0)
    w, vec = np.linalg.eigh(np.cov((pts - cen).T))
    normal = Vector(vec[:, 0])                     # the patch's thin direction
    outward = Vector((cen[0], cen[1], 0)).normalized()
    if normal.dot(outward) < 0:
        normal = -normal
    rot = normal.rotation_difference(Vector((0, 0, 1))).to_matrix()
    bmesh.ops.translate(fb, verts=fb.verts, vec=-Vector(cen))
    bmesh.ops.rotate(fb, verts=fb.verts, cent=Vector(), matrix=rot @ Matrix.Rotation(random.uniform(0, 6.28), 3, 'Z'))
    bmesh.ops.scale(fb, verts=fb.verts, vec=(0.85, 0.85, 0.85))
    zmin = min(v.co.z for v in fb.verts)
    ang = math.radians(-70 + 38 * k)
    bmesh.ops.translate(fb, verts=fb.verts, vec=Vector((r * 1.45 * math.cos(ang), r * 1.45 * math.sin(ang), -zmin + 1)))
    frag_bms.append(fb)
bmesh.ops.delete(bm, geom=lost, context='FACES')

# The stump stays open: the broken pot shows its hollow inside (finalize: double-sided material).
loops_found = []
for fb in frag_bms:
    tmp = bpy.data.meshes.new('frag')
    fb.to_mesh(tmp)
    fb.free()
    bm.from_mesh(tmp)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(urn.data)
bm.free()
urn.name = NAME
urn.data.name = NAME
print('BROKEN loops closed', len(loops_found), 'fragments', len(frag_bms), 'faces', len(urn.data.polygons),
      'z max', round(max(v.co.z for v in urn.data.vertices), 3), 'of', round(h, 3))
for level, ratio in enumerate((0.5, 0.25), start=1):
    lod = urn.copy()
    lod.data = urn.data.copy()
    lod.name = f'{NAME}_LOD{level}'
    bpy.context.scene.collection.objects.link(lod)
    mod = lod.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = lod
    for o in bpy.context.scene.objects:
        o.select_set(o == lod)
    bpy.ops.object.modifier_apply(modifier=mod.name)
for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{NAME}_raw.glb'), use_selection=True, export_format='GLB',
                          export_yup=True, export_animations=False, export_attributes=False, export_extras=True)
print('BROKEN exported')
