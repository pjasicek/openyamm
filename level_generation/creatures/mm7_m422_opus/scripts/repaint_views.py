"""Paint, step 1: the frozen mesh in sets whose parts never hide each other, each in straight views for the picture model to paint over.
repaint_views.py [set ...] -> work/repaint/<set>_<view>.png, views_<set>.json. Colours only tell the materials apart; gold borders come from the id bake."""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['parts']]; base = lambda n: n.split('.')[0]
S = dict(face=(['Skin', 'Eye', 'Hair', 'Teeth', 'Cavity'], 'Head', (0, -.045, 1.545), .30), coat=(['Top', 'Skirt', 'Front', 'Cuff', 'Shirt', 'Shirt_rim'], 'Body', None, None),
    cape=(['Cape', 'CapeIn', 'Collar', 'Collar_rim', 'Band'], 'Body', None, None), belt=(['Belt', 'Buckle'], 'Body', None, None), boot=(['Shoe', 'Shoe_sole', 'Leg'], 'Body', None, None), handl=(['Hand.L', 'Nails.L'], 'Body', None, None), handr=(['Hand.R', 'Nails.R'], 'Body', None, None))
BLUE, WINE, GOLD, SKIN = (.012, .050, .30), (.15, .012, .016), (.50, .29, .075), (.60, .49, .43)
COL = dict(Skin=SKIN, Hand=SKIN, Nails=(.10, .085, .075), Eye=(.72, .74, .72), Hair=(.075, .075, .080), Teeth=(.70, .63, .47), Cavity=(.05, .008, .008), Top=BLUE, Skirt=BLUE, Front=GOLD, Cuff=(.72, .71, .68), Shirt=(.72, .71, .68), Shirt_rim=(.72, .71, .68), Shoe=(.018, .017, .018), Shoe_sole=(.012, .011, .010), Leg=(.015, .015, .017), Cape=WINE, CapeIn=(.09, .008, .012), Collar=WINE, Collar_rim=GOLD, Band=WINE, Belt=GOLD, Buckle=GOLD, Mantle=GOLD)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; geo = {}
def make(name, keep, which, d):                               # d = view direction: faces turned away are left out (the game draws front faces only; crossing sheets gave black slits)
    if which not in geo: geo[which] = np.load(P / f'work/geo_{which}.npz')
    q = geo[which]; fp = np.array([N[i] for i in q['part']]); k = np.array([n in keep or base(n) in keep for n in fp]); t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ np.array(d) > 0; u, inv = np.unique(q['f'][k], return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(q['v'][u].tolist(), [], inv.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    im = bpy.data.images.load(str(P / f'work/{which}_normal.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; idm = bpy.data.images.load(str(P / f'work/{which}_band.png'), check_existing=True) if (P / f'work/{which}_band.png').exists() else None
    if idm: idm.colorspace_settings.name = 'Non-Color'
    fam = [base(n) for n in fp[k]]; names = sorted(set(fam))
    for c in names:
        m = bpy.data.materials.new(c); m.use_nodes = True; m.use_backface_culling = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*COL[c], 1); b.inputs['Roughness'].default_value = .62 if COL[c] == COL['Mantle'] else .85; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal'])
        if idm and c in ('Skirt', 'Cape'):
            y = t.nodes.new('ShaderNodeTexImage'); y.image = idm; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(y.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*COL[c], 1); mx.inputs[7].default_value = (*COL['Mantle'], 1); t.links.new(mx.outputs[2], b.inputs['Base Color'])
        out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); ms = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], ms.inputs[0]); t.links.new(b.outputs[0], ms.inputs[1]); t.links.new(tr.outputs[0], ms.inputs[2]); t.links.new(ms.outputs[0], out.inputs[0]); me.materials.append(m)
    ix = np.array([names.index(c) for c in fam])
    if 'Eye' in names:                                      # iris and pupil as in the detailed model
        for c, rgb in (('iris', (.30, .33, .31)), ('pupil', (.004, .004, .004))): m = bpy.data.materials.new(c); m.use_nodes = True; next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*rgb, 1); me.materials.append(m)
        rm = np.load(P / 'work/rig.npz'); mm = [str(x) for x in rm['mats']]; key = {tuple(sorted(f)): i for i, f in enumerate(rm['f'].tolist())}; fk = [mm[rm['mat'][key[tuple(sorted(f))]]] for f in q['ri'][k].tolist()]; ix = np.where(np.array(fk) == 'iris', len(names), np.where(np.array(fk) == 'pupil', len(names) + 1, ix))
    me.polygons.foreach_set('material_index', ix); return o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.4; sun.data.angle = .8; sun.data.use_shadow = False; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
VIEW = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))
for name in (sys.argv[sys.argv.index('--') + 1:] or list(S)):
    keep, which, ctr, size = S[name]; q = np.load(P / f'work/geo_{which}.npz'); v = q['v'][np.unique(q['f'][np.array([N[i] in keep or base(N[i]) in keep for i in q['part']])])]; c = np.array(ctr) if ctr else (v.min(0) + v.max(0)) / 2; size = size or float((v.max(0) - v.min(0)).max() * 1.08); (O / f'views_{name}.json').write_text(json.dumps(dict(centre=c.tolist(), size=size, which=which, parts=keep, views=VIEW)))
    for view, (az, el) in VIEW.items():
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); o = make(name, keep, which, d); cam.location = Vector(c) + d * 4; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size; sun.rotation_euler = (-(d + .45 * Vector((math.sin(a - 1), -math.cos(a - 1), 1.2)))).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    print('SET', name, c.round(3), round(size, 3))
