"""Paint, step 1: straight pictures of the DETAILED model (final proportions, high_w.blend) for the picture model to paint over, one set after the other.
A set shows some parts (what is in the picture) and is projected back on some families of the game mesh (what it paints). Only the right arm is painted, the left one mirrors it.
repaint_views.py [set ...] -> work/repaint/<set>_<view>.png and views.json"""
import bpy, json, math, re, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; sys.path.insert(0, str(P / 'scripts')); from warp import warp
J = {k: (np.array(warp(np.array(a))), np.array(warp(np.array(b)))) for k, (a, b) in json.loads((P / 'work/body_joints.json').read_text()).items()}
un = lambda q: np.asarray(q, float) / np.linalg.norm(q); wrist, tip, knuck = J['wrist.R'][0], J['finger3-3.R'][1], J['finger3-1.R'][0]; k1, k5 = J['finger2-1.R'][0], J['finger5-1.R'][0]
al = un(knuck - wrist); ac = k1 - k5; ac = un(ac - al * (ac @ al)); bk = np.cross(al, ac); bk = -bk if bk[0] > 0 else bk; up = (-al).tolist()      # the back of the right hand looks away from the body
AZ = lambda a, e=0: ((math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))), (0, 0, 1)); FOUR = dict(front=AZ(0), left=AZ(90), back=AZ(180), right=AZ(-90))
def limb(a, b, s):
    """four views round a limb, upright: front, outer, back, inner (s = -1 the right side)"""
    d = un(b - a); fr = np.array([0, -1., 0]); fr = un(fr - d * (fr @ d)); ou = np.cross(d, fr); ou = ou if ou[0] * s > 0 else -ou; u = (-d).tolist(); return dict(front=(fr.tolist(), u), outer=(ou.tolist(), u), back=((-fr).tolist(), u), inner=((-ou).tolist(), u))
sh, el = J['upperarm01.R'][0], J['lowerarm01.R'][0]; wl, ell = J['wrist.L'][0], J['lowerarm01.L'][0]; GEAR = ['Strap', r'Buckle.*', r'Quiver.*', r'Shaft_\d', r'Nock_\d', r'Vane_.*']
def sleeve(s): q = 'LR'[s < 0]; return dict(show=[f'Cap\\.{q}', f'Shirt\\.{q}', f'Sleeve\\.{q}', f'Frill\\.{q}', f'Stud\\.{q}.*'], take=[f'Cap.{q}', f'Shirt.{q}', f'Sleeve.{q}', f'Frill.{q}'], pad=1.32, views=dict(front=AZ(0), outer=AZ(90 * s, 25), back=AZ(180), inner=AZ(-90 * s, -20)))
def boot(q): return dict(show=[f'Boot\\.{q}.*'], take=[f'Boot.{q}', f'Boot.{q}_sole', f'Boot.{q}_heel'], views=FOUR)
SETS = dict(bust=dict(show=['Skin', r'Eye\.[LR]', 'Choker'], take=['Skin', 'Choker'], views=FOUR, centre=(0, -.05, 1.46), size=.56),
    arm=dict(show=[r'Arm\.R'], take=['Arm.R', 'Arm.L'], mirror=True, views=limb(sh, wrist, -1)),
    hand=dict(show=[r'Arm\.R'], take=['Arm.R', 'Arm.L'], mirror=True, centre=(wrist + al * .075).tolist(), size=.25, views=dict(back=(bk.tolist(), up), palm=((-bk).tolist(), up), thumb=(ac.tolist(), up), little=((-ac).tolist(), up))),
    bodice=dict(show=['Bodice', 'Lace_.*', r'Eye_\d+.', 'Bow_.*', 'Bowend_.*', 'Trousers'], take=['Bodice', 'Trim.L', 'Trim.R', 'Trousers'], views=FOUR), sleeve=sleeve(-1), sleevel=sleeve(1),
    gear=dict(show=GEAR + ['Bodice', r'Cap\.[LR]'], take=['Strap', 'Buckle', 'Quiver'] + [f'Shaft_{i}' for i in range(7)] + [f'Nock_{i}' for i in range(7)] + [f'Vane_{i}_{k}' for i in range(7) for k in range(3)], views=FOUR, centre=(0, 0, 1.30), size=.60),
    bracer=dict(show=['Bracer', r'Arm\.L'], take=['Bracer'], views=limb(ell, wl, 1), centre=(ell + (wl - ell) * .70).tolist(), size=.20), boot=boot('R'), bootl=boot('L'),
    face=dict(show=['Skin', r'Eye\.[LR]'], take=['Face'], views={k: FOUR[k] for k in ('front', 'left', 'right')}, centre=(0, -.06, 1.60), size=.30), hair=dict(show=['Skin', r'Eye\.[LR]', 'Hair'], take=['Hair'], views={**FOUR, 'top': ((0, 0, 1), (0, 1, 0))}, centre=(0, -.03, 1.605), size=.31))
COL = dict(iris=(.10, .13, .06), dark=(.012, .01, .01), eye=(.72, .70, .67), skin=(.56, .34, .23), hair=(.36, .055, .02), sleeve=(.16, .28, .68), trousers=(.05, .10, .38), choker=(.03, .07, .30), leather=(.24, .12, .04), trim=(.20, .085, .03), boot=(.19, .045, .025), sole=(.10, .045, .025), strap=(.17, .06, .035), brass=(.45, .32, .13), cord=(.16, .06, .03), wood=(.30, .17, .08), feather=(.36, .32, .27))
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high_w.blend')); sc = bpy.context.scene; H = {o.name: o for o in sc.objects if o.type == 'MESH'}; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type != 'MESH']
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; sc.render.resolution_percentage = 100; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .75; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.5; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
    for m in bpy.data.materials:
        m.use_nodes = True; b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if b: c = COL.get(m.name.split('.')[0], (.2, .15, .1)); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .85; b.inputs['Metallic'].default_value = 0
    info, VIS = {}, {}
    for s, d in SETS.items():                              # the frames of all sets first, so several runs side by side write the same file
        VIS[s] = vis = [o for n, o in H.items() if any(re.fullmatch(x, n) for x in d['show'])]; assert vis, s
        if 'centre' in d: c, size = np.array(d['centre']), d['size']
        else: v = np.concatenate([np.array([o.matrix_world @ x.co for x in o.data.vertices]) for o in vis]); c = (v.min(0) + v.max(0)) / 2; size = float((v.max(0) - v.min(0)).max() * d.get('pad', 1.08))
        info[s] = dict(centre=c.tolist(), size=size, take=d['take'], show=d['show'], mirror=d.get('mirror', False), views=d['views'])
    q = O / f'views_{"_".join(a)[:60]}.tmp'; q.write_text(json.dumps(info, indent=1)); q.replace(O / 'views.json')
    for s, d in SETS.items():
        if a and s not in a: continue
        c, size = np.array(info[s]['centre']), info[s]['size']
        for o in H.values(): o.hide_render = o not in VIS[s]
        for view, (dr, u) in d['views'].items():
            dr = Vector(dr).normalized(); u = Vector(u); y = (u - dr * u.dot(dr)).normalized(); x = y.cross(dr); R = Matrix((x, y, dr)).transposed(); cam.matrix_world = Matrix.Translation(Vector(c) + dr * 4) @ R.to_4x4(); cam.data.ortho_scale = size; sun.rotation_euler = (dr + x * -.5 + y * .7).to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{s}_{view}.png'); bpy.ops.render.render(write_still=True)
        print('SET', s, np.round(c, 3), round(size, 3), len(VIS[s]), 'parts')
