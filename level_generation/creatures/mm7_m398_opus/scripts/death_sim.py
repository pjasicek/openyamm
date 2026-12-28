"""death_sim.py (Blender, headless): the skeleton falls to pieces. Reads work/death_in.npz (keyed throw-back, 30 fps) and work/rig.npz, lets each piece go at its own frame with the speed it has, and writes
work/death_sim.npz: per frame (30 fps) the rotation and place of the joint every piece hangs on. Pieces are convex hulls; trunk, hips and thighs stay linked (breeches), as do upper arm and gauntlet, thigh and left shin.
Panel round 2: the accepted heap is work/death_sim.npz (= work/before_panel2/death_sim.npz); fall.py and ROLL_L in clips.py are tuned to it. Any new run lands elsewhere: it needs `-- new` and new numbers there."""
import bpy, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
if 'new' not in sys.argv: sys.exit('death_sim.py: the accepted heap is frozen, see the top of the file (-- new to run it all the same)')
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); d = np.load(P / 'work/death_in.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; W, BR, Bp = g['w'], g['R'], g['pos']; V = d['v']; PN = [str(x) for x in g['parts']]; part = g['part']
CFG = json.loads((P / 'scripts/death.json').read_text()); [CFG.update(json.loads(a[4:])) for a in sys.argv if a.startswith('set=')]; TEST = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; CFG['through'] += [x[4:].split('+') for x in TEST if x.startswith('thr=')]; arr = json.loads((P / 'work/arrows.json').read_text()) if (P / 'work/arrows.json').exists() else {}
PIECE = {  # piece: (anchor joint, all its joints, mass kg)
    'pelvis': ('B_Pelvis', ['B_Pelvis', 'B_Spine'], 5), 'trunk': ('B_Spine1', ['B_Spine1', 'B_Neck', 'B_L_Clavicle', 'B_R_Clavicle'], 14), 'skull': ('B_Head', ['B_Head', 'B_Jaw'], 1.6), 'helmet': ('B_Helmet', ['B_Helmet'], 1.8),
    'armR': ('B_R_UpperArm', ['B_R_UpperArm'], 1.), 'foreR': ('B_R_Forearm', ['B_R_Forearm', 'B_R_ForearmTwist', 'B_R_Hand'] + [n for n in N if n.startswith('B_R_Finger')], 2.4), 'armL': ('B_L_UpperArm', ['B_L_UpperArm'], 1.), 'foreL': ('B_L_Forearm', ['B_L_Forearm', 'B_L_ForearmTwist', 'B_L_Hand'] + [n for n in N if n.startswith('B_L_Finger')], 2.4),
    'thighR': ('B_R_Thigh', ['B_R_Thigh'], 2.), 'bootR': ('B_R_Calf', ['B_R_Calf', 'B_R_Knee', 'B_R_Foot', 'B_R_Toe0'], 3.6), 'thighL': ('B_L_Thigh', ['B_L_Thigh', 'B_L_Knee'], 2.), 'bootL': ('B_L_Calf', ['B_L_Calf', 'B_L_Foot', 'B_L_Toe0'], 3.6)}
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; last = CFG['frames']; GO = CFG['release']; F0 = GO - CFG['lead']; S.frame_start = F0; S.frame_end = last + 1      # a few frames on the keys give every piece its speed
bpy.ops.rigidbody.world_add(); w = S.rigidbody_world; w.substeps_per_frame = 40; w.solver_iterations = 60; w.point_cache.frame_start = F0; w.point_cache.frame_end = last + 1; w.collection = bpy.data.collections.new('rb'); w.constraints = bpy.data.collections.new('rbc'); S.gravity = (0, 0, -9.81)
def rb(o, kind, shape, mass, fr=.7, bounce=.08, margin=.002):
    w.collection.objects.link(o); r = o.rigid_body; r.type = kind; r.collision_shape = shape; r.mass = mass; r.friction = fr; r.restitution = bounce; r.use_margin = True; r.collision_margin = margin; r.linear_damping = CFG.get('ld', .06); r.angular_damping = CFG.get('ad', .35); return r
FL = -.5 if 'lowfloor' in TEST else -.030      # below the soles: a millimetre inside and the solver throws the boots up; clips.py lifts every piece by what it sinks
m = bpy.data.meshes.new('floor'); m.from_pydata([(-6, -6, -.5), (6, -6, -.5), (6, 6, -.5), (-6, 6, -.5), (-6, -6, FL), (6, -6, FL), (6, 6, FL), (-6, 6, FL)], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); o = bpy.data.objects.new('floor', m); S.collection.objects.link(o); rb(o, 'PASSIVE', 'CONVEX_HULL', 1, .9, margin=0.)      # a BOX shape would sit centred on the origin, half above the ground
if CFG.get('sword') and 'nosword' not in TEST: x, y = CFG['sword']; m = bpy.data.meshes.new('sword'); b_ = [(x + a * .05, y + b * .05, z) for z in (0, 1.) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.from_pydata(b_, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); o = bpy.data.objects.new('swordpost', m); S.collection.objects.link(o); rb(o, 'PASSIVE', 'CONVEX_HULL', 1, .3)
dom = W.argmax(1); OB = {}; n_in = len(d['R'])
skip = np.isin(part, [i for i, n in enumerate(PN) if n.startswith('Lining')])
for k, (an, js, mass) in PIECE.items():
    a = ix[an]; sel = np.isin(dom, [ix[j] for j in js if j != 'B_Neck']) & ~skip; sel &= ~((V[:, 2] > CFG['collar']) & (k == 'trunk')); X = (V[sel] - Bp[a]) @ BR[a]; c = X.mean(0)
    if k in ('armR', 'armL', 'thighR', 'thighL'): X = c + (X - c) * [.80, 1, 1]      # the ends reach into their sockets
    me = bpy.data.meshes.new(k); me.from_pydata([tuple(x) for x in X - c], [], []); import bmesh; bm = bmesh.new(); bm.from_mesh(me); r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(k, me); S.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; OB[k] = (o, a, c); r = rb(o, 'ACTIVE', 'CONVEX_HULL', mass); go = GO; q0 = None
    for f in range(F0, GO + 2):
        R, p = d['R'][f, a], d['p'][f, a]; q = Matrix(R.tolist()).to_quaternion(); q = -q if q0 is not None and q.dot(q0) < 0 else q; q0 = q; o.location = Vector(p + R @ c + max(f - go + 1, 0) * np.array(CFG.get('push', {}).get(k, (0, 0, 0))) / 30); o.rotation_quaternion = q
        if f <= go + 1: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    r.kinematic = True; r.keyframe_insert('kinematic', frame=F0); r.kinematic = True; r.keyframe_insert('kinematic', frame=go); r.kinematic = False; r.keyframe_insert('kinematic', frame=go + 1)
for nm, key in () if 'noarrows' in TEST else (('Arrows', 'high'), ('ArrowsFlank', 'flank')):     # the shafts outside the plate: thin boxes fixed to the trunk, so he cannot lie on them as if they were not there
    q = arr[key]; at, dr, l = np.array(q['at']), np.array(q['dir']), q['length']; dr = dr / np.linalg.norm(dr); u = np.cross(dr, [0, 0, 1.]); u /= np.linalg.norm(u); v = np.cross(dr, u); a = ix['B_Spine1']; X = np.array([at + dr * t + u * h * x + v * h * y for t, h in ((.10, .006), (l, .017)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); X = (X - Bp[a]) @ BR[a]; c = X.mean(0)
    me = bpy.data.meshes.new(nm); me.from_pydata([tuple(x) for x in X - c], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); o = bpy.data.objects.new(nm, me); S.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; OB[nm] = (o, a, c); r = rb(o, 'ACTIVE', 'CONVEX_HULL', .5); go = GO
    for f in range(F0, go + 2): R, p = d['R'][f, a], d['p'][f, a]; o.location = Vector(p + R @ c); o.rotation_quaternion = Matrix(R.tolist()).to_quaternion(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    for f, on in ((F0, True), (go, True), (go + 1, False)): r.kinematic = on; r.keyframe_insert('kinematic', frame=f)
def link(kind, a, b, at, lim):                             # at: joint name; lim: degrees (x, y, z) both ways
    e = bpy.data.objects.new(f'{a}-{b}', None); S.collection.objects.link(e); f = GO; e.matrix_world = Matrix.Translation(Vector(d['p'][f, ix[at]])) @ Matrix(d['R'][f, ix[at]].tolist()).to_4x4(); w.constraints.objects.link(e); c = e.rigid_body_constraint; c.type = 'GENERIC' if kind == 'FREE' else kind; c.object1 = OB[a][0]; c.object2 = OB[b][0]; c.disable_collisions = True
    if kind == 'GENERIC':
        for x, (lo, hi) in zip('xyz', lim): setattr(c, f'use_limit_ang_{x}', True); setattr(c, f'limit_ang_{x}_lower', math.radians(lo)); setattr(c, f'limit_ang_{x}_upper', math.radians(hi)); setattr(c, f'use_limit_lin_{x}', True); setattr(c, f'limit_lin_{x}_lower', 0); setattr(c, f'limit_lin_{x}_upper', 0)
L = CFG['limits']; HOLD = link; link = (lambda k, *a: HOLD(k, *a) if k == 'FREE' or 'nolinks' not in TEST else None); link('GENERIC', 'pelvis', 'trunk', 'B_Spine1', L['spine']); link('GENERIC', 'pelvis', 'thighR', 'B_R_Thigh', L['hip']); link('GENERIC', 'pelvis', 'thighL', 'B_L_Thigh', L['hip']); link('GENERIC', 'thighL', 'bootL', 'B_L_Calf', L['knee']); link('GENERIC', 'armR', 'foreR', 'B_R_Forearm', L['elbow']); link('GENERIC', 'armL', 'foreL', 'B_L_Forearm', L['elbow'])
for a in ('Arrows', 'ArrowsFlank'): a in OB and link('FIXED', 'trunk', a, 'B_Spine1', 0)
for a, b in [] if 'nofree' in TEST else [x for x in CFG['through'] if x[0] in OB and x[1] in OB]: link('FREE', a, b, 'B_Pelvis', 0)
for i, k in enumerate(OB if 'nocoll' in TEST or 'nothing' in TEST else ()): OB[k][0].rigid_body.collision_collections = [j == i for j in range(20)]
if 'nothing' in TEST: bpy.data.objects['floor'].rigid_body.collision_collections = [j == 19 for j in range(20)]
S.frame_set(GO); bpy.context.view_layer.update()
from mathutils.bvhtree import BVHTree
def hull_overlap():
    dg = bpy.context.evaluated_depsgraph_get(); H = {}
    for k, (o, a, c) in OB.items(): M = np.array(o.evaluated_get(dg).matrix_world); H[k] = ([Vector(M[:3, :3] @ np.array(v.co) + M[:3, 3]) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    T = {k: BVHTree.FromPolygons(*h) for k, h in H.items()}; ks = list(H); lk = {frozenset((c.rigid_body_constraint.object1.name, c.rigid_body_constraint.object2.name)) for c in w.constraints.objects}
    return [(a, b) for i, a in enumerate(ks) for b in ks[i + 1:] if T[a].overlap(T[b]) and frozenset((a, b)) not in lk]
print('hulls inside each other at release that would push apart:', hull_overlap()); S.frame_set(F0); bpy.context.view_layer.update(); out = {k: [] for k in OB}
for f in range(F0, last + 1):
    S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for k, (o, a, c) in OB.items(): M = np.array(o.evaluated_get(dg).matrix_world); R = M[:3, :3]; R = R / np.linalg.norm(R, axis=0); out[k].append(np.c_[R, M[:3, 3] - R @ c])
if [x for x in TEST if not x.startswith('set=')]: print('TEST', TEST, 'speeds of the first frames', ' '.join(k + ':' + ','.join(f'{x:.1f}' for x in (np.linalg.norm(np.diff(np.array(v)[:8, :, 3], axis=0), axis=1) * 30)) for k, v in out.items()), flush=True); sys.exit()
np.savez(P / 'work/death_sim.npz', F0=F0, **{k: np.array(v) for k, v in out.items()}); print('SIM', last + 1, 'frames')
for k in OB: A = np.array(out[k]); sp = np.linalg.norm(np.diff(A[:, :, 3], axis=0), axis=1) * 30; print(f'{k:8s} ends at', A[-1, :, 3].round(2), 'z max', A[:, 2, 3].max().round(2), 'fastest m/s', sp.max().round(1), 'speed every 5th', sp[::5].round(1))
