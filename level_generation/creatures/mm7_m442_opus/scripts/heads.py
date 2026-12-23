"""Head pictures with the paint masks: heads.py <blend> <out.png> [views=az/el,...] [at=x,y,z] [size=] [res=] [tint=0|1]. The shape is the file's own (normals kept);
brows, lid line, lips and the dark of the mouth are tinted from the detailed head so that both meshes can be judged like the sprite."""
import bpy, bmesh, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; blend, out = a[:2]; kw = dict(x.split('=', 1) for x in a[2:]); src = kw.get('src', str(P / 'work/head.blend'))
bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve())); sc = bpy.context.scene; sk = bpy.data.objects['Skin']
if Path(src).resolve() == Path(blend).resolve(): hi = sk.data.copy()
else:
    with bpy.data.libraries.load(src) as (x, y): y.objects = ['Skin']
    hi = y.objects[0].data
HV = np.array([v.co[:] for v in hi.vertices]); HF = [p.vertices[:] for p in hi.polygons]; T = BVHTree.FromPolygons(HV.tolist(), HF); M = {}
for n in ('brow', 'lip', 'mouth'): q = np.empty(len(HV), 'f4'); hi.attributes[n].data.foreach_get('value', q); M[n] = q
me = sk.data; nv = np.array([v.normal[:] for v in me.vertices]); ov = np.array([v.co[:] for v in me.vertices]); of = [p.vertices[:] for p in me.polygons]; OT = BVHTree.FromPolygons(ov.tolist(), of)
def bary(tree, V, F, A, p):
    h, _, f, _ = tree.find_nearest(Vector(p)); w = np.array(poly_3d_calc([Vector(V[i]) for i in F[f]], h)); w = np.nan_to_num(w); return (w[:, None] * A[list(F[f])]).sum(0)
cz = np.median(HV[M['lip'] > .5], 0) if (M['lip'] > .5).any() else np.array([0, -.14, 1.41])
bm = bmesh.new(); bm.from_mesh(me)
cuts = 9 if len(of) < 6000 else 2; near = [e for e in bm.edges if all(v.co.y < -.05 and cz[2] - .03 < v.co.z < cz[2] + .13 and abs(v.co.x) < .062 for v in e.verts)]
bmesh.ops.subdivide_edges(bm, edges=near, cuts=cuts, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
v = np.array([x.co[:] for x in me.vertices]); N = np.array([bary(OT, ov, of, nv, p) for p in v]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
for p in me.polygons: p.use_smooth = True
me.normals_split_custom_set_from_vertices(N.tolist()); AT = np.c_[M['brow'], M['lip'], M['mouth']]; m_ = np.array([bary(T, HV, HF, AT, p) if (p[1] < -.05 and cz[2] - .03 < p[2] < cz[2] + .13) else np.zeros(3) for p in v]); m_ = np.clip((m_ - .35) / .3, 0, 1)
skin = np.array((.17, .29, .045)); C = np.tile(skin, (len(v), 1))
if kw.get('tint', '1') == '1':
    for k, c in ((1, (.050, .062, .020)), (2, (.012, .012, .008)), (0, (.030, .036, .018))): C = C * (1 - m_[:, k:k + 1]) + np.array(c) * m_[:, k:k + 1]
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = o.name in ('VestPlain', 'Sickle_low', 'Body', 'EyeLow.L', 'EyeLow.R'); at = o.data.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = at; ms = [tuple(m.diffuse_color) if m else (.5, .5, .5, 1) for m in o.data.materials]
        if o is sk: li = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', li); at.data.foreach_set('color', np.c_[C[li], np.ones(len(li))].astype('f4').ravel())
        else: at.data.foreach_set('color', np.array([ms[p.material_index] for p in o.data.polygons for _ in p.loop_indices], 'f4').ravel())
    elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.color_type = 'VERTEX'; sh.show_specular_highlight = False; sh.show_backface_culling = kw.get('cull', '1') == '1'; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1)
res = int(kw.get('res', 900)); c = Vector([float(x) for x in kw.get('at', '0,-.02,1.5').split(',')]); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = float(kw.get('size', .44)); sc.render.resolution_x = sc.render.resolution_y = res; ims = []
for w in kw.get('views', '0/0,-45/0,-90/0,-180/0').split(','):
    az, el = (math.radians(float(x)) for x in w.split('/')); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); cam.location = c + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(P / f'work/tmp/{Path(out).stem}_h.png'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath); px = np.empty(res * res * 4, 'f4'); im.pixels.foreach_get(px); ims.append(px.reshape(res, res, 4)); bpy.data.images.remove(im)
row = np.concatenate(ims, 1); im = bpy.data.images.new('o', row.shape[1], res); im.pixels.foreach_set(row.ravel()); im.filepath_raw = str(Path(out).resolve()); im.file_format = 'PNG'; im.save(); print('HEADS', out)
