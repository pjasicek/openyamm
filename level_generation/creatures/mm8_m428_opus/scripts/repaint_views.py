"""Paint, step 1: the frozen mesh in sets whose parts never hide each other, each in straight views for the picture model to paint over.
repaint_views.py [set ...] -> work/repaint/<set>_<view>.png, views_<set>.json. Colours only tell the materials apart; the eyelets come from the id bake."""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['parts']] + ['Scalp']; base = lambda n: n.split('.')[0] if n.startswith('Hair') else 'Lining' if n.endswith(('_in', '_disc', '_shelf')) or '_wall' in n else n.split('.')[0].split('_')[0]
S = dict(skin=(['Skin', 'Eye', 'Scalp'], 'Head', (0, -.03, 1.575), .47), hairf=(['Hair_fringe', 'Hair_lock'], 'Head', None, None), hairb=(['Hair_back'], 'Head', None, None), bodice=(['Bodice', 'Welt', 'Strap', 'Slide', 'Chemise', 'Lace'], 'Body', None, None), skirt=(['Overskirt'], 'Body', None, None),
    under=(['Underskirt', 'Shoe', 'Sole', 'Heel'], 'Body', None, None), sleeves=(['Sleeve', 'Flounce', 'Armband'], 'Body', None, None), belt=(['Belt', 'Buckle', 'Scabbard', 'Scab'], 'Body', None, None), handl=(['Hand.L'], 'Body', None, None), handr=(['Hand.R'], 'Body', None, None))
GREEN, LINEN, HAIR, SKIN, BRASS = (.035, .16, .045), (.42, .41, .43), (.62, .60, .57), (.46, .20, .10), (.55, .36, .08)
COL = dict(Skin=SKIN, Hand=SKIN, Scalp=HAIR, Eye=(.75, .75, .72), Hair_fringe=HAIR, Hair_lock=HAIR, Hair_back=HAIR, Bodice=GREEN, Welt=GREEN, Strap=GREEN, Overskirt=GREEN, Armband=GREEN, Slide=BRASS, Buckle=BRASS, Scab=BRASS, Chemise=LINEN, Sleeve=LINEN, Flounce=LINEN, Underskirt=LINEN, Lace=(.20, .07, .025), Belt=(.06, .035, .022), Scabbard=(.06, .035, .022), Shoe=(.03, .02, .015), Sole=(.015, .012, .01), Heel=(.015, .012, .01), Lining=GREEN)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; geo = {}
def make(name, keep, which, d):                               # d = view direction: faces turned away are left out (the game draws front faces only; crossing sheets gave black slits)
    if which not in geo: geo[which] = np.load(P / f'work/geo_{which}.npz')
    q = geo[which]; fp = np.array([N[i] for i in q['part']]); k = np.array([n in keep or base(n) in keep for n in fp]); t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ np.array(d) > 0; u, inv = np.unique(q['f'][k], return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(q['v'][u].tolist(), [], inv.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    im = bpy.data.images.load(str(P / f'work/{which}_normal.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; idm = bpy.data.images.load(str(P / f'work/{which}_brass.png'), check_existing=True) if (P / f'work/{which}_brass.png').exists() else None
    if idm: idm.colorspace_settings.name = 'Non-Color'
    fam = [base(n) for n in fp[k]]; names = sorted(set(fam))
    for c in names:
        m = bpy.data.materials.new(c); m.use_nodes = True; m.use_backface_culling = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*COL[c], 1); b.inputs['Roughness'].default_value = .62 if COL[c] == BRASS else .85; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal'])
        if idm and c == 'Bodice':
            y = t.nodes.new('ShaderNodeTexImage'); y.image = idm; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(y.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*COL[c], 1); mx.inputs[7].default_value = (*BRASS, 1); t.links.new(mx.outputs[2], b.inputs['Base Color'])
        out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); ms = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], ms.inputs[0]); t.links.new(b.outputs[0], ms.inputs[1]); t.links.new(tr.outputs[0], ms.inputs[2]); t.links.new(ms.outputs[0], out.inputs[0]); me.materials.append(m)
    me.polygons.foreach_set('material_index', [names.index(c) for c in fam]); return o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.4; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))
O.mkdir(exist_ok=True)
for name in (sys.argv[sys.argv.index('--') + 1:] or list(S)):
    keep, which, ctr, size = S[name]; q = np.load(P / f'work/geo_{which}.npz'); v = q['v'][np.unique(q['f'][np.array([N[i] in keep or base(N[i]) in keep for i in q['part']])])]; c = np.array(ctr) if ctr else (v.min(0) + v.max(0)) / 2; size = size or float((v.max(0) - v.min(0)).max() * 1.08); (O / f'views_{name}.json').write_text(json.dumps(dict(centre=c.tolist(), size=size, which=which, parts=keep, views=VIEW)))
    for view, (az, el) in VIEW.items():
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); o = make(name, keep, which, d); cam.location = Vector(c) + d * 4; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sun.rotation_euler = (-(d + Vector((math.sin(a - 1), -math.cos(a - 1), 1.2)))).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    print('SET', name, c.round(3), round(size, 3))
