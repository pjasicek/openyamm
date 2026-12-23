"""Face audition: face_try.py out.png <sets.json>. Each set {macro:{}, targets:{}} on the MakeHuman head with eyes, one row per set: front, three-quarter, profile, low three-quarter."""
import bpy, json, math, os, sys
from pathlib import Path
import numpy as np, addon_utils
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; CFG = json.loads((P / 'scripts/pose.json').read_text()); BASE = json.loads((P / 'scripts/face_targets.json').read_text()); sets = json.loads((P / a[1]).read_text())
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
data = Path(os.environ['BLENDER_USER_EXTENSIONS']) / 'blender_org/mpfb/data/targets'; sys.path.insert(0, str(P / 'scripts'))
S0 = .19; sc = bpy.context.scene; res = 800; rowsI = []; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.color_type = 'MATERIAL'; sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = S0; sc.render.resolution_x = sc.render.resolution_y = res
def mat(n, c): m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); return m
SK, EW, IR, PU = mat('s', (.36, .235, .175)), mat('w', (.62, .60, .56)), mat('i', (.12, .16, .10)), mat('p', (.01, .01, .01))
for S in sets:
    h = HumanService.create_human(macro_detail_dict={**CFG['macro'], **S.get('macro', {}), "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}); T = {**(BASE if not S.get('new') else {k: v for k, v in BASE.items() if not k.startswith(('head', 'l-cheek', 'r-cheek', 'chin', 'nose', 'mouth', 'eyebrows', 'l-eye', 'r-eye', 'forehead', 'measure-neck'))}), **S.get('targets', {})}
    for k in list(T):
        if k.startswith('l-'): T.setdefault('r-' + k[2:], T[k]); T['r-' + k[2:]] = T[k]
    for n, w in T.items():
        hits = list(data.glob(f'**/{n}.target*')); assert hits, n
        if w: TargetService.load_target(h, str(hits[0]), weight=w, name=n)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for m in h.modifiers: m.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); full = h.evaluated_get(dg).to_mesh(); V = np.array([h.matrix_world @ x.co for x in full.vertices]); G = {g.name: g.index for g in h.vertex_groups}
    def cen(g): i = G[g]; return np.mean([V[x.index] for x in h.data.vertices if any(q.group == i for q in x.groups)], axis=0)
    eyes = {'L': cen('joint-l-eye'), 'R': cen('joint-r-eye')}; bi = G['body']; body = np.array([any(q.group == bi for q in x.groups) for x in h.data.vertices]); F = [p.vertices[:] for p in full.polygons if body[list(p.vertices)].all()]; ex = eyes['L']
    keep = body & (V[:, 2] > ex[2] - .22) & (np.abs(V[:, 0]) < .16); F = [f for f in F if keep[list(f)].all()]; ix = np.full(len(V), -1); u = np.unique(np.concatenate([list(f) for f in F])); ix[u] = np.arange(len(u)); v = V[u]
    if 'sculpt' in S:
        import importlib, sculpt; importlib.reload(sculpt); v, _ = sculpt.face(v, [[int(ix[i]) for i in f] for f in F], eyes, S['sculpt'])
    v = v * [.905, 1, 1]; eyes = {q: e * [.905, 1, 1] for q, e in eyes.items()}; ex = eyes['L']      # her final proportions (warp.py)
    me = bpy.data.meshes.new('h'); me.from_pydata(v.tolist(), [], [[int(ix[i]) for i in f] for f in F]); o = bpy.data.objects.new('H', me); sc.collection.objects.link(o); me.materials.append(SK); o.modifiers.new('s', 'SUBSURF').render_levels = 2; o.modifiers['s'].levels = 2
    for p in me.polygons: p.use_smooth = True
    ob = [o]; bpy.data.objects.remove(h)
    for s, k in (('L', 1), ('R', -1)):
        e = eyes[s] + (0, S.get('ey', .0), 0); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=40, radius=S.get('r', .0130), location=e.tolist(), rotation=(math.radians(90), 0, k * math.radians(1.5))); q = bpy.context.object; ob.append(q)
        for m in (EW, IR, PU): q.data.materials.append(m)
        for p in q.data.polygons: an = math.acos(np.clip(p.center.normalized().z, -1, 1)); p.material_index = 2 if an < .19 else 1 if an < .485 else 0; p.use_smooth = True
    c = Vector((0, ex[1] + .05, ex[2] - .040)); row = []; print('SET', S.get('name'), 'eye', ex.round(4), 'width at eye', np.ptp(v[np.abs(v[:, 2] - ex[2]) < .006][:, 0]).round(3))
    for az, el in ((0, 0), (52, 0), (90, 0)):
        az, el = math.radians(az), math.radians(el); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); cam.location = c + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(P / 'work/tmp/ft.png'); bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath, check_existing=False); px = np.empty(res * res * 4, 'f4'); im.pixels.foreach_get(px); row.append(px.reshape(res, res, 4)); bpy.data.images.remove(im)
    rowsI.append(np.concatenate(row, 1))
    for q in ob: bpy.data.objects.remove(q)
I = np.concatenate(rowsI[::-1], 0); im = bpy.data.images.new('o', I.shape[1], I.shape[0]); im.pixels.foreach_set(I.ravel()); im.filepath_raw = str(P / a[0]); im.file_format = 'PNG'; im.save(); print('DONE')
