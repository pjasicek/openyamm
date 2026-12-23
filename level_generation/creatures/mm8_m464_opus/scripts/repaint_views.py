"""Paint, step 1: straight pictures of the DETAILED model for the picture model to paint over, one set after the other.
show: parts in the picture, take: parts it paints. fold: views that show one side only (R or L); the other side of the body reads them mirrored. pri: how strongly a view counts.
repaint_views.py -- [set ...] -> work/repaint/<set>_<view>.png and views.json"""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; O.mkdir(exist_ok=True); S = 1254; g = np.load(P / 'work/final.npz'); names = [str(x) for x in g['names']]; J = lambda n: g['pos'][names.index('B_' + n)]
def az(a, e=0): a, e = math.radians(a), math.radians(e); return ((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)), (0, 0, 1) if abs(e) < 1.5 else (0, 1, 0))
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
wr, k1, k3, k4, sh = J('R_Hand'), J('R_Finger21'), J('R_Finger31'), J('R_Finger51'), J('R_UpperArm'); al = un(k3 - wr); ac = k1 - k4; ac = un(ac - al * (ac @ al)); bk = np.cross(al, ac); bk = -bk if bk[0] > 0 else bk; up = (-al).tolist()
aa = un(wr - sh); fr = np.array([0, -1., 0]); fr = un(fr - aa * (fr @ aa)); ou = np.cross(aa, fr); ou = -ou if ou[0] > 0 else ou; au = (-aa).tolist(); T4 = ('TabLow', 'TabGreen', 'TabBlack'); SA = ['Sash', 'Sash.lower'] + [f'{t}.{s}' for t in T4 for s in ('L', 'R', 'Lb', 'Rb')]; BR = [n + '.R' for n in ('Boot', 'Studs', 'Sole', 'Heel')]
SETS = dict(jacket=dict(show=['Jacket', 'Jacket.lining', 'Collar', 'Top'], take=['Jacket', 'Collar', 'Top'], centre=(0, -.045, 1.285), size=.40, fold=dict(fl='L', side='L', up='L'), pri=dict(side=.45, up=.4), views=dict(fl=az(38, 8), side=az(95, 5), back=az(180, 3), up=az(60, 58))),
    top=dict(show=['Top'], take=['Top'], centre=(0, -.06, 1.23), size=.34, fold=dict(side='L'), views=dict(front=az(0), side=az(90))),
    sleeve=dict(show=['Sleeve.R'], take=['Sleeve.R'], fold=dict(front='R', outer='R', back='R', inner='R'), views=dict(front=(fr.tolist(), au), outer=(ou.tolist(), au), back=((-fr).tolist(), au), inner=((-ou).tolist(), au))),
    legs=dict(show=['Trousers'], take=['Trousers'], fold=dict(outer='L'), views=dict(front=az(0), outer=az(90), back=az(180)), pri=dict(outer=1.)),
    thigh=dict(show=['Trousers'], take=['Trousers'], cut=.004, fold=dict(inner='L'), views=dict(inner=az(-90)), pri=dict(inner=.8)),
    sash=dict(show=SA, take=SA, fold=dict(side='L'), pri=dict(side=.7), views=dict(front=az(0), side=az(90), back=az(180))),
    boot=dict(show=BR, take=BR, fold=dict(front='R', outer='R', back='R', inner='R', toe='R'), pri=dict(toe=.7), views=dict(front=az(0), outer=az(-90), back=az(180), inner=az(90), toe=az(-25, 50))),
    hand=dict(show=['Hand.R'], take=['Hand.R'], fold=dict(back='R', palm='R', thumb='R', little='R'), pri=dict(thumb=.8, little=.8), centre=(wr + al * .055).tolist(), size=.22, views=dict(back=(bk.tolist(), up), palm=((-bk).tolist(), up), thumb=(ac.tolist(), up), little=((-ac).tolist(), up))),
    face=dict(show=['Head', 'Eye.L', 'Eye.R'], take=['Head'], centre=(0, -.055, 1.515), size=.32, views=dict(front=az(0), left=az(90), right=az(-90))),
    hair=dict(show=['Head', 'Hair', 'Eye.L', 'Eye.R'], take=['Hair'], centre=(0, -.03, 1.555), size=.30, views=dict(front=az(0), left=az(90), back=az(180), right=az(-90), top=((0, 0, 1), (0, 1, 0)))))
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; H = {o.name: o for o in sc.objects if o.type == 'MESH'}
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = S; sc.render.resolution_percentage = 100; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.8; sun.data.angle = .6; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
    f = O / 'views.json'; info = json.loads(f.read_text()) if f.exists() else {}
    for s, d in SETS.items():
        if a and s not in a: continue
        vis = [H[n] for n in d['show']]; tmp = None
        for o in H.values(): o.hide_render = o not in vis
        if 'cut' in d:                                     # one trouser leg alone: its inner side
            import bmesh
            src = vis[0]; tmp = src.copy(); tmp.data = src.data.copy(); sc.collection.objects.link(tmp); src.hide_render = True; bm = bmesh.new(); bm.from_mesh(tmp.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < d['cut']], context='VERTS'); bm.to_mesh(tmp.data); bm.free(); tmp.hide_render = False; vis = [tmp]
        if 'centre' in d: c, size = np.array(d['centre'], float), d['size']
        else: v = np.concatenate([np.array([x.co for x in o.data.vertices]) for o in vis]); c = (v.min(0) + v.max(0)) / 2; fr_ = lambda q: (lambda d_, y_: (np.cross(y_, d_), y_))(un(q[0]), un(np.array(q[1], float) - un(q[0]) * (np.array(q[1], float) @ un(q[0])))); size = float(max(np.abs((v - c) @ x_).max() for q in d['views'].values() for x_ in fr_(q)) * 2.10)
        info[s] = dict(centre=c.tolist(), size=size, take=d['take'], show=d['show'], views=d['views'], fold=d.get('fold', {}), pri=d.get('pri', {}), cut=d.get('cut'))
        for view, (dr, u) in d['views'].items():
            dr = Vector(dr).normalized(); u = Vector(u); y = (u - dr * u.dot(dr)).normalized(); x = y.cross(dr); R = Matrix((x, y, dr)).transposed(); cam.matrix_world = Matrix.Translation(Vector(c) + dr * 4) @ R.to_4x4(); cam.data.ortho_scale = size; sun.rotation_euler = (dr + x * -.6 + y * .7).to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{s}_{view}.png'); bpy.ops.render.render(write_still=True)
        if tmp: bpy.data.objects.remove(tmp)
        f.write_text(json.dumps(info, indent=1)); print('SET', s, np.round(c, 3), round(size, 3))
