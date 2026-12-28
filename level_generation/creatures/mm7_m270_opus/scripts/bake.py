"""Step 3b (Blender): bake.py <Body|Head|Staff> [i/n | ao]: tangent normals from the detailed mesh, part by part (parts never catch each other), and AO with the whole figure as occluder, on the
frozen UVs. Writes work/<set>_normal[_i].png (2x size) and <set>_ao.png; bake_join.py puts shares together and cleans them."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; WD = P / 'work'; A_ = sys.argv[sys.argv.index('--') + 1:]; which = A_[0]; SH = A_[1] if len(A_) > 1 else ''; N = dict(Body=2048, Head=1024, Staff=1024)[which]; prop = which == 'Staff'
g = np.load(WD / 'frozen/rig.npz'); q = np.load(WD / f'frozen/geo_{which}.npz'); parts = [str(x) for x in q['parts']]; H = np.load(WD / 'frozen/high.npz'); hn = [str(x) for x in H['names']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
def high_part(n):
    k = n[:-2] + '.L' if n not in hn and n.endswith('.R') else n
    if k not in hn: return None
    m = k != n; v, f = H[k + '_v'] * ([-1, 1, 1] if m else [1, 1, 1]), H[k + '_f'][:, :3].astype(int); return mesh('h_' + n, v, f[:, ::-1] if m else f)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.world = bpy.data.worlds.new('w')
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
nm = image('n', (.5, .5, 1, 1), N * 2); sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; done = []; mat = material(nm)
EXT = dict(Skull=.007, Jaw=.006, Cheek=.006, Coif=.008, Dome=.010, Skirt=.012, Sleeve=.010, Plate=.010, Tier=.009, Wing=.009, Cuff=.006, Belt=.008, Knot=.008, Shoe=.007, Bone=.004, Blade=.005, Trim=.004, Hand=.0025, Neck=.004, Crown=.005, Pearl=.004, Teeth=.0025)
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
if SH not in ('ao', 'aoopen'):
    todo = sorted(set(q['part']), key=lambda x: -(q['part'] == x).sum()); i_, n_ = map(int, SH.split('/')) if SH else (0, 1)
    for i in todo[i_::n_]:
        n = parts[i]; k = (q['part'] == i) & ~q['lin']
        if not k.any(): continue
        h = high_part(n)
        if h is None: print('NO HIGH', n); continue
        o = mesh('low', q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(mat); e = EXT.get(n.split('.')[0], .005); sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e; select(h, o); bpy.ops.object.bake(type='NORMAL'); [bpy.data.objects.remove(x) for x in (h, o)]; done.append(n)
    nm.filepath_raw = str(WD / f'{which}_normal{"_%d" % i_ if SH else ""}.png'); nm.file_format = 'PNG'; nm.save(); print('BAKED', which, SH, len(done), 'parts'); sys.exit(0)
ao = image('ao', (1, 1, 1, 1), N); op = SH == 'aoopen'; k = ~q['lin'] if op else np.ones(len(q['f']), bool)          # aoopen: outer surfaces without the linings, which lie a hair outside some facets and leave black spots
low = mesh('low', q['v'], q['f'][k], q['uv'][k], q['n'][k]); low.data.materials.append(material(ao))
if not prop: fp = g['part'][g['f'][:, 0]]; LIN = ('Niche', 'CoifIn', 'BeltIn', 'WingIn', 'SleeveIn', 'CuffIn', 'SkirtIn', 'Core', 'Plug', 'Throat', 'NeckPad', 'Leg', 'Strap'); li = np.array([str(x).split('.')[0] in LIN for x in g['parts']]); mesh('rest', g['v'], g['f'][~np.isin(fp, q['part']) & ~(op & li[fp])])
sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(WD / f'{which}_{SH.replace("aoopen", "ao_open")}.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, 'ao')
