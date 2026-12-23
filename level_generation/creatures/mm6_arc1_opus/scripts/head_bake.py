"""head_bake.py: colour (painted 100k source) and tangent normals (fine source) of the Meshy head onto face and hair of the new mesh, each only from its own kind -> work/hb_col.png (4K, alpha 0 = nothing met), work/Head_normal.png."""
import bpy, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q = np.load(P / 'work/geo_Head.npz'); g = np.load(P / 'work/rig_split.npz'); s = np.load(P / 'work/head_hi.npz'); fam = q['fam'].astype(str); inn = q['inner'].astype(bool)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.world = bpy.data.worlds.new('w'); B = sc.render.bake; B.use_selected_to_active = True; B.use_clear = False; B.margin = 0
def mesh(n, v, f, uv=None, nor=None):
    me = bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(f), 3, 'i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(f))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    if nor is not None: me.normals_split_custom_set(nor.reshape(-1, 3).tolist())
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.hide_render = True; return o
def img(n, size, col, data): im = bpy.data.images.new(n, size, size, alpha=True); im.generated_color = col; im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
def target(im): m = bpy.data.materials.new('t'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; return m
em = bpy.data.materials.new('src'); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(P / 'meshy/arc1_head_multi_v1/texture_urls_0_base_color.png')); e = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], ou.inputs[0])
col, nm = img('col', 4096, (0, 0, 0, 0), False), img('nm', 2048, (.5, .5, 1, 1), True)
for fm, src, cage, dist in (('Face', 'skin', .005, .012), ('Hair', 'hair', .016, .036)):
    k = (fam == fm) & ~inn; u, j = np.unique(q['f'][k], return_inverse=True); low = mesh('low' + fm, g['v'][u], j.reshape(-1, 3), q['uv'][k], q['n'][k]); low.hide_render = False; mt = target(col); low.data.materials.append(mt); B.cage_extrusion = cage; B.max_ray_distance = dist
    for kind, o in (('EMIT', mesh('a' + src, s['av_' + src], s['af_' + src], s['auv_' + src])), ('NORMAL', mesh('h' + src, s['v_' + src], s['f_' + src]))):
        if kind == 'EMIT': o.data.materials.append(em)
        else: low.data.materials[0] = target(nm)
        bpy.ops.object.select_all(action='DESELECT'); o.hide_render = False; o.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low; sc.cycles.samples = 4 if kind == 'EMIT' else 9; bpy.ops.object.bake(type=kind); bpy.data.objects.remove(o); print('BAKED', fm, kind, flush=True)
    bpy.data.objects.remove(low)
for im, n in ((col, 'hb_col.png'), (nm, 'Head_normal.png')): im.filepath_raw = str(P / 'work' / n); im.file_format = 'PNG'; im.save()
