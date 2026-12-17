"""Executioner step 1 (copy of rob_archdevil_claude clean_ad.py; part rules from RULES below, first run with
RULES unset labels only the body, horns and small head pieces and dumps every piece). Was: Archdevil step 1 (after rob_devil_claude clean_dv.py): Meshy Smart Topology -> the devil's clean frame (MM9 STAGE1DEMON
frame, floor -1.368), registered onto the devil's clean body (`base/clean_v1.blend`) by a similarity ICP on the bare
feet and hands (the masters were drawn on the devil's outline), welded; face attribute `part` by connected piece:
 1 body (largest piece), 2 horns, 3 belt and buckle, 4 pauldrons, 5 forearm chain rings, 6 front tabard,
 7 back tabard, 8 small head pieces (eyes, beard, teeth), 9 greaves, 10 calf chain rings, 11 tassets,
 12 tasset pendants.
Then a symmetric body as the devil's: head turned back to mirror symmetry (yaw/roll search over the neck), the
figure's right half (x < 0) kept and mirrored, small holes filled on closed pieces only (sheets stay open).
The donor armature (MM9 STAGE1DEMON) is imported as `MM9_Rig` at rest.
Args: <meshy glb> <mm9 true glb> <devil clean blend> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector, kdtree
MESHY, MM9, DEVIL, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
FLOOR = -1.368
OPEN_PARTS = (4, 6, 7, 11, 99)      # sheets stay open (parts_ex.py may override)
rep = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
# the devil's clean body: registration target
with bpy.data.libraries.load(DEVIL) as (src, dst):
    dst.objects = ['Body']
dv = dst.objects[0]
DP = np.array([v.co[:] for v in dv.data.vertices]) @ np.array(dv.matrix_world)[:3, :3].T + np.array(dv.matrix_world)[:3, 3]
dfp = np.zeros(len(dv.data.polygons), int); dv.data.attributes['part'].data.foreach_get('value', dfp)
dvp = np.zeros(len(DP), int)
for p in dv.data.polygons:
    for v in p.vertices: dvp[v] = dfp[p.index]
bpy.data.meshes.remove(dv.data)
bpy.ops.import_scene.gltf(filepath=MM9)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == 'ARMATURE'); arm.name = 'MM9_Rig'
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
for o in list(bpy.data.objects):
    if o.type == 'MESH': bpy.data.objects.remove(o, do_unlink=True)
exist = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=MESHY)
new = [o for o in bpy.data.objects if o not in exist]
body = next(o for o in new if o.type == 'MESH')
Mw = body.matrix_world.copy(); body.parent = None; body.matrix_world = Mw
for o in new:
    if o is not body: bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'; body.data.name = 'Body'
bpy.context.view_layer.objects.active = body
for o in bpy.data.objects: o.select_set(o is body)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = body.data; me.materials.clear()
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
co = np.array([v.co[:] for v in bm.verts])
comp = {}; pieces = []
for v in bm.verts:
    if v in comp: continue
    st = [v]; comp[v] = len(pieces); cur = [v]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in comp: comp[y] = len(pieces); st.append(y); cur.append(y)
    pieces.append(cur)
order = sorted(range(len(pieces)), key=lambda i: -len(pieces[i]))
main = order[0]
# ---- registration: initial (floor, x centre, hand span), then similarity ICP on feet and hands
zmin = co[:, 2].min()
xc = 0.5 * (co[:, 0].min() + co[:, 0].max())
s0 = np.abs(DP[:, 0]).max() / (0.5 * np.ptp(co[:, 0]))
X0 = (co - [xc, 0, zmin]) * s0 + [0, 0, FLOOR]
big = {i for i in order if len(pieces[i]) >= 300}      # Executioner: skin is split (torso+arms, legs, head, hands, feet)
ismain = np.array([comp[v] in big for v in bm.verts])


def regions(Q, skin):
    feet = Q[:, 2] < FLOOR + 0.11
    hands = (np.abs(Q[:, 0]) > 0.45) & (Q[:, 2] < 0.0)
    return skin & (feet | hands)


tgt = DP[regions(DP, dvp == 1)]
kd = kdtree.KDTree(len(tgt))
for i, p in enumerate(tgt): kd.insert(Vector(p), i)
kd.balance()
src_ids = np.nonzero(regions(X0, ismain))[0]
S = X0[src_ids]
R = np.eye(3); s = 1.0; t = np.zeros(3)
for it in range(40):
    Y = S @ (s * R).T + t
    nn = np.array([kd.find(Vector(p))[1] for p in Y]); d = np.linalg.norm(tgt[nn] - Y, axis=1)
    keep = d <= np.quantile(d, 0.8)
    A, B = S[keep], tgt[nn[keep]]
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb
    U, Sg, Vt = np.linalg.svd(B0.T @ A0)
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt; s = float((Sg * np.diag(D)).sum() / (A0 ** 2).sum()); t = mb - s * R @ ma
Y = S @ (s * R).T + t
nn = np.array([kd.find(Vector(p))[1] for p in Y]); d = np.linalg.norm(tgt[nn] - Y, axis=1)
ang = float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
rep['register'] = {'s0': round(float(s0), 4), 'icp_scale': round(s, 4), 'rot_deg': round(ang, 2), 't': np.round(t, 4).tolist(),
                   'n_src': int(len(S)), 'mean_mm': round(float(d.mean() * 1000), 1), 'p90_mm': round(float(np.quantile(d, 0.9) * 1000), 1)}
X = X0 @ (s * R).T + t
for v, p in zip(bm.verts, X): v.co = Vector(p)
co = X
# ---- labels in the devil frame
import importlib.util, os
_rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts_ex.py')
if os.path.exists(_rp):
    _sp = importlib.util.spec_from_file_location('parts_ex', _rp); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
    classify = _m.classify; OPEN_PARTS = getattr(_m, 'OPEN_PARTS', OPEN_PARTS)
else:
    def classify(is_main, c, lo, hi, n):
        if is_main: return 1
        if c[2] > 0.62: return 2 if n > 100 else 8
        if c[2] > 0.42 and abs(c[0]) < 0.05: return 8
        return 99
H = co[:, 2].max() - FLOOR
lab = {}; info = []
for i in order:
    Q = np.array([v.co[:] for v in pieces[i]])
    lo, hi = Q.min(0), Q.max(0); c = 0.5 * (lo + hi); n = len(pieces[i])
    L = classify(i == main, c, lo, hi, n)
    lab[i] = L
    info.append({'n': n, 'label': L, 'lo': lo.round(3).tolist(), 'hi': hi.round(3).tolist()})
rep['pieces'] = info
attr = bm.faces.layers.int.new('part')
for f in bm.faces:
    f.smooth = True; f[attr] = lab[comp[f.verts[0]]]
vpart = {v: lab[comp[v]] for v in bm.verts}
# ---- head symmetry (clean_dv.py): yaw/roll/x0 about the neck
zt = max(v.co.z for v in bm.verts if vpart[v] == 1)
Z1 = 0.558; Z0 = 0.424                       # the devil's neck band (clean_v1.json head_fix)
hv = [v for v in bm.verts if v.co.z > Z1 and vpart[v] in (1, 8)]
Hp = np.array([v.co[:] for v in hv])
neck = [v for v in bm.verts if abs(v.co.z - Z0) < 0.03 and vpart[v] == 1 and abs(v.co.x) < 0.2]
NC = np.array([v.co[:] for v in neck]).mean(0)
rng = np.random.default_rng(0)
Hs = Hp[rng.choice(len(Hp), min(1500, len(Hp)), replace=False)]


def turn(Q, yaw, roll, x0):
    c = np.array([x0, NC[1], Z0])
    cy, sy = np.cos(yaw), np.sin(yaw); cr, sr = np.cos(roll), np.sin(roll)
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]); Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    return (Q - c) @ (Ry @ Rz).T + c - [x0, 0, 0]


def score(Q):
    kd = kdtree.KDTree(len(Q))
    for i, p in enumerate(Q): kd.insert(Vector(p), i)
    kd.balance()
    return float(np.mean([kd.find(Vector((-p[0], p[1], p[2])))[2] for p in Q]))


best = (score(Hs), 0.0, 0.0, 0.0)
for yaw in np.radians(np.arange(-30, 31, 2)):
    for x0 in np.arange(-0.06, 0.061, 0.02):
        sc_ = score(turn(Hs, yaw, 0.0, x0))
        if sc_ < best[0]: best = (sc_, yaw, 0.0, x0)
for yaw in best[1] + np.radians(np.arange(-2, 2.1, 0.5)):
    for roll in np.radians(np.arange(-6, 6.1, 2)):
        for x0 in best[3] + np.arange(-0.02, 0.021, 0.005):
            sc_ = score(turn(Hs, yaw, roll, x0))
            if sc_ < best[0]: best = (sc_, yaw, roll, x0)
rep['head_fix'] = {'score0': round(score(Hs), 4), 'score': round(best[0], 4), 'yaw_deg': round(float(np.degrees(best[1])), 1),
                   'roll_deg': round(float(np.degrees(best[2])), 1), 'x0': round(float(best[3]), 3)}
for v in bm.verts:
    if vpart[v] not in (1, 2, 8) or v.co.z < Z0: continue
    w = float(np.clip((v.co.z - Z0) / (Z1 - Z0), 0, 1)); w = w * w * (3 - 2 * w)
    p = np.array(v.co[:])
    v.co = Vector(turn(p[None], best[1] * w, best[2] * w, best[3])[0] + [best[3] * (1 - w), 0, 0])
geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True, dist=1e-5)
for v in bm.verts:
    if abs(v.co.x) < 2e-4: v.co.x = 0
bmesh.ops.mirror(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), axis='X', merge_dist=2e-4)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
attr = bm.faces.layers.int['part']
bnd = [e for e in bm.edges if e.is_boundary]
seen = set(); filled = []
for e in bnd:
    if e in seen: continue
    st = [e]; seen.add(e); cur = [e]
    while st:
        x = st.pop()
        for v in x.verts:
            for y in v.link_edges:
                if y.is_boundary and y not in seen: seen.add(y); st.append(y); cur.append(y)
    part = cur[0].link_faces[0][attr]
    c = np.mean([v.co[:] for x in cur for v in x.verts], 0)
    if part in OPEN_PARTS or len(cur) > 40:
        filled.append(('open', len(cur), part, np.round(c, 3).tolist())); continue
    res = bmesh.ops.holes_fill(bm, edges=cur, sides=0)
    for f in res['faces']:
        f[attr] = part; f.smooth = True
    filled.append(('filled', len(cur), part, np.round(c, 3).tolist()))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
rep['holes'] = filled
bm.to_mesh(me); bm.free()
P = np.array([v.co[:] for v in me.vertices])
rep['bbox'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]
rep['verts'] = len(P); rep['faces'] = len(me.polygons)
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
rep['faces_by_part'] = {int(k): int((fp == k).sum()) for k in np.unique(fp)}
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('REGISTER', json.dumps(rep['register']))
print('PARTS', json.dumps(rep['faces_by_part']))
print('HEADFIX', json.dumps(rep['head_fix']), 'HOLES', [h[:3] for h in filled][:40])
print('BBOX', rep['bbox'], 'faces', rep['faces'])
