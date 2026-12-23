"""Paint, step 1: repaint_views.py [set...]: straight pictures of the detailed model, set by set, with nothing in front, for the picture model. Writes work/repaint/<set>_<view>.png and views.json."""
import bpy, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; O.mkdir(exist_ok=True); Z = (0, 0, 1); FOUR = dict(front=((0, -1, 0), Z), left=((1, 0, 0), Z), back=((0, 1, 0), Z), right=((-1, 0, 0), Z)); q = np.load(P / 'work/rig.npz'); J = {str(n): p for n, p in zip(q['names'], q['pos'])}
def hand(s):                                                # frame of the hand: up = to the arm, back of the hand, thumb side
    w, m, t = J[f'B_{s}_Hand'], J[f'B_{s}_F31'], J[f'B_{s}_F11']; u = w - m; u /= np.linalg.norm(u); a = J[f'B_{s}_F21'] - J[f'B_{s}_F51']; a -= u * (a @ u); a /= np.linalg.norm(a); b = np.cross(u, a) * (1 if s == 'L' else -1); b = b if b[0] * (1 if s == 'L' else -1) > 0 else -b; c = w * .45 + m * .55
    return dict(show=[f'Hand.{s}'], take=[f'Hand.{s}'], centre=(c - u * .015).tolist(), size=.25, views={k: (d.tolist(), u.tolist()) for k, d in dict(back=b, palm=-b, thumb=a, little=-a).items()})
def sleeve(s): return dict(show=[f'Sleeve.{s}'], take=[f'Sleeve.{s}'], views={'front': FOUR['front'], 'outer': FOUR['left' if s == 'L' else 'right'], 'back': FOUR['back'], 'inner': FOUR['right' if s == 'L' else 'left']})
VEST = ['Vest', 'Vest_trim', 'Tape*', 'Toggle*', 'Button', 'Collar', 'Blouse', 'Blouse_hem']
SETS = dict(face=dict(show=['Skin', 'Eye.L', 'Eye.R'], take=['Skin'], views={k: FOUR[k] for k in ('front', 'left', 'right')}, centre=(0, -.065, 1.462), size=.30),
    hair=dict(show=['Skin', 'Hair'], take=['Hair'], views={**FOUR, 'top': (Z, (0, 1, 0))}, centre=(0, -.04, 1.485), size=.29), tail=dict(show=['Tail', 'Ribbon*'], take=['Tail', 'Ribbon*'], views=FOUR),
    vest=dict(show=VEST, take=['Vest', 'Trim', 'Toggle*', 'Collar', 'Blouse', 'BlouseHem'], views=FOUR), sash=dict(show=['Sash'], take=['Sash'], views=FOUR), trousers=dict(show=['Trousers', 'Placket*', 'Lace*', 'Eyelet*', 'Hem*'], take=['Trousers', 'Hem*'], views=FOUR),
    sleevel=sleeve('L'), sleever=sleeve('R'), handl=hand('L'), handr=hand('R'), boot=dict(show=['Boot.R*'], take=['Boot.R*'], mirror=True, views=FOUR),
    sickle=dict(show=['Sickle'], take=['Sickle'], views=dict(outer=((-1, 0, 0), Z), inner=((1, 0, 0), Z))))
COL = dict(leather=(.19, .10, .055), sole=(.07, .045, .03), linen=(.60, .56, .46), purple=(.26, .16, .42), white=(.68, .64, .54), brass=(.55, .38, .13), steel=(.42, .43, .45), wood=(.16, .07, .04), ribbon=(.42, .03, .03), hair=(.10, .10, .115), skin=(.21, .30, .075), eye=(.62, .60, .48), lace=(.10, .055, .03), iris=(.22, .12, .03), hole=(.05, .03, .02))
def fits(n, L): return any(n == x or (x[-1] == '*' and n.startswith(x[:-1])) for x in L)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); sc = bpy.context.scene; H = {o.name: o for o in sc.objects if o.type == 'MESH'}; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type != 'MESH']; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 1254; sc.render.resolution_percentage = 100
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .5, .5, 1); bg.inputs[1].default_value = .8; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 1.4; sun.data.angle = .8; sc.collection.objects.link(sun); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
    for m in bpy.data.materials:
        m.use_nodes = True; b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None); m.use_backface_culling = False
        if b: [m.node_tree.links.remove(l) for s in ('Base Color',) for l in list(b.inputs[s].links)]; b.inputs['Base Color'].default_value = (*COL.get(m.name.split('.')[0], (.4, .4, .4)), 1); b.inputs['Roughness'].default_value = .9; b.inputs['Metallic'].default_value = 0
    f = O / 'views.json'; info = json.loads(f.read_text()) if f.exists() else {}
    for s, d in SETS.items():
        if a and s not in a and 'jsononly' not in a: continue
        vis = [o for n, o in H.items() if fits(n, d['show']) and n not in ('VestPlain', 'Sickle_low')]; [setattr(o, 'hide_render', o not in vis) for o in H.values()]
        if 'centre' in d: c, size = np.array(d['centre']), d['size']
        else: v = np.concatenate([np.array([o.matrix_world @ x.co for x in o.data.vertices]) for o in vis]); c = (v.min(0) + v.max(0)) / 2; size = float((v.max(0) - v.min(0)).max() * 1.08)
        info[s] = dict(centre=c.tolist(), size=size, take=d['take'], show=d['show'], mirror=d.get('mirror', False), views=d['views'])
        for view, (dr, u) in d['views'].items() if 'jsononly' not in a else ():
            dr = Vector(dr).normalized(); u = Vector(u); y = (u - dr * u.dot(dr)).normalized(); x = y.cross(dr); cam.matrix_world = Matrix.Translation(Vector(c) + dr * 4) @ Matrix((x, y, dr)).transposed().to_4x4(); cam.data.ortho_scale = size; sun.rotation_euler = (dr + x * -.5 + y * .7).to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = str(O / f'{s}_{view}.png'); bpy.ops.render.render(write_still=True)
        info = {**(json.loads(f.read_text()) if f.exists() else {}), s: info[s]}; f.write_text(json.dumps(info, indent=1)); print('SET', s, len(vis), np.round(c, 3), round(size, 3))
