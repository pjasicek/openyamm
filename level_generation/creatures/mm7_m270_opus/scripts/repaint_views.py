"""Paint, step 1 (Blender): repaint_views.py [set ...]: the frozen mesh in the sets of sets.py, each in straight views for the picture model to paint over -> work/repaint/<set>_<view>.png, views_<set>.json."""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from sets import S, FAM, picks
O = P / 'work/repaint'; O.mkdir(exist_ok=True)
COL = dict(Steel=(.42, .43, .47), Gold=(.46, .27, .05), Mail=(.17, .165, .22), Skull=(.55, .47, .33), Skin=(.32, .24, .15), Teeth=(.45, .36, .20), Bone=(.50, .42, .29), Sinew=(.12, .06, .04), Shoe=(.20, .20, .21), Pearl=(.62, .62, .72), Wood=(.085, .048, .028), Crystal=(.50, .01, .02), Dark=(.02, .02, .02))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(keep, q, N, which, d):                               # faces turned away are left out: the game draws front faces only
    fp = np.array(N)[q['part']]; k = np.isin(fp, keep) & ~q['lin']; t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ np.array(d) > 0; u, inv = np.unique(q['f'][k], return_inverse=True); me = bpy.data.meshes.new('m'); me.from_pydata(q['v'][u].tolist(), [], inv.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o)
    im = bpy.data.images.load(str(P / f'work/{which}_normal.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; fam = [FAM(n) for n in fp[k]]; names = sorted(set(fam))
    for c in names:
        m = bpy.data.materials.new(c); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*COL[c], 1); b.inputs['Roughness'].default_value = .7; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal']); me.materials.append(m)
    me.polygons.foreach_set('material_index', [names.index(c) for c in fam]); return o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.36, .40, .47, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.5; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
for name in (sys.argv[sys.argv.index('--') + 1:] or list(S)):
    s = S[name]; which = s['which']; q = dict(np.load(P / f'work/frozen/geo_{which}.npz')); N = [str(x) for x in q['parts']]; keep = [n for n in N if picks(name, n)]; v = q['v'][np.unique(q['f'][np.isin(np.array(N)[q['part']], keep) & ~q['lin']])]; lo, hi = v.min(0), v.max(0)
    if 'z' in s: h = hi[2] - lo[2]; lo[2], hi[2] = lo[2] + s['z'][0] * h, lo[2] + s['z'][1] * h
    c = (lo + hi) / 2; size = float(np.linalg.norm(hi - lo) if any(e for _, e in s['views'].values()) and name != 'coif' else (hi - lo).max()) * 1.08; info = dict(centre=c.tolist(), size=size, which=which, parts=keep, views=s['views']); (O / f'views_{name}.json').write_text(json.dumps(info))
    for view, (az, el) in s['views'].items():
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); o = make(keep, q, N, which, d); cam.location = Vector(c) + d * 4; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sun.rotation_euler = (-(d + Vector((math.sin(a - 1), -math.cos(a - 1), 1.2)))).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    print('SET', name, c.round(3), round(size, 3), 'parts', len(keep), flush=True)
