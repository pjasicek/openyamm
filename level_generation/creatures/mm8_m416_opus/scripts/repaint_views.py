"""Paint, step 1: straight pictures of the DETAILED model for the picture model to paint over, one set after the other.
show: parts in the picture, take: parts it paints. fold: views that show one side only (R or L); the other side of the body reads them mirrored. pri: how strongly a view counts.
repaint_views.py -- [set ...] -> work/repaint/<set>_<view>.png and views_<set>.json"""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; O.mkdir(exist_ok=True); S = 1254; r = np.load(P / 'work/rig.npz'); b = np.load(P / 'work/bake_in.npz'); PN = [str(x) for x in r['parts']]; names = [str(x) for x in r['names']]; J = lambda n: r['pos'][names.index('B_' + n)]
def az(a, e=0): a, e = math.radians(a), math.radians(e); return ((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)), (0, 0, 1) if abs(e) < 1.5 else (0, 1, 0))
un = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def limb(s):
    sg = 1 if s == 'L' else -1; wr, k1, k3, k4, sh = J(f'{s}_Hand'), J(f'{s}_Finger21'), J(f'{s}_Finger31'), J(f'{s}_Finger51'), J(f'{s}_UpperArm'); al = un(k3 - wr); ac = k1 - k4; ac = un(ac - al * (ac @ al)); bk = np.cross(al, ac); bk = bk if bk[0] * sg > 0 else -bk; up = (-al).tolist()
    aa = un(wr - sh); fr = np.array([0, -1., 0]); fr = un(fr - aa * (fr @ aa)); ou = np.cross(aa, fr); ou = ou if ou[0] * sg > 0 else -ou; au = (-aa).tolist()
    return dict(back=(bk.tolist(), up), palm=((-bk).tolist(), up), thumb=(ac.tolist(), up), little=((-ac).tolist(), up)), dict(front=(fr.tolist(), au), outer=(ou.tolist(), au), back=((-fr).tolist(), au), inner=((-ou).tolist(), au)), (wr + al * .055).tolist()
