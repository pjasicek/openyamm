"""Paint, step 4 (Blender): bake.py <Skin|Gear|Head|Club>: tangent normals and a material number per texel from the detailed mesh, group by group (groups never catch each other), and occlusion with the whole figure. -> work/t/<atlas>_{normal,id,ao}.png (normal and id 2x). Second word ao: the occlusion only."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; WD = P / 'work/t'; which = sys.argv[sys.argv.index('--') + 1]; N = dict(Skin=2048, Gear=2048, Head=1024, Club=1024)[which]; m = dict(np.load(WD / 'mesh.npz')); h = dict(np.load(WD / 'high.npz')); part = m['part'].astype(str); fam = np.array([p.split('.')[0] for p in part]); mine = m['atlas'] == which
G = {'Face': 'Skin', 'Nape': 'Skin', 'Breast': 'Skin', 'Belly': 'Skin', 'Back': 'Skin', 'Hips': 'Skin', 'Arm': 'Skin', 'Hand': 'Skin', 'Leg': 'Skin', 'Foot': 'Skin', 'Skirt in': 'Skirt', 'Rag in': 'Rag', 'Spike': 'Pad', 'Spike base': 'Pad', 'Club head': 'Club', 'Club handle': 'Club', 'Band stud': 'Cross band', 'Vest stud': 'Vest', 'Rim stud': 'Helmet', 'Crest stud': 'Crest', 'Greave': 'Plate', 'Cuff': 'Plate', 'Greave stud': 'Plate', 'Cuff stud': 'Plate'}
grp = np.array([G.get(x, x) for x in fam]); EXT = dict(Skin=.007, Vest=.008, Skirt=.014, Rag=.006, Helmet=.008, Horn=.007, Club=.012, Plate=.010, Belt=.007, Pad=.008, Tusk=.004, Eye=.004)
EXT.update({'Shin pelt': .014, 'Bicep pelt': .012, 'Shin cord': .004, 'Bicep cord': .004, 'Wrap cord': .004, 'Wrap': .007})
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MATS = sorted(set(h['m'].astype(str))); (WD / 'mats.json').write_text(json.dumps(MATS))
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def tex(im): x = bpy.data.materials.new('bake'); x.use_nodes = True; t = x.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; x.node_tree.nodes.active = t; return x
def image(n, c, s): im = bpy.data.images.new(n, s, s, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = c; return im
nm, idim, ao = image('n', (.5, .5, 1, 1), N * 2), image('i', (0, 0, 0, 1), N * 2), image('a', (1, 1, 1, 1), N); tn, ti = tex(nm), tex(idim); B = sc.render.bake; B.use_selected_to_active = True; B.margin = 6; B.use_clear = False; EM = []
for i, k in enumerate(MATS): x = bpy.data.materials.new(k); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((i + 1) * 8 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); EM.append(x)
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
for g in sorted(set(grp[mine])):
    if 'ao' in sys.argv: break
    k = h['g'].astype(str) == g; assert k.any(), g; H = mesh('high', h['v'], h['f'][k]); [H.data.materials.append(x) for x in EM]; H.data.polygons.foreach_set('material_index', np.array([MATS.index(x) for x in h['m'][k].astype(str)], 'i4')); q = mine & (grp == g); o = mesh('low', m['V'], m['F'][q], m['UV'][q], m['N'][q]); o.data.materials.append(tn); e = EXT.get(g, .006); B.cage_extrusion = e; B.max_ray_distance = 2.4 * e; select(H, o); sc.cycles.samples = 4; bpy.ops.object.bake(type='NORMAL'); o.data.materials[0] = ti; sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT'); bpy.data.objects.remove(o); bpy.data.objects.remove(H); print('done', g, flush=True)
for im, n in ((nm, 'normal'), (idim, 'id')) if 'ao' not in sys.argv else (): im.filepath_raw = str(WD / f'{which}_{n}.png'); im.file_format = 'PNG'; im.save()
low = mesh('low', m['V'], m['F'][mine], m['UV'][mine], m['N'][mine]); low.data.materials.append(tex(ao)); loose = np.isin(fam, ['Greave', 'Greave stud', 'Cuff', 'Cuff stud', 'Shin bone', 'Bicep bone']) if which == 'Skin' else np.zeros(len(mine), bool)      # plates stand off the limb and move against it at knee and wrist: their shadow would stay behind on the skin
rest = ~mine & ~loose & (m['atlas'] != 'Club') if which != 'Club' else np.zeros(len(mine), bool)
if rest.any(): mesh('rest', m['V'], m['F'][rest])
sc.world.light_settings.distance = .09; sc.cycles.samples = 96; B.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(WD / f'{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which)
