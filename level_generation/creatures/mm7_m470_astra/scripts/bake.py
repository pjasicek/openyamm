"""Claude round: normals from the detailed mesh, kind by kind (a ring never shades the suit), and occlusion with the whole figure. bake.py -- Body|Head"""
import sys, bpy
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]; W=P/'work/claude'; A=np.array
z=np.load(W/'frozen.npz'); verts,tri,labels,nbody=z['verts'],z['tri'],z['labels'],int(z['nbody'])
which=sys.argv[-1]
N=2048 if which=='Body' else 1024
q=dict(np.load(W/f'geo_{which}.npz'))
g=dict(v=verts[:,[0,2,1]]*[.001,-.001,.001], f=tri)
dense=dict(np.load(W/'detail_surface.npz')); hv=dense['v'].astype(float)[:,[0,2,1]]*[1,-1,1]; hf=dense['f']
family=lambda t: np.array([k[1:] if k[0] in 'RL' and k[1:2].isupper() else k for k in t])
low_=family(labels[tri[:,0]]); low_[:nbody]='Body'; lab=low_[q['fid']]
high=family(dense['kind']); high[np.isin(dense['kind'],['Leather','Skin'])]='Body'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w')
def mesh(name, v, f, uv=None, n=None):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    if n is not None: me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    return o
def material(im): m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size): im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
def number(k): x = bpy.data.materials.new(f'id{k}'); x.use_nodes = True; t = x.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = ((k + 1) * 6 / 255,) * 3 + (1,); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return x
def select(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
def save(im, n): im.filepath_raw = str(P / f'work/claude/{which}_{n}.png'); im.file_format = 'PNG'; im.save()
nm, idim, ao = image('n', (.5, .5, 1, 1), N * 2), image('id', (0, 0, 0, 1), N * 2), image('ao', (1, 1, 1, 1), N); sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; sc.cycles.samples=4
for name in np.unique(lab):
    k=lab==name
    h=mesh('high_'+name,hv,hf[high==name])
    o=mesh('low_'+name,q['v'],q['f'][k],q['uv'][k],q['n'][k])
    o.data.materials.append(material(nm))
    e=dict(Body=.008,Mane=.007,Cuff=.007,Bib=.005,Hem=.006,HeelHem=.006).get(name,.0035)
    assert (high==name).any(),name
    sc.render.bake.cage_extrusion=e
    sc.render.bake.max_ray_distance=2.5*e
    select(h,o)
    bpy.ops.object.bake(type='NORMAL')
    bpy.data.objects.remove(o)
    bpy.data.objects.remove(h)
    print('normal',which,name,k.sum(),flush=True)
save(nm,'normal')
low = mesh('low', q['v'], q['f'], q['uv'], q['n']); low.data.materials.append(material(ao)); which != 'Gear' and mesh('rest', g['v'], np.delete(g['f'], np.unique(q['fid']), 0))
sc.world.light_settings.distance = .08; sc.cycles.samples = 48; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); save(ao, 'ao'); print('BAKED', which, len(np.unique(lab)), 'parts')
