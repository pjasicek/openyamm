"""Paint, step 1: straight views of the frozen game mesh with its baked relief, set by set, for the picture model to paint over. repaint_views.py [set ...] -> work/repaint/<set>_<view>.png or
<set>_sheet.png (2 x 2 views), <set>.json (centre and size)."""
import bpy, json, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from sets import *; O = P / 'work/repaint'; O.mkdir(exist_ok=True); names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]
COL = dict(Skin=(.075, .20, .235), Head=(.075, .20, .235), FinSpine=(.075, .20, .235), FinRib=(.075, .20, .235), Fin=(.42, .33, .25), Eye=(.62, .38, .06), Fang=(.70, .60, .42), Tooth=(.70, .60, .42), Claw=(.70, .60, .42), Tunic=(.10, .33, .14), Skirt=(.10, .33, .14), Scarf=(.24, .12, .045), Belt=(.26, .13, .05), Bind=(.26, .13, .05), Cord=(.26, .13, .05), Rings=(.60, .42, .14), Ruff=(.70, .68, .66), Fringe=(.70, .68, .66), Gorget=(.70, .68, .66), Apron=(.26, .13, .05))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.3; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for name in args or SETS:
    uvs, mirror, views, sheet = SETS[name]; q = np.load(P / f'work/geo_{uvs}.npz'); s = assign(q, names); c = q['v'][q['f']].mean(1); k = (s == name) & ((c[:, 0] > 0) if mirror and name != 'head' else True); f = q['f'][k]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(q['v'][u].tolist(), [], f.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    fm = [fam(names[i]) for i in q['part'][q['f'][k][:, 0]]]; ns = sorted(set(fm)); im = bpy.data.images.load(str(P / f'work/{uvs}_normal.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'
    for n in ns:
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*COL[n], 1); b.inputs['Roughness'].default_value = .7; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal']); me.materials.append(m)
        if n == 'Apron':                                   # the check is laid out here, so that front and back and every fold agree
            g = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / .046, 0, 1 / .034); mp.inputs['Location'].default_value = (.001, .5, .001); ck = t.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1; ck.inputs['Color1'].default_value = (*COL['Skirt'], 1); ck.inputs['Color2'].default_value = (.33, .15, .055, 1); t.links.new(g.outputs['Object'], mp.inputs['Vector']); t.links.new(mp.outputs[0], ck.inputs['Vector']); t.links.new(ck.outputs['Color'], b.inputs['Base Color'])
    me.polygons.foreach_set('material_index', [ns.index(n) for n in fm]); v = q['v'][u]; ctr = (v.min(0) + v.max(0)) / 2; size = float((v.max(0) - v.min(0)).max() * 1.08); S = 1254 if not sheet else 1024; pics = []
    for x in sc.collection.objects:
        if x.type == 'MESH': x.hide_render = x is not o
    for i, view in enumerate(views):
        d, r, up = axes(view); M = Matrix.Identity(4); M.col[0][:3] = r; M.col[1][:3] = up; M.col[2][:3] = d; M.translation = Vector(ctr + d * 4); cam.matrix_world = M; cam.data.ortho_scale = size; L = d + .7 * up - .6 * r; sun.rotation_euler = Vector(-L).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x = sc.render.resolution_y = S; p = O / f'{name}_{view}.png'; sc.render.filepath = str(p); bpy.ops.render.render(write_still=True); pics.append(p)
    if sheet:
        a = np.zeros((2 * S, 2 * S, 4), 'f4'); a[..., :3] = .735; a[..., 3] = 1
        for i, p in enumerate(pics): z = bpy.data.images.load(str(p)); z.colorspace_settings.name = 'Non-Color'; b = np.array(z.pixels[:], 'f4').reshape(S, S, 4)[::-1]; x0, y0 = panel(i, S); a[y0:y0 + S, x0:x0 + S] = b
        z = bpy.data.images.new('sheet', 2 * S, 2 * S); z.colorspace_settings.name = 'Non-Color'; z.pixels = a[::-1].ravel(); z.filepath_raw = str(O / f'{name}_sheet.png'); z.file_format = 'PNG'; z.save()
    (O / f'{name}.json').write_text(json.dumps(dict(centre=ctr.tolist(), size=size, views=views, sheet=sheet))); print('SET', name, len(f), 'tris', ns, 'size', round(size, 3))
