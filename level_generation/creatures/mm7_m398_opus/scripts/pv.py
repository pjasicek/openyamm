"""pv.py: fast textured sheets straight from work/rig.npz, work/clips.npz and work/maps (no export). pv.py <out.png> <columns> <px> spec ... ; spec = clip:frames:az/el/target/size ; frames = 3,5,8 or 0-23 or 0-40/2 ;
target = x,y,z or @joint ; view "eye" = the victim's eyes (1.60 m high, 1.29 m ahead). Several specs follow one another in the sheet. Front faces only, as the game draws. MAPS, CLIPS, RIG in the environment choose other files; HIDE=<part prefixes>; FLOOR=1 a floor."""
import bpy, math, os, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out, cols, px, specs = a[0], int(a[1]), int(a[2]), a[3:]; E = os.environ.get; MP = P / E('MAPS', 'work/maps'); g = dict(np.load(P / E('RIG', 'work/rig.npz'))); C = np.load(P / E('CLIPS', 'work/clips.npz')); FZ = P / 'work/frozen'
N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; BR, Bp, V, W = g['R'], g['pos'], g['v'], g['w']; PN = np.array([str(x) for x in g['parts']]); HIDE = tuple(x for x in E('HIDE', '').split(',') if x)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_cavity = False; sh.show_specular_highlight = bool(E('SPEC')); S.view_settings.exposure = float(E('EXP', .7)); sh.show_backface_culling = True; S.display.render_aa = '8'; S.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); S.world = w; w.color = (.33, .38, .46)
OB = []
def mesh(name, v, f, uv, n, im):
    u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(v[u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel()); o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(MP / im)); m.node_tree.nodes.active = t; m.use_backface_culling = True; me.materials.append(m); return o, u
for which, im in (('Body', 'm398_basecolor.png'), ('Head', 'm398_head_basecolor.png')):
    q = np.load(FZ / f'geo_{which}.npz'); k = ~np.array([x.startswith(HIDE) for x in PN[q['part']]]) if HIDE else np.ones(len(q['f']), bool); o, u = mesh(which, V, q['f'][k], q['uv'][k], q['n'][k], im); OB.append((o, u, None))
if which:
    q = np.load(FZ / 'geo_Sword.npz'); J3 = lambda v: np.c_[v[:, 0], v[:, 2], -v[:, 1]]; o, u = mesh('Sword', q['v'], q['f'], q['uv'], q['n'], 'm398_sword_basecolor.png'); OB.append((o, J3(q['v'])[u], ix['Sword']))
    q = np.load(FZ / 'geo_Arrows.npz'); pn = np.array([str(x) for x in np.load(FZ / 'props_Arrows.npz')['parts']])[q['part']]
    for j, pre, dx in (('Arrows', 'High.', 0), ('ArrowsFlank', 'Flank.', 1.)): k = np.array([x.startswith(pre) for x in pn]); o, u = mesh(j, q['v'], q['f'][k], q['uv'][k], q['n'][k], 'm398_arrows_basecolor.png'); OB.append((o, J3(q['v'] - [dx, 0, 0])[u], ix[j]))
if E('FLOOR'): bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -.001)); m = bpy.data.materials.new('fl'); im = bpy.data.images.new('fl', 8, 8); im.generated_color = (.16, .18, .21, 1); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; bpy.context.object.data.materials.append(m)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_start = .02; S.render.resolution_x = S.render.resolution_y = px; tmp = out + '.tmp.png'; cells = []
def pose(clip, f):
    R, p = C[clip + '|R'][f], C[clip + '|p'][f]; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t
    for o, u, j in OB: o.data.vertices.foreach_set('co', (X[u] if j is None else u @ R[j].T + p[j]).ravel().astype('f4')); o.data.update()
    return p
for s in specs:
    clip, fr, vw = s.split(':'); n = len(C[clip + '|R']); F = []
    for x in fr.split(','): b, _, st = x.partition('/'); lo, _, hi = b.partition('-'); F += list(range(int(lo), int(hi or lo) + 1, int(st or 1)))
    for f in F:
        if f >= n: continue
        p = pose(clip, f)
        if vw == 'eye': cam.data.type = 'PERSP'; cam.data.angle = math.radians(80); o = Vector((0, -1.29, 1.60)); d = Vector((0, 1, -.10)); cam.location = o; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        else:
            az, el, at, size = vw.split('/'); e, z = math.radians(float(el)), math.radians(float(az)); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); at = Vector(p[ix[at[1:]]]) if at[0] == '@' else Vector([float(x) for x in at.split(',')]); cam.data.type = 'ORTHO'; cam.location = at + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = float(size)
        S.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp, check_existing=False); x = np.empty(px * px * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); x = x.reshape(px, px, 4); x[:2] = .05; x[:, :2] = .05; cells.append(x)
rows = -(-len(cells) // cols); A = np.zeros((rows * px, cols * px, 4), 'f4')
for i, x in enumerate(cells): r, c = divmod(i, cols); A[(rows - 1 - r) * px:(rows - r) * px, c * px:(c + 1) * px] = x
A[..., 3] = 1; im = bpy.data.images.new('o', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); Path(tmp).unlink(); print('VIEW', out, len(cells))
