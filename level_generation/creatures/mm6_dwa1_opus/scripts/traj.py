"""Path of the axe head, the axe's front edge and both hands over one clip, on the mesh at the blow. traj.py <out.png> <clip> [first last]; prints speeds, the blow and how the edge leads."""
import bpy, sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; src = (P / 'scripts/strip.py').read_text(); head = src[src.index("out = a[0];"):src.index("zoom = [")]; exec(head.replace("npz = next((x[5:] for x in a if x.startswith('clip=')), 'work/clips.npz')", "npz = 'work/clips.npz'"))
clip = a[1]; R, p = c[clip + '|R'], c[clip + '|p']; f0, f1 = (int(a[2]), int(a[3])) if len(a) > 3 else (0, len(R) - 1); hd = p[:, sw] + R[:, sw] @ np.array([.12, .308, 0]); tip = p[:, sw] + R[:, sw] @ np.array([0, .45, 0]); rh, lh = p[:, NM.index('B_R_Hand')], p[:, NM.index('B_L_Hand')]
v = np.linalg.norm(np.diff(hd, axis=0), axis=1) * 30; dn = np.diff(hd, axis=0)[:, 2] * 30; blow = int(np.argmax(v[f0:f1])) + f0 + 1; vel = np.diff(hd, axis=0); vel /= np.linalg.norm(vel, axis=1)[:, None] + 1e-9; X = R[:-1, sw][:, :, 0]; Z = R[:-1, sw][:, :, 2]; edge = np.degrees(np.arcsin(np.abs((vel * Z).sum(1)))); jerk = np.degrees(np.arccos(np.clip((vel[1:] * vel[:-1]).sum(1), -1, 1)))
fast = v > .35 * v.max(); print(f'{clip}: axe head peak {v.max():.1f} m/s arriving at frame {blow} ({blow / 30:.3f} s), head there {hd[blow].round(2)}; edge off the path deg at speed {edge[fast].round().astype(int).tolist()} frames {np.nonzero(fast)[0].tolist()}'); print('speed', v.round(1).tolist()); print('turn of the path deg/frame where faster than 1 m/s', [(i + 1, int(j)) for i, j in enumerate(jerk) if v[i] > 1 and v[i + 1] > 1 and j > 45])
A = R[blow] @ BR.transpose(0, 2, 1); t = p[blow] - np.einsum('jab,jb->ja', A, B); body = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; axe = cv @ R[blow, sw].T + p[blow, sw]; wide = 2.3
def mat(n, col): m = bpy.data.materials.new(n); m.diffuse_color = (*col, 1); return m
MT = [mat('tip', (1, .75, .05)), mat('rh', (.95, .12, .05)), mat('lh', (.1, .45, 1)), mat('blow', (1, 1, 1))]; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); ball = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object)
for k, az in enumerate((0, 90)):
    az = math.radians(az); rot = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]); off = np.array([k * wide, 0, 0])
    for q, me in ((body, base.data.copy()), (axe, cm.copy())): me.vertices.foreach_set('co', (q @ rot.T + off).astype('f4').ravel()); me.update(); sc.collection.objects.link(bpy.data.objects.new('b', me))
    for pts, m, r in ((hd, MT[0], .014), (rh, MT[1], .012), (lh, MT[2], .012)):
        Q = pts[f0:f1 + 1] @ rot.T + off - [0, 1.5, 0]
        for i, x in enumerate(Q):
            me = ball.copy(); me.materials.clear(); me.materials.append(MT[3] if i + f0 == blow else m); o = bpy.data.objects.new('s', me); o.location = x; o.scale = [r * (2.0 if i + f0 == blow else 1)] * 3; sc.collection.objects.link(o)
        cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0035; s = cu.splines.new('POLY'); s.points.add(len(Q) - 1)
        for i, x in enumerate(Q): s.points[i].co = (*x, 1)
        cu.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('l', cu))
base.hide_render = True; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2 * wide; cam.location = (wide / 2, -20, .95); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100; sc.render.resolution_x, sc.render.resolution_y = 2000, 960; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
