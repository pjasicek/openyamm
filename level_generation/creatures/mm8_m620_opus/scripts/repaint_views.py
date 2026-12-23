"""Paint, step 1: straight pictures of the DETAILED model for the picture model to paint over, one set after the other.
A set shows some parts (what is in the picture) and is projected back on some parts (what it paints). Hand and boot: only the right one, mirrored later.
repaint_views.py [set ...] -> work/repaint/<set>_<view>.png and views.json"""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; J = json.loads((P / 'work/body_joints.json').read_text()); wrist = np.array(J['hand.R'][0] if 'hand.R' in J else J['wrist.R'][0]); tip = np.array(J['finger3-3.R'][1]); knuck = np.array(J['finger3-1.R'][0]); k1, k5 = np.array(J['finger2-1.R'][0]), np.array(J['finger5-1.R'][0])
al = knuck - wrist; al /= np.linalg.norm(al); ac = k1 - k5; ac -= al * (ac @ al); ac /= np.linalg.norm(ac); bk = np.cross(al, ac); mid = (wrist + knuck) / 2
if bk[0] > 0: bk = -bk                                      # the back of the right hand looks away from the body (-X)
AZ = lambda a: ((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0), (0, 0, 1)); FOUR = dict(front=AZ(0), left=AZ(90), back=AZ(180), right=AZ(-90)); up = (-al).tolist()
CORD = ['Cord_1', 'Cord_2', 'Knot', 'Loop.L', 'Loop.R', 'End.L', 'End.R']; BR = ['Boot.R', 'Boot.R_ball', 'Boot.R_cuff', 'Boot.R_heel', 'Boot.R_sole']; BL = [n.replace('.R', '.L') for n in BR]; HEAD = ['Hair', 'Eye.L', 'Eye.R']
sh = np.array(J['upperarm01.R'][0]); aa = wrist - sh; aa /= np.linalg.norm(aa); fr = np.array([0, -1., 0]); fr -= aa * (fr @ aa); fr /= np.linalg.norm(fr); ou = np.cross(aa, fr); ou = -ou if ou[0] > 0 else ou; au = (-aa).tolist()
SETS = dict(chest=dict(show=['Skin', 'Trousers'] + CORD + HEAD, take=['Skin'], torso=.235, views=FOUR, centre=(0, 0, 1.27), size=.70),
    arm=dict(show=['Skin'], take=['Skin'], mirror=True, cut=[sh.tolist(), aa.tolist(), -.01, -.15, .13], centre=(sh + aa * .34).tolist(), size=.80, views=dict(front=(fr.tolist(), au), outer=(ou.tolist(), au), back=((-fr).tolist(), au), inner=((-ou).tolist(), au))),
    shoulder=dict(show=['Skin'], take=['Skin'], mirror=True, centre=(-.20, -.02, 1.40), size=.46, views=dict(fore=((-.62, -.62, .48), (0, 0, 1)), aft=((-.62, .62, .48), (0, 0, 1)))),
    shin=dict(show=['Skin'], take=['Skin'], mirror=True, cut=[[0, 0, .66], [0, 0, -1], 0, 0], views=FOUR), cloth=dict(show=['Vest', 'Trousers'] + CORD, take=['Vest', 'Trousers'] + CORD, views=FOUR),
    face=dict(show=['Skin', 'Eye.L', 'Eye.R'], take=['Face'], views={k: FOUR[k] for k in ('front', 'left', 'right')}, centre=(0, -.075, 1.63), size=.34), hair=dict(show=['Skin'] + HEAD, take=['Hair'], views={**FOUR, 'top': ((0, 0, 1), (0, 1, 0))}, centre=(0, -.03, 1.66), size=.34),
    hand=dict(show=['Skin'], take=['Skin'], mirror=True, cut=[wrist.tolist(), al.tolist(), -.085, -.25], centre=(wrist + al * .06).tolist(), size=.27, views=dict(back=(bk.tolist(), up), palm=((-bk).tolist(), up), thumb=(ac.tolist(), up), little=((-ac).tolist(), up))), boot=dict(show=BR, take=BR, mirror=True, views=FOUR))
COL = dict(Skin=(.55, .33, .22), Hair=(.045, .028, .018), Eye=(.75, .74, .7), Vest=(.16, .3, .1), Trousers=(.24, .19, .165), Boot=(.25, .17, .09)); fam = lambda n: next((c for c in COL if n.startswith(c)), 'Boot')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; H = {o.name: o for o in sc.objects if o.type == 'MESH'}; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type != 'MESH']; print(sorted(H))
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; sc.render.resolution_percentage = 100; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.5; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
    for n, o in H.items():
        m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*COL[fam(n)], 1); b.inputs['Roughness'].default_value = .85; o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    f = O / 'views.json'; info = json.loads(f.read_text()) if f.exists() else {}
    for s, d in SETS.items():
        if a and s not in a: continue
        vis = [H[n] for n in d['show'] if n in H]; lost = [n for n in d['show'] if n not in H]; print(s, 'not in the model:', lost)
        for o in H.values(): o.hide_render = o not in vis
        cut = None
        if 'cut' in d or 'torso' in d:
            import bmesh
            src = H['Skin']; cut = src.copy(); cut.data = src.data.copy(); sc.collection.objects.link(cut); src.hide_render = True; bm = bmesh.new(); bm.from_mesh(cut.data); q = d.get('cut'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (abs(v.co.x) > d['torso'] if 'torso' in d else (np.array(v.co) - q[0]) @ q[1] < q[2] or v.co.x > q[3] or np.linalg.norm(np.cross(np.array(v.co) - q[0], q[1])) > (q[4] if len(q) > 4 else 9))], context='VERTS'); bm.to_mesh(cut.data); bm.free(); cut.hide_render = False; vis = [cut] + [o for o in vis if o is not src]
        if 'centre' in d: c, size = np.array(d['centre']), d['size']
        else:
            v = np.concatenate([np.array([o.matrix_world @ x.co for x in o.data.vertices]) for o in vis]); c = (v.min(0) + v.max(0)) / 2; size = float((v.max(0) - v.min(0)).max() * 1.08)
        info[s] = dict(centre=c.tolist(), size=size, take=d['take'], show=d['show'], mirror=d.get('mirror', False), views=d['views'], cut=d.get('cut'), torso=d.get('torso'))
        for view, (dr, u) in d['views'].items():
            dr = Vector(dr).normalized(); u = Vector(u); y = (u - dr * u.dot(dr)).normalized(); x = y.cross(dr); from mathutils import Matrix
            R = Matrix((x, y, dr)).transposed(); cam.matrix_world = Matrix.Translation(Vector(c) + dr * 4) @ R.to_4x4(); cam.data.ortho_scale = size; sun.rotation_euler = (dr + x * -.5 + y * .7).to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{s}_{view}.png'); bpy.ops.render.render(write_still=True)
        if cut: bpy.data.objects.remove(cut)
        f.write_text(json.dumps(info, indent=1)); print('SET', s, np.round(c, 3), round(size, 3))
