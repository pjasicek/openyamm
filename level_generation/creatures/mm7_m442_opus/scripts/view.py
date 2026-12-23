"""Painted pictures outside the game (Cycles): view.py <out.png> <clip:frame or rest> <look or -> <lod 0|2|3> az/el/joint/size[;...] [res]. joint = a joint name or z height; pictures side by side."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent)); from geo import P, G, NAMES, load, corner_normals
a = sys.argv[sys.argv.index('--') + 1:]; out, pose, look, lod, cams = a[:5]; res = int(a[5]) if len(a) > 5 else 600; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = P / 'work/maps'; c = np.load(P / 'work/clips.npz'); B, BR = G['pos'], G['R']; J = len(NAMES); sw = NAMES.index('Sword')
if pose == 'rest': A, t, Rj, pj = np.tile(np.eye(3), (J, 1, 1)), np.zeros((J, 3)), BR, B
else: cl, f = pose.split(':'); f = int(f); Rj, pj = c[cl + '|R'][f], c[cl + '|p'][f]; A = Rj @ BR.transpose(0, 2, 1); t = pj - np.einsum('jab,jb->ja', A, B)
def add(name, v, f, uv, n, w, stem, base=None):
    x = np.einsum('vj,jab,vb->va', w, A, v, optimize=True) + w @ t if w is not None else v @ Rj[sw].T + pj[sw]; mn = np.einsum('vj,jab->vab', w, A, optimize=True) if w is not None else None; nn = np.einsum('fkab,fkb->fka', mn[f], n) if w is not None else n @ Rj[sw].T; me = bpy.data.meshes.new(name); me.from_pydata(x.tolist(), [], f.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.normals_split_custom_set((nn / np.linalg.norm(nn, axis=2)[..., None]).reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = next(z for z in N if z.type == 'BSDF_PRINCIPLED'); o_ = next(z for z in N if z.type == 'OUTPUT_MATERIAL')
    def im(f_, nc=False):
        q = N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(str(M / f_), check_existing=True)
        if nc: q.image.colorspace_settings.name = 'Non-Color'
        return q
    L.new(im(base or f'{stem}_basecolor.png').outputs['Color'], b.inputs['Base Color']); s = N.new('ShaderNodeSeparateColor'); L.new(im(f'{stem}_orm.png', True).outputs['Color'], s.inputs[0]); L.new(s.outputs['Green'], b.inputs['Roughness']); q = N.new('ShaderNodeNormalMap'); L.new(im(f'{stem}_normal.png', True).outputs['Color'], q.inputs['Color']); L.new(q.outputs[0], b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .2
    if 'emit' in a[6:]: e_ = N.new('ShaderNodeEmission'); L.new(b.inputs['Base Color'].links[0].from_socket, e_.inputs[0]); b = e_
    if 'flatn' in a[6:]: [L.remove(l) for l in list(b.inputs['Normal'].links)]
    g = N.new('ShaderNodeNewGeometry'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs['Surface']); me.materials.append(m)
V, W = G['v'].astype(float), G['w'].astype(float); W /= W.sum(1)[:, None]; S = load('Sickle')
if lod == '0':
    for w_, stem in (('Body', 'm442'), ('Head', 'm442_head')): q = load(w_); add(w_, V, q['f'], q['uv'], q['n'], W, stem, f'tier_m442_{look}.png' if look != '-' and w_ == 'Body' else None)
else: q = np.load(P / f'work/lod/far{lod}.npz'); add('Far', q['v'], q['f'], np.load(P / f'work/lod/uv{lod}.npz')['uv'], np.load(P / f'work/lod/n{lod}.npy'), q['w'], f'm442_lod{lod}', f'tierlod{lod}_m442_{look}.png' if look != '-' else None)
if (M / 'm442_sickle_basecolor.png').exists(): add('Sickle', S['v'], S['f'], S['uv'], S['n'], None, 'm442_sickle')
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.32, .36, .42, 1); bg.inputs[1].default_value = 1.; sc.view_settings.view_transform = 'Standard'
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 2.6; sun.data.angle = .1; sun.data.color = (1, .95, .87); sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; sc.render.resolution_x = sc.render.resolution_y = res; sc.render.resolution_percentage = 100; row = []
for k, s in enumerate(cams.split(';')):
    az, el, j, size = s.split('/'); z, e = math.radians(float(az)), math.radians(float(el)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector(pj[NAMES.index(j)]) if j in NAMES else Vector((pj[0][0], pj[0][1], float(j))); cam.location = at + d * 5; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = float(size); l = Vector((math.sin(z + .7) * .8, -math.cos(z + .7) * .8, .9)); sun.rotation_euler = l.to_track_quat('Z', 'Y').to_euler(); tmp = str(P / f'work/tmp/view_{Path(out).stem}.png'); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp, check_existing=False); x = np.empty(res * res * 4, 'f4'); im.pixels.foreach_get(x); row.append(x.reshape(res, res, 4)); bpy.data.images.remove(im)
x = np.concatenate(row, 1); im = bpy.data.images.new('o', x.shape[1], x.shape[0]); im.pixels.foreach_set(x.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('VIEW', out)
