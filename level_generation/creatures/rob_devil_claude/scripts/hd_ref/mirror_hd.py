"""Horned Demon step 2: symmetric body. Shift y so the chest sits over MM9's spine, centre the tail on x=0 band by band
(it hangs ~1-2 cm to +x), keep the figure's right half (x < 0: the leg under the body, the less turned arm) and mirror it,
fill the closed-surface holes (mouth slits, chest pin hole, under the right pauldron), pauldron plates stay open.
Args: <clean blend> <out blend> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector
SRC, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
rep = {}
bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects['Body']; me = body.data
bm = bmesh.new(); bm.from_mesh(me)
attr = bm.faces.layers.int['part']
vpart = {}
for f in bm.faces:
    for v in f.verts: vpart[v] = max(vpart.get(v, 0), f[attr])
co = np.array([v.co[:] for v in bm.verts])
# chest centre at z 0.3..0.6 (part 1, |x| < 0.15)
m = np.array([vpart.get(v, 0) == 1 for v in bm.verts]) & (np.abs(co[:, 0]) < 0.15) & (co[:, 2] > 0.3) & (co[:, 2] < 0.6)
yc = 0.5 * (co[m, 1].min() + co[m, 1].max())
DY = 0.028 - yc
rep['dy'] = float(DY)
# tail: band centres (part 2, y > 0.14 before the shift)
tail = [v for v in bm.verts if vpart.get(v, 0) == 2 and v.co.y > 0.10]
tz = np.array([v.co.z for v in tail]); tx = np.array([v.co.x for v in tail])
bands = {}
for v in tail:
    k = int(round(v.co.z / 0.05))
    bands.setdefault(k, []).append(v.co.x)
cen = {k: 0.5 * (min(xs) + max(xs)) for k, xs in bands.items()}
rep['tail_centres'] = {str(k * 0.05): round(c, 3) for k, c in sorted(cen.items())}
for v in tail:
    k = int(round(v.co.z / 0.05))
    w = np.clip((v.co.y - 0.10) / 0.08, 0, 1)
    v.co.x -= w * cen[k]
for v in bm.verts:
    v.co.y += DY
# head: the three-quarter master turned it; find the yaw/roll (about a vertical axis through the neck) that makes the
# head mirror-symmetric about x = 0, and turn it back with a blend over the neck
from mathutils import kdtree
Z0, Z1 = 0.60, 0.80
hv = [v for v in bm.verts if v.co.z > Z1 and vpart.get(v, 0) == 1]
H = np.array([v.co[:] for v in hv])
neck = [v for v in bm.verts if abs(v.co.z - 0.66) < 0.03 and vpart.get(v, 0) == 1 and abs(v.co.x) < 0.2]
NC = np.array([v.co[:] for v in neck]).mean(0)
rng = np.random.default_rng(0)
Hs = H[rng.choice(len(H), min(1500, len(H)), replace=False)]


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
for yaw in np.radians(np.arange(-40, 41, 2)):
    for x0 in np.arange(-0.08, 0.081, 0.02):
        s = score(turn(Hs, yaw, 0.0, x0))
        if s < best[0]: best = (s, yaw, 0.0, x0)
for yaw in best[1] + np.radians(np.arange(-2, 2.1, 0.5)):
    for roll in np.radians(np.arange(-8, 8.1, 2)):
        for x0 in best[3] + np.arange(-0.02, 0.021, 0.005):
            s = score(turn(Hs, yaw, roll, x0))
            if s < best[0]: best = (s, yaw, roll, x0)
rep['head_fix'] = {'score0': round(score(Hs), 4), 'score': round(best[0], 4), 'yaw_deg': round(float(np.degrees(best[1])), 1),
                   'roll_deg': round(float(np.degrees(best[2])), 1), 'x0': round(float(best[3]), 3)}
for v in bm.verts:
    if vpart.get(v, 0) not in (1, 4) or v.co.z < Z0: continue
    w = float(np.clip((v.co.z - Z0) / (Z1 - Z0), 0, 1)); w = w * w * (3 - 2 * w)
    p = np.array(v.co[:])
    q = turn(p[None], best[1] * w, best[2] * w, best[3])[0] + [best[3] * (1 - w), 0, 0]
    v.co = Vector(q)
geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=True, dist=1e-5)
for v in bm.verts:
    if abs(v.co.x) < 2e-4: v.co.x = 0
bmesh.ops.mirror(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), axis='X', merge_dist=2e-4)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
# holes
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
    if part == 3 or len(cur) > 80:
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
rep['verts'] = len(P); rep['faces'] = len(me.polygons)
rep['bbox'] = [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('MIRROR ' + json.dumps({k: v for k, v in rep.items() if k != 'tail_centres'}))
