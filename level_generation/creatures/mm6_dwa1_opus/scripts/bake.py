"""Detailed model onto the frozen UVs, part by part (neighbours would catch each other): blender -b work/high.blend -P bake.py -- <Head|Body> [i/n: only every n-th part].
Normals in the tangent space of the exported normals (rig.npz cn), material number (id = 10 x (index + 1) of the list in <set>_id.json), hollows of the detailed part (cav), all at twice the final size; shard 0 also the AO of
the whole game figure. Writes work/uv/bake/<set>_<kind>_<i>.png; bake_join.py puts the shards together. Needs no scipy."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import geo
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; sh, ns = map(int, a[1].split('/')) if len(a) > 1 else (0, 1); g = geo.load(which); S = 2048 if which == 'Head' else 4096; O = P / 'work/uv/bake'; O.mkdir(exist_ok=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; hi = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; [setattr(o, 'hide_render', True) for o in hi.values()]
MATS = ['skin', 'hair', 'leather', 'gold', 'steel', 'boot', 'cuff', 'lace', 'sole', 'cloth', 'trimL', 'trimD', 'hose', 'eye', 'iris', 'pupil']; (O / f'{which}_id.json').write_text(json.dumps(MATS)); assert {m.name.split('.')[0] for o in hi.values() for m in o.data.materials} <= set(MATS)
im = {k: bpy.data.images.new(k, S, S, float_buffer=False, is_data=True) for k in ('normal', 'id', 'cav', 'ao')}; im['normal'].generated_color = (.5, .5, 1, 1); im['id'].generated_color = (0, 0, 0, 1); im['cav'].generated_color = (1, 1, 1, 1); mat = bpy.data.materials.new('bake'); mat.use_nodes = True; nd = mat.node_tree.nodes.new('ShaderNodeTexImage'); mat.node_tree.nodes.active = nd
def low(name, m):
    f = g['f'][m]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); assert len(me.polygons) == len(f); l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', (g['uv'][m] * [1, -1] + [0, 1]).reshape(-1)); me.shade_smooth(); me.normals_split_custom_set(g['n'][m].reshape(-1, 3).tolist()); me.materials.append(mat); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
for m in bpy.data.materials:                               # id: a flat light; cav: hollows from ambient occlusion of the detailed part alone
    if m is mat: continue
    m.use_nodes = True; t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); e = t.nodes.new('ShaderNodeEmission'); e.name = 'ID'; v = 10 * (MATS.index(m.name.split('.')[0]) + 1) / 255; e.inputs[0].default_value = (v, v, v, 1); q = t.nodes.new('ShaderNodeAmbientOcclusion'); q.only_local = True; q.samples = 8; q.inputs['Distance'].default_value = .020; e2 = t.nodes.new('ShaderNodeEmission'); e2.name = 'CAV'; t.links.new(q.outputs['AO'], e2.inputs[0])
def emit(kind):
    for m in bpy.data.materials:
        if m is not mat and m.use_nodes: t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); t.links.new(t.nodes[kind].outputs[0], out.inputs[0])
SRC = {'CollarStud': ('Collar_studs',), 'BandStud': ('Band_rivets',), 'Tunic': ('Tunic', 'Lacing')}; SRC |= {f'Boot.{s}': (f'Boot.{s}', f'BootLaces.{s}') for s in 'LR'}; FAR = {'Beard': (.016, .040), 'Hair': (.014, .035), 'HairCap': (.012, .030), 'Skirt': (.012, .026), 'Tunic': (.014, .030), 'Skin': (.006, .014), 'Hand': (.004, .009)}
for n in sorted(set(g['part']))[sh::ns]:
    src = [hi[k] for k in SRC.get(n, (n,))]; o = low('low_' + n, g['part'] == n); cage, ray = FAR.get(n.split('.')[0], (.007, .016)); bpy.ops.object.select_all(action='DESELECT'); [setattr(x, 'hide_render', False) for x in src]; [x.select_set(True) for x in src]; o.select_set(True); bpy.context.view_layer.objects.active = o
    for kind, typ, spp in (('normal', 'NORMAL', 8), ('ID', 'EMIT', 1), ('CAV', 'EMIT', 12)):
        nd.image = im[kind.lower()]; sc.cycles.samples = spp
        if typ == 'EMIT': emit(kind)
        bpy.ops.object.bake(type=typ, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=ray, margin=0 if kind == 'ID' else 6, use_clear=False)
    [setattr(x, 'hide_render', True) for x in src]; bpy.data.objects.remove(o)
if sh == 0: o = low('low_all', np.ones(len(g['f']), bool)); other = 'Body' if which == 'Head' else 'Head'; g = geo.load(other); low('other', np.ones(len(g['f']), bool)); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; nd.image = im['ao']; sc.cycles.samples = 48; bpy.ops.object.bake(type='AO', margin=6, use_clear=True)
for k, i in im.items():
    if k != 'ao' or sh == 0: i.filepath_raw = str(O / f'{which}_{k}_{sh}.png'); i.file_format = 'PNG'; i.save()
print('BAKED', which, f'{sh}/{ns}')
