"""Stage 1 (Blender): Meshy Smart Topology return -> clean static mesh -> atlas UVs -> the Meshy upload.

- joins the return's meshes, applies transforms, turns it by props.json `yaw` (degrees, so the front faces glTF +Z),
  scales it to `height_m` (binding height / UNITS_PER_M), origin at the bottom centre;
- drops loose specks (pieces under 0.05 % of the surface), triangulates, collapse-decimates to `tris` when the return
  is more than 15 % over it;
- UVs by claude_shared/uv_atlas.unwrap with the 2026-11-12 defaults (PartUV charts, seam pass, sparrow), 4-texel margin;
- writes work/<prop>/uv.blend, work/<prop>/uv_report.json, meshy/<prop>/upload_<v>.glb (no material) and
  work/<prop>/upload_mat.glb (a dummy 2048 material, for texture_quality.py).
Refuses to overwrite an existing upload (a paint may belong to it).
Usage: blender -b --factory-startup --python prep_uv.py -- <prop> [version v1]"""
import json
import os
import shutil
import subprocess
import sys

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PROJECT, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'level_generation', 'creatures', 'claude_shared'))
import uv_atlas  # noqa: E402

UNITS_PER_M = 80.0
args = sys.argv[sys.argv.index('--') + 1:]
name = args[0]
version = args[1] if len(args) > 1 else 'v1'
entry = json.load(open(os.path.join(PROJECT, 'props.json')))[name]
work = os.path.join(PROJECT, 'work', name)
os.makedirs(work, exist_ok=True)
upload = os.path.join(PROJECT, 'meshy', name, f'upload_{version}.glb')
if os.path.exists(upload):
    raise SystemExit(f'{upload} exists: a paint may belong to this layout')
st_job = entry.get('st_job', f'{name}_st_v1')
source = os.path.join(PROJECT, entry.get('geometry_source', f'meshy/meshy/{st_job}/model_urls_glb.glb'))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in bpy.context.scene.objects:
    o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
for o in list(bpy.context.scene.objects):
    if o != obj and o.type != 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)
obj.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = 'LOD0'
obj.data.name = 'LOD0'
obj.data.materials.clear()
if entry.get('remesh_voxel'):
    # Kore's orchid bank: Smart Topology returned ~200 loose flowers, which no chart layout packs without fragments.
    # A voxel remesh (voxel = this share of the height) makes one closed mound; the paint carries the flowers.
    zs = [v.co.z for v in obj.data.vertices]
    rm = obj.modifiers.new('remesh', 'REMESH')
    rm.mode = 'VOXEL'
    rm.voxel_size = entry['remesh_voxel'] * (max(zs) - min(zs))
    rm.adaptivity = 0.0
    bpy.ops.object.modifier_apply(modifier=rm.name)
    print('REMESHED voxel', rm.voxel_size, 'faces', len(obj.data.polygons))
while obj.data.uv_layers:
    obj.data.uv_layers.remove(obj.data.uv_layers[0])
for attr in [a.name for a in obj.data.color_attributes]:
    obj.data.color_attributes.remove(obj.data.color_attributes[attr])

me = obj.data
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
yaw = np.radians(entry.get('yaw', 0.0))
if yaw:
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=__import__('mathutils').Matrix.Rotation(yaw, 3, 'Z'))
def components(mesh):
    seen = set()
    for face in mesh.faces:
        if face in seen:
            continue
        pending, part = [face], []
        seen.add(face)
        while pending:
            item = pending.pop()
            part.append(item)
            for edge in item.edges:
                for neighbour in edge.link_faces:
                    if neighbour not in seen:
                        seen.add(neighbour)
                        pending.append(neighbour)
        yield part


total = sum(f.calc_area() for f in bm.faces)
# V-P: props.json `speck` raises the share for heaps of loose chips (rubble, cart load) whose islands fail the gate.
speck = entry.get('speck', 0.0005)
drop = [f for part in components(bm) if sum(f.calc_area() for f in part) < speck * total for f in part]
if drop:
    bmesh.ops.delete(bm, geom=drop, context='FACES')
    print('DROPPED specks faces', len(drop))
bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE')
co = np.array([v.co for v in bm.verts])
lo, hi = co.min(0), co.max(0)
height_m = entry['height'] / UNITS_PER_M
scale = height_m / max(hi[2] - lo[2], 1e-6)
shift = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
if entry.get('keep_xy'):
    # Kore's built props whose origin is placed on purpose (the Cradle bed under the rows' trees): only scale.
    shift[:2] = 0.0
for v in bm.verts:
    v.co = (np.array(v.co) - shift) * scale
rebuild_locker = name == 'hh_weapon_locker' and version == 'v4'
if rebuild_locker:
    # The ST rear and rack panels are detached, nearly flat tetrahedra. Build the two recess depths in the master.
    scraps = []
    for part in components(bm):
        if len(part) <= 10:
            points = np.array([v.co for f in part for v in f.verts])
            extents = np.ptp(points, axis=0)
            rear = points[:, 1].min() > 0.58 and extents[1] < 0.11 and max(extents[0], extents[2]) > 0.36
            rack = (points[:, 1].min() > 0.055 and points[:, 1].max() < 0.145
                    and extents[0] > 0.4 and extents[2] > 0.25)
            if rear or rack:
                scraps.extend(part)
    assert scraps, 'locker rear scraps not found'
    bmesh.ops.delete(bm, geom=scraps, context='FACES')
    panels = [((0.68, 0.735), [(-1.15, 0.12), (1.15, 0.12), (1.21, 0.20), (1.21, 2.99), (0.95, 3.31),
                               (-0.95, 3.31), (-1.21, 2.99), (-1.21, 0.20)]),
              ((0.145, 0.19), [(-0.93, 0.60), (0.93, 0.60), (1.01, 0.68), (1.01, 2.72), (0.86, 2.87),
                               (-0.86, 2.87), (-1.01, 2.72), (-1.01, 0.68)])]
    for depths, outline in panels:
        front, back = [[bm.verts.new((x, y, z)) for x, z in outline] for y in depths]
        panel = [bm.faces.new(front), bm.faces.new(back[::-1])]
        for i in range(len(front)):
            panel.append(bm.faces.new([front[i], back[i], back[i-1], front[i-1]]))
        bmesh.ops.recalc_face_normals(bm, faces=panel)
        bmesh.ops.bevel(bm, geom=list({e for f in panel for e in f.edges}), offset=0.012, segments=1, affect='EDGES')
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me)
bm.free()
print('RETURN tris', len(me.polygons))
target = int(entry['tris'])
if len(me.polygons) > target * 1.15:
    mod = obj.modifiers.new('dec', 'DECIMATE')
    mod.ratio = target / len(me.polygons)
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me)
    bm.free()
print('LOD0 tris', len(me.polygons))
for p in me.polygons:
    p.use_smooth = True
if entry.get('sharp_deg'):
    # Kore's built props (route BP): hard edges stay hard (split normals) instead of smearing under smooth shading.
    me.set_sharp_from_angle(angle=np.radians(entry['sharp_deg']))
me.uv_layers.new(name='UVMap')
options = dict(entry.get('uv', {}))
repack = [str(options.pop('repack_runs', 3)), str(options.pop('repack_seconds', 40))]
options.setdefault('sparrow_runs', 3)
options.setdefault('sparrow_seconds', 40)
if name in ('hh_gate_ring', 'hh_spawn_pod'):
    # Long arcs and root fans surround empty UV space. Cut the low roots or ring into sectors for unwrapping.
    import math
    bm = bmesh.new()
    bm.from_mesh(me)
    sectors = {}
    for face in bm.faces:
        x, y, z = face.calc_center_median()
        if name == 'hh_spawn_pod':
            sectors[face] = (0, int((math.atan2(y, x) + math.pi) * 8 / math.tau) % 8) if z < 0.18 * height_m else (1, 0)
        elif z < 0.22 * height_m:
            sectors[face] = (0, int((math.atan2(x, y) + math.pi) * 4 / math.tau) % 4)
        else:
            sectors[face] = (1, int((math.atan2(x, z - 0.57 * height_m) + math.pi) * 12 / math.tau) % 12)
    cuts = [e for e in bm.edges if len({sectors[f] for f in e.link_faces}) > 1]
    bmesh.ops.split_edges(bm, edges=cuts)
    bm.to_mesh(me)
    bm.free()
    options['weld'] = 0
