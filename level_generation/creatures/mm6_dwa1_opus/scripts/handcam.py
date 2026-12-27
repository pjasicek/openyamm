"""A camera that follows one hand: handcam.py <out.png> <clip> <L|R> <t0,t1,..>. Two rows, from the thumb side and from the back of the hand; mesh and axe, box 0.30 m wide."""
import bpy, sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; src = (P / 'scripts/strip.py').read_text(); exec(src[src.index("out = a[0];"):src.index("zoom = [")].replace("npz = next((x[5:] for x in a if x.startswith('clip=')), 'work/clips.npz')", "npz = 'work/clips.npz'"))
clip, s, ts = a[1:4]; R, p = c[clip + '|R'], c[clip + '|p']; h = NM.index(f'B_{s}_Hand'); fr = [min(len(R) - 1, round(float(x) * 30)) for x in ts.split(',')]; Wd = .44; PNV = np.array([str(x) for x in g['parts']])[g['part']]; own_ = [n_ for n_ in np.unique(PNV) if n_.endswith('.' + s) and n_.split('.')[0].split('_')[0] in ('Hand', 'Bracer')]; OWN = [PNV[pl.vertices[0]] in own_ for pl in base.data.polygons]
for k, f in enumerate(fr):
    A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; x = cv @ R[f, sw].T + p[f, sw]; H = R[f, h]; ctr = p[f, h] - H[:, 0] * .05
    for r, back in enumerate((H[:, 2], H[:, 1] * .9 + H[:, 2] * .45)):   # H: x towards the elbow, y along the haft, z through the palm
        for sg in ((1,) if r else (1,)):
            z = back / np.linalg.norm(back); up = np.array([0, 0, 1.]); up = up - z * (up @ z); up = up / np.linalg.norm(up) if np.linalg.norm(up) > .2 else H[:, 0]; M = np.stack([np.cross(up, z), -z, up])
            for q, me in ((v, base.data), (x, cm)):
                q = (q - ctr) @ M.T; F = np.array([pl.vertices[:] for pl in me.polygons]) if len({len(pl.vertices) for pl in me.polygons}) == 1 else None; me2 = me.copy()
                me2.vertices.foreach_set('co', q.astype('f4').ravel()); o = bpy.data.objects.new('m', me2); sc.collection.objects.link(o)
                import bmesh; bm = bmesh.new(); bm.from_mesh(me2); L = Wd / 2; keep = OWN if me is base.data else None; bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[g_ for g_ in bm.faces if not (keep is not None and keep[g_.index]) and (any(abs(w_.co.x) > L * .98 or abs(w_.co.z) > L * .98 for w_ in g_.verts) or min(w_.co.y for w_ in g_.verts) < -.13)], context='FACES'); bm.to_mesh(me2); bm.free(); o.location = (k * Wd, 0, -r * Wd)
base.hide_render = True; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.render_aa = '8'; sc.world = sc.world or bpy.data.worlds.new('w'); sh.background_type = 'VIEWPORT'; sh.background_color = (.075, .085, .1); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; n = len(fr); cam.data.ortho_scale = max(n * Wd, 2 * Wd); cam.location = ((n - 1) * Wd / 2, -5, -Wd / 2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100
sc.render.resolution_x, sc.render.resolution_y = 2400, round(2400 * 2 / n) if n >= 2 else 2400; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
