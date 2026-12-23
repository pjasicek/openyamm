"""cull_shot.py <out.png> <size m> <clip:frame:az:el:joint> ...: orthographic close-ups with back faces culled on a magenta ground (where magenta shows inside the figure one looks through it)."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; N = [str(x) for x in g['names']]; mats = [str(x) for x in g['mats']]; exec((P / 'scripts/helpers.py').read_text().split("COL = ")[1].join(["COL = ", ""]).split("def mat(n)")[0]); S = float(a[1]); V, W = g['v'], g['w']; k = 0; M = []
for m in mats: b = bpy.data.materials.new(m); b.diffuse_color = (*COL[m], 1); M.append(b)
for s in a[2:]:
    cl, f, az, el, jn = s.split(':'); f = int(f); R, p = c[cl + '|R'][f], c[cl + '|p'][f]; A = R @ g['R'].transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, g['pos'])); z, e = map(math.radians, (float(az), float(el))); d = Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e))); off = Vector((k * 40., 0, 0)); me = bpy.data.meshes.new('b'); me.from_pydata((X + np.array(off)).tolist(), [], g['f'].tolist())
    for m in M: me.materials.append(m)
    me.polygons.foreach_set('material_index', g['mat'].astype(int)); sc.collection.objects.link(bpy.data.objects.new('o', me)); cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = S; cm = bpy.data.objects.new(f'cam{k}', cd); sc.collection.objects.link(cm); q = Vector(p[N.index(jn)]) + off; cm.location = q + d * 5; cm.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); k += 1
sc.render.engine = 'BLENDER_WORKBENCH'; h = sc.display.shading; h.light = 'STUDIO'; h.color_type = 'MATERIAL'; h.show_backface_culling = True; h.show_cavity = True; sc.world = bpy.data.worlds.new('w'); h.background_type = 'WORLD'; sc.world.color = (1, 0, 1); sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 700; T = []
for i in range(k): sc.camera = bpy.data.objects[f'cam{i}']; o = str(P / f'work/tmp/cull_{Path(a[0]).stem}_{i}.png'); sc.render.filepath = o; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(o); T.append(np.array(im.pixels[:], 'f4').reshape(700, 700, -1)[..., :4])
n = min(k, 4); rows = [np.concatenate(T[i:i + n] + [np.ones((700, 700, 4), 'f4')] * (n - len(T[i:i + n])), 1) for i in range(0, k, n)][::-1]; O = np.concatenate(rows, 0); im = bpy.data.images.new('x', O.shape[1], O.shape[0]); im.pixels = O.ravel().tolist(); im.filepath_raw = a[0]; im.file_format = 'PNG'; im.save()
