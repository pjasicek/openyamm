"""Step 5b: bake.py <Head|Body>: tangent normals from the detailed model, part by part and feather by feather (so neighbours never catch each other), AO with the whole figure
as occluder, on the frozen UVs. Writes work/<set>_normal.png and work/<set>_ao.png."""
import bpy, bmesh, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; which = sys.argv[sys.argv.index('--') + 1]; N = 2048 if which == 'Body' else 1024
bpy.ops.wm.open_mainfile(filepath=str(P / f'work/uv_{which}.blend')); sc = bpy.context.scene; low = bpy.data.objects[which]; low.name = '_game'      # the detailed head is called Head too
for x in list(bpy.data.objects):
    if x is not low: bpy.data.objects.remove(x)
g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]
with bpy.data.libraries.load(str(P / 'work/high.blend')) as (a, b): b.objects = [n for n in a.objects if not n.endswith('_lo') and n not in ('SkinPlain', 'HeadPlain', 'HeadGame')]
high = {o.name: o for o in b.objects if o and o.type == 'MESH'}
sys.path.insert(0, str(Path(__file__).parent)); from hip import slim; hs = high['Skin'].data; hs.vertices.foreach_set('co', slim([x.co[:] for x in hs.vertices]).ravel()); hs.update()
with bpy.data.libraries.load(str(P / 'work/rigged.blend')) as (a, b): b.objects = ['Lizardman']
whole = b.objects[0]
for o in list(high.values()) + [whole]: sc.collection.objects.link(o); o.hide_render = True
for m in low.modifiers[:]: low.modifiers.remove(m)
q_ = np.load(P / f'work/geo_{which}.npz'); me = bpy.data.meshes.new('game'); me.from_pydata(q_['v'].tolist(), [], q_['f'].tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q_['uv'].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(q_['f'])); me.normals_split_custom_set(q_['n'].reshape(-1, 3).tolist()); low.data = me      # parts split again (split_geo.py)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = sc.world or bpy.data.worlds.new('w')
def material(im):
    m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
def image(n, colour, size):
    im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.generated_color = colour; return im
S = N * 2; nm = image('n', (.5, .5, 1, 1), S); ao = image('ao', (1, 1, 1, 1), N); MN = material(nm); pv = q_['part']
sc.cycles.samples = 4; sc.render.bake.use_selected_to_active = True; sc.render.bake.margin = 5; sc.render.bake.use_clear = False; done = []
EXT = dict(Skin=.012, Head=.010, Tunic=.014, Skirt=.012, Scarf=.012, Bind=.007, Belt=.007, Apron=.006, FinSpine=.007, Fin=.0045, FinRib=.004)
def sub(o, keep):
    c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table(); keep = set(int(i) for i in keep); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS'); bm.to_mesh(c.data); bm.free(); c.hide_render = False; return c
def shot(src, o, e):
    o.data.materials.clear(); o.data.materials.append(MN); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); bpy.ops.object.select_all(action='DESELECT')
    for x in src: x.hide_render = False; x.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.cage_extrusion = e; sc.render.bake.max_ray_distance = 2.5 * e; bpy.ops.object.bake(type='NORMAL')
    for x in src: x.hide_render = True
def comps(me):
    p = np.arange(len(me.vertices)); e = np.array([x.vertices[:] for x in me.edges])
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for a, b in e: p[f(a)] = f(b)
    r = np.array([f(i) for i in range(len(p))]); return [np.flatnonzero(r == k) for k in np.unique(r)]
co = lambda me: np.array([v.co[:] for v in me.vertices])
for i in sorted(set(pv)):
    n = parts[i]; b, _, s = n.partition('.'); src = [high[n]] if n in high else [o for k, o in high.items() if k.partition('.')[0].rstrip('0123456789') == b and k.partition('.')[2] == s]
    if not src: 
        if not n.startswith('Plug'): raise SystemExit('NO HIGH ' + n)
        continue
    o = sub(low, np.flatnonzero(pv == i)); base = b.split('_')[0].rstrip('0123456789'); e = EXT.get(base, .005)
    if base in ('Gorget', 'Ruff', 'Fringe'):               # every feather alone
        hi = src[0]; fid = np.empty(len(hi.data.vertices), 'i4'); hi.data.attributes['fid'].data.foreach_get('value', fid); hv = co(hi.data); ids = np.unique(fid); cen = np.array([hv[fid == k].mean(0) for k in ids]); lv = co(o.data); C = comps(o.data); used = set()
        for c in sorted(C, key=lambda c: np.linalg.norm(cen - lv[c].mean(0), axis=1).min()):
            d = np.linalg.norm(cen - lv[c].mean(0), axis=1); d[[k for k in used]] = 9; k = int(d.argmin()); used.add(k); a, h = sub(o, c), sub(hi, np.flatnonzero(fid == ids[k])); shot([h], a, .0035); bpy.data.objects.remove(a); bpy.data.objects.remove(h)
        print(n, len(C), 'feathers of', len(ids))
    else: shot(src, o, e)
    bpy.data.objects.remove(o); done.append(n)
nm.filepath_raw = str(P / f'work/{which}_normal.png'); nm.file_format = 'PNG'; nm.save()
low.data.materials.clear(); low.data.materials.append(material(ao)); low.data.polygons.foreach_set('material_index', [0] * len(low.data.polygons)); whole.hide_render = False
bm = bmesh.new(); bm.from_mesh(whole.data); lay = bm.verts.layers.int['part']; own = set(pv.tolist()); bmesh.ops.delete(bm, geom=[x for x in bm.verts if x[lay] in own], context='VERTS'); bm.to_mesh(whole.data); bm.free()
sc.world.light_settings.distance = .06; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / f'work/{which}_ao.png'); ao.file_format = 'PNG'; ao.save(); print('BAKED', which, len(done), 'parts of', len(set(pv)))
