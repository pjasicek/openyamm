"""Detailed mesh (work/claude/sculpt.npz) onto the frozen UVs, piece by piece, so that neighbours do not catch each other: blender -b -P bake.py -- <Head|Body|Bow> <i/n>.
Normals and hollows (cav) at twice the final size; shard 0 also the occlusion of the whole figure in the standing pose. work/uv2/bake/<set>_<kind>_<i>.png, joined by bake_join.py"""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts/paint')); import geo
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; sh, ns = map(int, a[1].split('/')); g = geo.load(which); S = 2 * geo.SIZE[which]; O = geo.U / 'bake'; O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; D = np.load(P / 'work/claude/sculpt.npz'); hv = D['v'].astype(float) * [.001, -.001, .001]; hf = D['f'][:, ::-1]; hp = D['names'].astype(str)[D['part']]
im = {k: bpy.data.images.new(k, S, S, float_buffer=False, is_data=True) for k in ('normal', 'cav', 'ao')}; im['normal'].generated_color = (.5, .5, 1, 1); im['cav'].generated_color = (1, 1, 1, 1)
mat = bpy.data.materials.new('bake'); mat.use_nodes = True; nd = mat.node_tree.nodes.new('ShaderNodeTexImage'); mat.node_tree.nodes.active = nd
hm = bpy.data.materials.new('high'); hm.use_nodes = True; t = hm.node_tree; q = t.nodes.new('ShaderNodeAmbientOcclusion'); q.only_local = True; q.samples = 8; e = t.nodes.new('ShaderNodeEmission'); t.links.new(q.outputs['AO'], e.inputs[0]); hout = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
def make(n, v, f, m, nor=None, uv=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(n); me.vertices.add(len(u)); me.vertices.foreach_set('co', v[u].ravel()); me.loops.add(i.size); me.loops.foreach_set('vertex_index', i.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype='i4') * 3); me.update(calc_edges=True); assert not me.validate(), n; me.shade_smooth(); me.materials.append(m)
    if uv is not None: me.uv_layers.new(name='UV').data.foreach_set('uv', (uv * [1, -1] + [0, 1]).ravel()); me.normals_split_custom_set(nor.reshape(-1, 3).tolist())
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
CAGE = {'Bark': (.030, .075), 'Beard': (.020, .050), 'HairCap': (.016, .038), 'Plait': (.014, .034), 'Tail': (.010, .024), 'Scales': (.010, .024), 'Apron': (.010, .024), 'Mantle': (.010, .024), 'Sleeve': (.010, .024), 'MailCuff': (.014, .034), 'BootR': (.014, .034), 'BootL': (.014, .034), 'Skin': (.008, .018), 'PalmR': (.004, .010), 'PalmL': (.004, .010), 'MoustacheL': (.010, .024), 'MoustacheR': (.010, .024), 'Strand': (.004, .010), 'Tip': (.004, .010), 'Eye': (.002, .005), 'Iris': (.002, .005), 'Pupil': (.002, .005), 'LiningR': (.006, .012), 'LiningL': (.006, .012), 'Stock': (.006, .014)}
HOLLOW = {'hair': .012, 'mail': .006, 'hide': .016}
for n in sorted(set(g['part']))[sh::ns]:
    k = g['part'] == n; src = make('hi', hv, hf[hp == n], hm); o = make('lo', g['v'], g['f'][k], mat, g['n'][k], g['uv'][k]); q.inputs['Distance'].default_value = HOLLOW.get(str(g['mat'][k][0]), .015); cage, ray = CAGE.get(n, (.006, .014)); bpy.ops.object.select_all(action='DESELECT'); src.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
    for kind, typ, spp, out in (('normal', 'NORMAL', 8, bs), ('cav', 'EMIT', 12, e)):
        nd.image = im[kind]; sc.cycles.samples = spp; t.links.new(out.outputs[0], hout.inputs[0]); bpy.ops.object.bake(type=typ, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=ray, margin=6, use_clear=False)
    [bpy.data.objects.remove(x) for x in (src, o)]
if sh == 0:
    o = make('all', g['stand'], g['f'], mat, g['n'], g['uv'])
    if which != 'Bow': x = geo.load('Body' if which == 'Head' else 'Head'); make('other', x['stand'], x['f'], hm)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; nd.image = im['ao']; sc.cycles.samples = 64; bpy.ops.object.bake(type='AO', margin=6, use_clear=True)
for k, i in im.items():
    if k != 'ao' or sh == 0: i.filepath_raw = str(O / f'{which}_{k}_{sh}.png'); i.file_format = 'PNG'; i.save()
print('BAKED', which, f'{sh}/{ns}')
