"""Step 3b: bake.py <Head|Body> [k/n | ao]: tangent normals and material numbers from the detailed model, part by part (so parts never catch each other), and AO with
the whole figure as occluder, on the frozen UVs of work/geo_<set>.npz. Writes work/<set>_normal.png (2x size), <set>_id.png and <set>_ao.png.
With a share k/n only every n-th group of parts is baked (files <set>_normal.k.png, joined by bake_join.py); "ao" bakes only the AO."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; share = A_[1] if len(A_) > 1 else ''; N = dict(Body=2048, Head=1024)[which]; g = np.load(P / 'work/rig.npz'); q = np.load(P / f'work/geo_{which}.npz'); parts = [str(x) for x in g['parts']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = list(a.objects)
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
for o in high.values(): sc.collection.objects.link(o); o.hide_render = True
SRC = {**{n: [n] for n in parts}, 'Tunic': ['Tunic', 'Sleeve.L', 'Sleeve.R'], 'ZHem': ['Skirt'], 'ZCap': ['Cap']}; SRC.update({f'Z{n}.{s}': [f'{n}.{s}'] for n in ('Banner', 'Sleeve') for s in 'LR'})
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm, ao = image('n', (.5, .5, 1, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.012, Tunic=.020, Skirt=.018, Hair=.018, Cap=.012, Collar=.010, Hand=.006, Banner=.012, ZBanner=.012, ZHem=.018, ZSleeve=.020, Band=.008, Crescent=.008, Knot=.010, Belt=.008, Rope_end=.008, Shoe=.010)
MATS = sorted({m.name for o in high.values() for m in o.data.materials if m}); idim = image('id', (0, 0, 0, 1), N * 2); (P / f'work/{which}_id.json').write_text(json.dumps(MATS)); KEEP = {}
def emit(o):                                               # the detailed part shows only the number of its material
    old = [m for m in o.data.materials]
    for i, m in enumerate(old):
        k = MATS.index(m.name) if m else 0
        if k not in KEEP: x = bpy.data.materials.new(f'{MATS[k]}_id'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 8 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); KEEP[k] = x
        o.data.materials[i] = KEEP[k]
    return old
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
GRP = {}
for i in sorted(set(q['part'].tolist())): b_ = parts[i].split('.')[0].rstrip('0123456789'); GRP.setdefault(b_ if b_ in ('Tassel', 'TasselCap', 'Nail') else parts[i], []).append(i)
GL = sorted(GRP.items(), key=lambda x: -np.isin(q['part'], x[1]).sum()); GL = [] if share == 'ao' else GL[int(share[0])::int(share[2])] if share else GL; tag = f'.{share[0]}' if share else ''
for n, ids in GL:
    hs = [high[x] for i in ids for x in SRC[parts[i]] if x in high]
    if not hs: print('NO HIGH', n); continue
    k = np.isin(q['part'], ids); o = mesh('low_' + n, q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); e = EXT.get(n.split('.')[0], .005); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e
    for h in hs: h.hide_render = False
    select(*hs, o); bpy.ops.object.bake(type='NORMAL'); old = [emit(h) for h in hs]; o.data.materials[0] = material(idim); sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT'); sc.cycles.samples = 4
    for h, ms in zip(hs, old):
        h.hide_render = True
        for j, m in enumerate(ms): h.data.materials[j] = m
    bpy.data.objects.remove(o); done.append(n); print('done', n, flush=True)
if share != 'ao': nm.filepath_raw = str(P / f'work/{which}_normal{tag}.png'); nm.file_format = 'PNG'; nm.save(); idim.filepath_raw = str(P / f'work/{which}_id{tag}.png'); idim.file_format = 'PNG'; idim.save()
if share and share != 'ao': print('BAKED', which, share, done); sys.exit(0)
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]; rest = mesh('rest', g['v'], g['f'][~np.isin(fp, q['part'])]); sc.world.light_settings.distance = .10; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low)
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(q['part'].tolist())))
