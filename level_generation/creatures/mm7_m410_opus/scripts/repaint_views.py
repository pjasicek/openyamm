"""Paint, step 1 (Blender): the frozen mesh in the sets of sets.py, four straight views each, for the picture model to paint over. repaint_views.py [set ...] -> work/repaint/<set>_<view>.png.
Colours only tell the materials apart (work/<set>_flat.png, matcol.py). Linings and faces turned away are left out (the game draws front faces only)."""
import bpy, math, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import sets
O = P / 'work/repaint'; O.mkdir(exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; geo = {w: dict(np.load(P / f'work/frozen/geo_{w}.npz')) for w in ('Body', 'Head', 'Dagger') if (P / f'work/frozen/geo_{w}.npz').exists()}
METAL = ('dagger', 'gear')
def whole(d, off, zlo):
    """the detailed head, whole (the game mesh lacks what hat and mask cover: a picture model would invent a face there)"""
    if 'Skin' not in bpy.data.meshes:
        with bpy.data.libraries.load(str(P / 'work/frozen/high.blend')) as (a, b): b.objects = ['Skin']
        me = b.objects[0].data; me.name = 'Skin'; M = b.objects[0].matrix_world.copy(); me.transform(M); m = bpy.data.materials.new('whole'); m.use_nodes = True; m.use_backface_culling = True; t = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); t.inputs['Base Color'].default_value = (.50, .33, .26, 1); t.inputs['Roughness'].default_value = .85; me.materials.clear(); me.materials.append(m); me.use_fake_user = True
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < zlo], context='VERTS'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('whole', bpy.data.meshes['Skin']); o.location = Vector(off); sc.collection.objects.link(o); return o
def make(name, keep, which, d, off):
    q = geo[which]; lab = sets.labels(q); k = np.isin(lab, keep) & ~q['inner']; t = q['v'][q['f']]; k &= np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ d > 0; u, inv = np.unique(q['f'][k], return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata((q['v'][u] + off).tolist(), [], inv.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * int(k.sum())); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'][k].ravel()); me.normals_split_custom_set(q['n'][k].reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    im = bpy.data.images.load(str(P / f'work/{which}_normal.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; fl = bpy.data.images.load(str(P / f'work/{which}_flat.png'), check_existing=True)
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); y = t.nodes.new('ShaderNodeTexImage'); y.image = fl; t.links.new(y.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6 if name in METAL else .85; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal'])
    out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); ms = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], ms.inputs[0]); t.links.new(b.outputs[0], ms.inputs[1]); t.links.new(tr.outputs[0], ms.inputs[2]); t.links.new(ms.outputs[0], out.inputs[0]); me.materials.append(m); return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .95; wt = w.node_tree; b2 = wt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (.045, .075, .16, 1); lp_ = wt.nodes.new('ShaderNodeLightPath'); mx_ = wt.nodes.new('ShaderNodeMixShader'); wo = next(n for n in wt.nodes if n.type == 'OUTPUT_WORLD'); wt.links.new(lp_.outputs['Is Camera Ray'], mx_.inputs[0]); wt.links.new(bg.outputs[0], mx_.inputs[1]); wt.links.new(b2.outputs[0], mx_.inputs[2]); wt.links.new(mx_.outputs[0], wo.inputs[0]); sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.7; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
for name in (sys.argv[sys.argv.index('--') + 1:] or list(sets.SETS)):
    S = sets.SETS[name]; L, size = sets.layout(name, geo[S['which']]); cam.data.ortho_scale = size
    for view, A in L.items():
        d, r, u = A['d'], A['r'], A['u']; os_ = [make(name, it, S['which'], d, -A['c'][i] + r * A['o'][i][0] + u * A['o'][i][1]) for i, it in enumerate(S['items'])]
        if name == 'face': q_ = geo['Head']; k_ = np.isin(sets.labels(q_), ['Skin']); os_.append(whole(d, -A['c'][0] + r * A['o'][0][0] + u * A['o'][0][1], q_['v'][q_['f'][k_]][:, :, 2].min() + .004))
        cam.matrix_world = Matrix((( r[0], u[0], d[0], d[0] * 6), (r[1], u[1], d[1], d[1] * 6), (r[2], u[2], d[2], d[2] * 6), (0, 0, 0, 1))); sun.rotation_euler = (-Vector(d - r * .7 + u * 1.0)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{name}_{view}.png'); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in os_]
    print('SET', name, 'size', round(size, 3), 'px per mm', round(1.254 / size, 2))
