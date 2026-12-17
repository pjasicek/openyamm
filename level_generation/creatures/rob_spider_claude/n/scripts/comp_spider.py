"""Connected pieces of the Meshy Smart Topology spider (welded at 1e-5), ground at z=0, with renders coloured per
piece (top, front, side, three-quarter). Writes n/work/components.json, component_labels.npy, clean_v0.blend and
n/review/pieces_*.png. Args: <meshy glb (project relative)>"""
import bpy, bmesh, os, sys, json, colorsys
import numpy as np
from mathutils import Vector, Matrix

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.dirname(N)
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
src = os.path.join(PROJ, argv[0] if argv else 'meshy/spider_st_v1/model_urls_glb.glb')
TAG = argv[1] if len(argv) > 1 else 'v0'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
mesh = bpy.context.view_layer.objects.active
for o in list(bpy.data.objects):
    if o is not mesh:
        bpy.data.objects.remove(o, do_unlink=True)
mesh.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bm = bmesh.new(); bm.from_mesh(mesh.data)
nv0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.to_mesh(mesh.data); bm.free()
co = np.array([tuple(v.co) for v in mesh.data.vertices])
zmin = co[:, 2].min()
for v in mesh.data.vertices:
    v.co.z -= zmin
mesh.name = mesh.data.name = 'Spider'
co = np.array([tuple(v.co) for v in mesh.data.vertices])
bm = bmesh.new(); bm.from_mesh(mesh.data); bm.verts.ensure_lookup_table()
label = -np.ones(len(bm.verts), int); comps = []
for v in bm.verts:
    if label[v.index] >= 0:
        continue
    k = len(comps); st = [v]; label[v.index] = k; idx = []
    while st:
        x = st.pop(); idx.append(x.index)
        for e in x.link_edges:
            w = e.other_vert(x)
            if label[w.index] < 0:
                label[w.index] = k; st.append(w)
    comps.append(idx)
bm.free()
out = []
for k, idx in enumerate(comps):
    p = co[idx]; c = p.mean(0); u, s, vt = np.linalg.svd(p - c, full_matrices=False); ax = vt[0]
    t = (p - c) @ ax; a, b = c + ax * t.min(), c + ax * t.max()
    out.append({'k': k, 'n': len(idx), 'c': c.round(3).tolist(), 'a': a.round(3).tolist(), 'b': b.round(3).tolist(),
                'len': round(float(t.max() - t.min()), 3), 'zmin': round(float(p[:, 2].min()), 3),
                'zmax': round(float(p[:, 2].max()), 3)})
os.makedirs(os.path.join(N, 'work'), exist_ok=True)
np.save(os.path.join(N, 'work', f'labels_{TAG}.npy'), label)
json.dump({'zmin': float(zmin), 'verts_before_weld': nv0, 'verts': len(co), 'tris': sum(len(p.vertices) - 2 for p in mesh.data.polygons),
           'bbox': [co.min(0).round(3).tolist(), co.max(0).round(3).tolist()], 'components': out},
          open(os.path.join(N, 'work', f'components_{TAG}.json'), 'w'), indent=1)
print('MESH verts', nv0, '->', len(co), 'pieces', len(comps), 'bbox', co.min(0).round(3), co.max(0).round(3))
for o in sorted(out, key=lambda o: -o['n'])[:60]:
    print('COMP', o['k'], o['n'], o['c'], 'len', o['len'], 'z', o['zmin'], o['zmax'])

# colour per piece (vertex colours) and render
col = mesh.data.color_attributes.new('piece', 'BYTE_COLOR', 'POINT')
rng = np.random.default_rng(3)
hues = rng.permutation(len(comps)) / max(len(comps), 1)
for i in range(len(co)):
    r, g, b = colorsys.hsv_to_rgb(hues[label[i]], 0.75, 0.95)
    col.data[i].color = (r, g, b, 1)
for p in mesh.data.polygons:
    p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(N, 'work', f'clean_{TAG}.blend'))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_cavity = True
sh.background_type = 'VIEWPORT'; sh.background_color = (0.2, 0.2, 0.22)
sc.render.resolution_x, sc.render.resolution_y = 1200, 900
lo, hi = co.min(0), co.max(0); ctr = Vector(((lo + hi) / 2).tolist()); ext = float((hi - lo).max())
os.makedirs(os.path.join(N, 'review'), exist_ok=True)
full = ctr
for name, d in (('top', (0, 0, 1)), ('front', (0, -1, 0)), ('side', (1, 0, 0)), ('back', (0, 1, 0)),
                ('tq', (0.7, -0.7, 0.45)), ('close', (0.7, -0.7, 0.35)), ('closeknee', (0.3, -0.9, 0.5))):
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = ext * 1.1
    ctr = full
    if name == 'close':
        cd.ortho_scale = 0.42; ctr = Vector((0, -0.03, 0.38))
    if name == 'closeknee':
        cd.ortho_scale = 0.35; ctr = Vector((0.25, -0.2, 0.42))
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam)
    loc = ctr + Vector(d).normalized() * ext * 3
    dirv = (ctr - loc).normalized()
    up = 'Y' if name != 'top' else 'Y'
    cam.matrix_world = Matrix.Translation(loc) @ dirv.to_track_quat('-Z', up).to_matrix().to_4x4()
    cd.clip_end = ext * 10
    sc.camera = cam
    sc.render.filepath = os.path.join(N, 'review', f'pieces_{TAG}_{name}.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
print('RENDERED')