sectored = bool(entry.get('uv_sectors'))
if sectored:
    # Wave 2 (Kore's wax vat): a revolved prop unwraps as one long wall strip and a disc, which pack under 65 %. Cut the
    # wall and the outer flat rings into `uv_sectors` azimuth sectors (inner discs stay whole); rejoined after packing.
    import math
    n_sec = int(entry['uv_sectors'])
    bm = bmesh.new()
    bm.from_mesh(me)
    r_all = max((v.co.x ** 2 + v.co.y ** 2) ** 0.5 for v in bm.verts)
    sectors = {}
    for face in bm.faces:
        x, y, z = face.calc_center_median()
        if abs(face.normal.z) > 0.9 and (x * x + y * y) ** 0.5 < 0.6 * r_all:
            sectors[face] = ('disc', round(z, 3))
        else:
            sectors[face] = ('wall', int((math.atan2(y, x) + math.pi) * n_sec / math.tau) % n_sec)
    cuts = [e for e in bm.edges if len({sectors[f] for f in e.link_faces}) > 1]
    bmesh.ops.split_edges(bm, edges=cuts)
    bm.to_mesh(me)
    bm.free()
    options['weld'] = 0
if version == 'v1' or rebuild_locker:
    # Preserve PartUV's charts and relative density for the seam pass; Sparrow packs the joined charts below.
    options['packer'] = 'xatlas'
    report = uv_atlas.unwrap(obj, margin_px=options.pop('margin_px', 4), size=2048, **options)
else:
    # Keep the paid original layout. A revised upload rejoins real mesh edges and gets a new Meshy paint.
    seed = os.path.join(work, 'uv_v1.blend')
    if not os.path.exists(seed):
        shutil.copy2(os.path.join(work, 'uv.blend'), seed)
    with bpy.data.libraries.load(seed) as (available, loaded):
        loaded.meshes = ['LOD0']
    me = loaded.meshes[0]
    obj.data = me
    report = json.load(open(os.path.join(work, 'uv_report.json')))
me = obj.data
loops = np.array([p.loop_indices[:] for p in me.polygons])
tri = np.array([p.vertices[:] for p in me.polygons])
xyz = np.array([v.co[:] for v in me.vertices])[tri]
uv = np.array([corner.uv[:] for corner in me.uv_layers.active.data])[loops]
charts = os.path.join(work, 'charts_' + version + '.npz')
packed = os.path.join(work, 'packed_' + version + '.npz')
np.savez(charts, xyz=xyz, tri=tri, uv=uv)
subprocess.run([uv_atlas.SPARROW_PY, '-I', os.path.join(HERE, 'repack_fragments.py'), charts, packed] + repack, check=True)
uv = np.load(packed)['uv'].astype(np.float32)
assert np.array_equal(loops.flatten(), np.arange(len(me.loops)))
me.uv_layers.active.data.foreach_set('uv', uv.ravel())
report.update(packer_used='sparrow', joined_fragments=True)
if name in ('hh_gate_ring', 'hh_spawn_pod') or sectored:
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me)
    bm.free()
json.dump({k: v for k, v in report.items() if isinstance(v, (int, float, str, list, dict))},
          open(os.path.join(work, 'uv_report.json'), 'w'), indent=1, default=str)
print('UV_REPORT', {k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'atlas', 'utilization')})
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(work, 'uv.blend'))
for o in bpy.context.scene.objects:
    o.select_set(o == obj)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.gltf(filepath=upload, use_selection=True, export_format='GLB', export_yup=True,
                          export_materials='NONE', export_animations=False, export_attributes=False)
mat = bpy.data.materials.new('measure')
mat.use_nodes = True
img = bpy.data.images.new('measure', 2048, 2048)
img.generated_color = (0.5, 0.5, 0.5, 1)
img.filepath_raw = os.path.join(work, 'measure.png')
img.file_format = 'PNG'
img.save()
tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = img
mat.node_tree.links.new(tex.outputs[0], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
obj.data.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=os.path.join(work, 'upload_mat.glb'), use_selection=True, export_format='GLB',
                          export_yup=True, export_animations=False, export_attributes=False)
print('PREP_DONE', name, 'tris', len(me.polygons), 'height_m', round(height_m, 3))
