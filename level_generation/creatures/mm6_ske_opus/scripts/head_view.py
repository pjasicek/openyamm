"""head_view.py (Blender): <out.png> <px> <size m> <views az:el,...> <file.npz[:colour.png[:normal.png[:glow.png]]]> ... : one row per model (npz with v, f, uv per corner or none; optional part colours), same light, back faces cut as in the game"""
import bpy, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, px, size = a[0], int(a[1]), float(a[2]); views = [tuple(float(x) for x in q.split(':')) for q in a[3].split(',')]; rows = []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.36, .39, .45, 1); bg.inputs[1].default_value = .75
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .08; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = px
for spec in a[4:]:
    q = spec.split(':'); z = np.load(q[0]); v, f = z['v'], z['f']; me = bpy.data.meshes.new('m'); me.from_pydata(v.tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if 'n' in z.files: me.normals_split_custom_set(z['n'].reshape(-1, 3).tolist())
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .6; b.inputs['Specular IOR Level'].default_value = .3; b.inputs['Base Color'].default_value = (.62, .55, .42, 1)
    if 'uv' in z.files: me.uv_layers.new(name='u').data.foreach_set('uv', z['uv'].reshape(-1, 2).astype('f4').ravel())
    if len(q) > 1 and q[1]: i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(q[1]); t.links.new(i.outputs[0], b.inputs['Base Color'])
    if len(q) > 2 and q[2]: i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(q[2]); i.image.colorspace_settings.name = 'Non-Color'; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(i.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal'])
    if len(q) > 3 and q[3]: i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(q[3]); mu = t.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = (3, .05, .02); t.links.new(i.outputs[0], mu.inputs[0]); t.links.new(mu.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); ge = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(ge.outputs['Backfacing'], mx.inputs[0]); t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
    me.materials.append(m); ob = bpy.data.objects.new('o', me); sc.collection.objects.link(ob); c = Vector((v.min(0) + v.max(0)) / 2) if 'at' not in z.files else Vector(z['at']); s = size * (float(z['scale']) if 'scale' in z.files else 1); row = []
    for az, el in views:
        e, y = math.radians(el), math.radians(az); d = Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e))); cam.location = c + d * 5 * max(s, 1); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = s
        r_ = d.cross(Vector((0, 0, 1))); sun.rotation_euler = (-(d * .6 + Vector((0, 0, .75)) + r_ * .45)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(out + '.tmp.png'); A = np.empty(px * px * 4, 'f4'); im.pixels.foreach_get(A); bpy.data.images.remove(im); row.append(A.reshape(px, px, 4))
    rows.append(np.concatenate(row, 1)); bpy.data.objects.remove(ob)
A = np.concatenate(rows[::-1], 0); A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('VIEW', out)
