"""Textured review render of LOD0 from the frozen geometry, clips and work/maps: view.py <out.png> <tier a|b|c|w> <px> <columns> spec ... ; spec = clip:seconds:azimuth:elevation:x,y,z:size[:nosword] (metres;
x,y,z may be a joint name). Back faces are not drawn, as in the game."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out, tier, S, n = a[0], a[1], int(a[2]), int(a[3]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = P / 'work/maps'
g = np.load(P / 'work/frozen/rig.npz'); c = np.load(P / 'work/frozen/clips.npz'); names = [str(x) for x in g['names']]; IB = g['R'].transpose(0, 2, 1); ob = []
def tex(nt, f, colour):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; return t.outputs[0]
for which, stem in (('Body', 'm226'), ('Head', 'm226_head'), ('Sword', 'm226_sword')):
    q = np.load(P / f'work/geo_{which}.npz'); f = q['f']; me = bpy.data.meshes.new(which); idx = f.ravel(); me.from_pydata(np.zeros((len(idx), 3)).tolist(), [], np.arange(len(idx)).reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', q['uv'].ravel()); o = bpy.data.objects.new(which, me); sc.collection.objects.link(o)
    col = M / f'tier_{stem}_m226_{tier}.png'; col = col if col.exists() else M / f'{stem}_basecolor.png'; m = bpy.data.materials.new(which); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); nt.links.new(tex(nt, col, True), b.inputs['Base Color']); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(nt, M / f'{stem}_orm.png', False), s.inputs[0]); nt.links.new(s.outputs['Green'], b.inputs['Roughness']); nt.links.new(s.outputs['Red'], b.inputs['Specular IOR Level'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(nt, M / f'{stem}_normal.png', False), nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal']); o_ = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ge = nt.nodes.new('ShaderNodeNewGeometry'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ge.outputs['Backfacing'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); me.materials.append(m)
    if which == 'Sword': v0 = np.c_[q['v'][:, 0], q['v'][:, 2], -q['v'][:, 1]][idx]; n0 = q['n'].reshape(-1, 3); n0 = np.c_[n0[:, 0], n0[:, 2], -n0[:, 1]]; W = None
    else: v0, n0, W = q['v'][idx], q['n'].reshape(-1, 3), g['w'][q['ri'].ravel()]
    ob.append((o, v0, n0, W))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.50, .56, .64, 1); bg.inputs[1].default_value = .7; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3.0; sun.data.angle = .1; sun.data.color = (1, .95, .88); sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; sc.render.resolution_x = sc.render.resolution_y = S; ims = []
for spec in a[4:]:
    x = spec.split(':'); clip, t, az, el, at, size = x[:6]; f = min(round(float(t) * 30), len(c[clip + '|R']) - 1); R, p = c[clip + '|R'][f], c[clip + '|p'][f]; A = np.einsum('jab,jbc->jac', R, IB); B = p - np.einsum('jab,jb->ja', A, g['pos']); sw = names.index('Sword')
    for o, v0, n0, W in ob:
        if W is None: v, nn = v0 @ R[sw].T + p[sw], n0 @ R[sw].T
        else: v = np.einsum('vj,jab,vb->va', W, A, v0) + W @ B; nn = np.einsum('vj,jab,vb->va', W, A, n0)
        o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); o.data.normals_split_custom_set((nn / np.linalg.norm(nn, axis=1)[:, None]).tolist()); o.hide_render = W is None and 'nosword' in x
    at = p[names.index(at)] if at in names else np.array([float(k) for k in at.split(',')]); e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); cam.location = Vector(at) + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size)
    sd = Vector((math.sin(z - .7), -math.cos(z - .7), 1.1)); sun.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.tmp.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath, check_existing=False); y = np.empty(S * S * 4, 'f4'); im.pixels.foreach_get(y); ims.append(y.reshape(S, S, 4)); bpy.data.images.remove(im)
rows = [np.concatenate((ims[i:i + n] + [np.zeros((S, S, 4), 'f4') + .1] * n)[:n], 1) for i in range(0, len(ims), n)]; A = np.concatenate(rows[::-1], 0); im = bpy.data.images.new('o', A.shape[1], A.shape[0]); A[..., 3] = 1; im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); Path(out + '.tmp.png').unlink(); print('VIEW', out)