HR, AR, cR = limb('R'); HL, AL, cL = limb('L'); VE = ['Vest', 'Lapel.L', 'Lapel.R', 'Collar', 'Button1', 'Button2', 'Button3', 'Midriff']; SA = ['Sash', 'Knot', 'Tail.L', 'Tail.R', 'Belt', 'Buckle']; SH = [n + '.R' for n in ('Shoe', 'Strap', 'Cuff', 'Sole', 'Heel', 'ShoeBuckle')]; GL = ['Glove', 'GloveCuff', 'GloveStrap']; SC = ['Bandanna', 'ScarfKnot', 'ScarfTail.L', 'ScarfTail.R']; HA = ['Hair', 'Temple.L', 'Temple.R', 'Strand.L', 'Strand.R']; QU = [n for n in PN if n.startswith('Quiver')]
SETS = dict(vest=dict(show=VE + ['Vest.lining'], take=VE, centre=(0, -.045, 1.285), size=.46, views=dict(front=az(0), left=az(90), back=az(180), right=az(-90), up=az(35, 50)), pri=dict(up=.4), fold=dict(up='L')),
    trousers=dict(show=['Trousers'], take=['Trousers'], fold=dict(outer='L'), views=dict(front=az(0), outer=az(90), back=az(180))),
    thigh=dict(show=['Trousers'], take=['Trousers'], cut=.004, fold=dict(inner='L'), views=dict(inner=az(-90)), pri=dict(inner=.8)),
    sash=dict(show=SA, take=SA, views=dict(front=az(0), left=az(90), back=az(180), right=az(-90)), pri=dict(left=.8, right=.8)),
    shoe=dict(show=SH, take=SH, fold=dict(front='R', outer='R', back='R', inner='R', toe='R'), pri=dict(toe=.7), views=dict(front=az(0), outer=az(-90), back=az(180), inner=az(90), toe=az(-25, 50))),
    arm=dict(show=['Arm.R'], take=['Arm.R', 'Arm.L'], fold=dict(front='R', outer='R', back='R', inner='R'), views=AR),
    hand=dict(show=['Arm.R'], take=['Arm.R'], fold=dict(back='R', palm='R', thumb='R', little='R'), centre=cR, size=.23, pri=dict(thumb=.8, little=.4), views=HR),
    glove=dict(show=GL, take=GL, centre=(np.array(cL) + [-.045, 0, .075]).tolist(), size=.36, pri=dict(thumb=.8, little=.8), views=HL),
    face=dict(show=['Head', 'Eye.L', 'Eye.R'], take=['Head'], centre=(0, -.05, 1.515), size=.34, views=dict(front=az(0), left=az(90), right=az(-90), back=az(180))),
    hair=dict(show=HA, take=HA, views=dict(back=az(180), left=az(90), right=az(-90), front=az(0), low=az(180, -35)), pri=dict(low=.5)),
    scarf=dict(show=SC, take=SC, views=dict(front=az(0), left=az(90), back=az(180), right=az(-90), top=((0, 0, 1), (0, 1, 0)))),
    quiver=dict(show=QU, take=QU, views=dict(outer=az(-90), front=az(0), inner=az(90), back=az(180))))
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; H = {}; use = {n for s, d in SETS.items() if not a or s in a for n in d['show']}
    TONE = dict(Buckle=.62, ShoeBuckle=.62, GloveStrap=.45, Belt=.42, Strap=.40, Sole=.36, Heel=.36, Knot=.50, Placket=.50, Eye=.70)
    for n in use:
        if f'H|{n}|v' in b.files: v, f = b[f'H|{n}|v'], b[f'H|{n}|f']
        else: q = r['f'][r['part'][r['f'][:, 0]] == PN.index(n)]; u, f = np.unique(q, return_inverse=True); v = r['v'][u]; f = f.reshape(-1, 3)
        me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], f.tolist()); me.shade_smooth() if f'H|{n}|v' in b.files else None; o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); m = bpy.data.materials.new(n); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); t = TONE.get(n.split('.')[0], .56); p.inputs['Base Color'].default_value = (t, t, t, 1); p.inputs['Roughness'].default_value = .85; me.materials.append(m); H[n] = o
        if n.startswith('Eye.'):                              # iris and pupil show where they are
            for k_, rgb in (('Iris', (.20, .32, .26)), ('Pupil', (.01, .01, .01))):
                z = np.load(P / 'work/head.npz'); d = z[f'{k_}.{n[-1]}|v']; fc = z[f'{k_}.{n[-1]}|f']; e = bpy.data.meshes.new(k_); e.from_pydata((d + [0, -.0002, 0]).tolist(), [], [[int(i) for i in q if i >= 0] for q in fc]); e.shade_smooth(); mm = bpy.data.materials.new(k_); mm.use_nodes = True; pp = next(x for x in mm.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); pp.inputs['Base Color'].default_value = (*rgb, 1); e.materials.append(mm); eo = bpy.data.objects.new(k_, e); eo.parent = o; sc.collection.objects.link(eo)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = S; sc.render.resolution_percentage = 100; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.8; sun.data.angle = .6; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
    for s, d in SETS.items():
        if a and s not in a: continue
        vis = [H[n] for n in d['show']]; tmp = None
        for o in H.values():
            o.hide_render = o not in vis
            for c_ in o.children: c_.hide_render = o.hide_render
        if 'cut' in d:                                     # one trouser leg alone: its inner side
            import bmesh
            src = vis[0]; tmp = src.copy(); tmp.data = src.data.copy(); sc.collection.objects.link(tmp); src.hide_render = True; bm = bmesh.new(); bm.from_mesh(tmp.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < d['cut']], context='VERTS'); bm.to_mesh(tmp.data); bm.free(); tmp.hide_render = False; vis = [tmp]
        if 'centre' in d: c, size = np.array(d['centre'], float), d['size']
        else: v = np.concatenate([np.array([x.co for x in o.data.vertices]) for o in vis]); c = (v.min(0) + v.max(0)) / 2; fr_ = lambda q: (lambda d_, y_: (np.cross(y_, d_), y_))(un(q[0]), un(np.array(q[1], float) - un(q[0]) * (np.array(q[1], float) @ un(q[0])))); size = float(max(np.abs((v - c) @ x_).max() for q in d['views'].values() for x_ in fr_(q)) * 2.10)
        info = dict(centre=np.asarray(c).tolist(), size=size, take=d['take'], show=d['show'], views=d['views'], fold=d.get('fold', {}), pri=d.get('pri', {}), cut=d.get('cut'))
        for view, (dr, u) in d['views'].items():
            dr = Vector(dr).normalized(); u = Vector(u); y = (u - dr * u.dot(dr)).normalized(); x = y.cross(dr); R = Matrix((x, y, dr)).transposed(); cam.matrix_world = Matrix.Translation(Vector(c) + dr * 4) @ R.to_4x4(); cam.data.ortho_scale = size; sun.rotation_euler = (dr + x * -.6 + y * .7).to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{s}_{view}.png'); bpy.ops.render.render(write_still=True)
        if tmp: bpy.data.objects.remove(tmp)
        (O / f'views_{s}.json').write_text(json.dumps(info, indent=1)); print('SET', s, np.round(c, 3), round(size, 3))
