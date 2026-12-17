"""Audit lane F3 (2026-12-12): refit the Archdevil's forearm chain rings (part 5; audit row 2: open C-shapes with sharp
ends, one standing 3-5 cm off the forearm). Run after forearm_bridge_ad.py (the forearm is one skin tube again).

Per ring piece (connected part-5 faces), in the forearm's cylinder frame (elbow t 0 -> wrist t 1, angle round the
axis, radius):
1. flat rings (t extent under `SPIRAL_T`) are turned square to the axis (the tilt fitted as t = a + b cos + c sin of
   the angle is taken out) and set at `T_WRIST` (pieces past t 0.8: the two wrist rings, the hand ring moved back
   onto the wrist) or keep their mean t; the spiral keeps its t;
2. the open C is closed: angles are stretched round the axis so the largest gap (under `MAX_GAP` deg) shuts;
3. the ring is shrink-wrapped: each vertex's depth above the ring's own inner face (its radius minus the least radius
   of it and its `NB` nearest ring neighbours: its cross-section) is kept, and the inner face sits `OFF` (6 mm) off the skin
   (the skin's radius from a ray out of the axis at the vertex's new t and angle, the farthest skin hit within 15 cm);
4. weights: every vertex of the ring takes one row, the mean skin row (part 1, normalised) over the ring's t span,
   so each ring moves as one piece with the skin under it (no hand share past the forearm's own profile).
UVs are kept (the closing stretches the ring's texels by at most 360 / (360 - gap)).
Args: <in blend> <out blend> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

IN, OUT, REP = sys.argv[sys.argv.index('--') + 1:][:3]
PART = 5
SPIRAL_T = 0.20
T_WRIST = {1: 0.955, 0: 0.885}      # the hand ring (mean t > 1.0) and the wrist ring (0.8 < t <= 1.0)
MAX_GAP = 70.0
NB = 3
OFF = 0.006
R = 0.14
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
MW = np.array(body.matrix_world); MWi = np.linalg.inv(MW)
RM = np.array(rig.matrix_world)
J = {b.name: (RM @ np.r_[np.array(b.head_local), 1])[:3] for b in rig.data.bones}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
pl = bm.faces.layers.int['part']
dl = bm.verts.layers.deform.active
gname = {g.index: g.name for g in body.vertex_groups}
Wp = lambda v: (MW @ np.r_[np.array(v.co[:]), 1])[:3]
rep = {'in': IN}


def frame(s):
    A = J[f'Bip01 {s} Forearm']; B = J[f'Bip01 {s} Hand']
    d = B - A; L = np.linalg.norm(d); ax = d / L
    e1 = np.cross(ax, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    return A, ax, L, e1, e2


def cyl(p, F):
    A, ax, L, e1, e2 = F
    x = p - A
    return float(x @ ax / L), math.atan2(float(x @ e2), float(x @ e1)), math.hypot(float(x @ e1), float(x @ e2))


def to_world(t, th, r, F):
    A, ax, L, e1, e2 = F
    return A + ax * t * L + (math.cos(th) * e1 + math.sin(th) * e2) * r


# skin BVH (world)
skin_f = [f for f in bm.faces if f[pl] == 1]
vm = {}; wv = []; tris = []
for f in skin_f:
    ids = []
    for v in f.verts:
        if v not in vm: vm[v] = len(wv); wv.append(Vector(Wp(v)))
        ids.append(vm[v])
    for k in range(1, len(ids) - 1): tris.append((ids[0], ids[k], ids[k + 1]))
tree = BVHTree.FromPolygons(wv, tris)
skin_v = list(vm)


def skin_r(t, th, F):
    A, ax, L, e1, e2 = F
    o = A + ax * t * L
    d = Vector(math.cos(th) * e1 + math.sin(th) * e2)
    best = None; start = Vector(o); left = 0.15
    while left > 0:
        hit = tree.ray_cast(start, d, left)
        if hit[0] is None: break
        dist = float((hit[0] - Vector(o)).length)
        best = dist
        start = hit[0] + d * 1e-4; left = 0.15 - dist - 1e-4
    return best


# ring pieces
ring_f = [f for f in bm.faces if f[pl] == PART]
par = {}
def find(x):
    while par[x] != x:
        par[x] = par[par[x]]; x = par[x]
    return x
for f in ring_f:
    for v in f.verts: par.setdefault(v.index, v.index)
for f in ring_f:
    ids = [v.index for v in f.verts]
    for i in ids[1:]:
        a, b = find(ids[0]), find(i)
        if a != b: par[a] = b
comps = {}
for i in par: comps.setdefault(find(i), []).append(bm.verts[i])
pieces = []
for vs in comps.values():
    P0 = np.array([Wp(v) for v in vs])
    s = 'L' if P0[:, 0].mean() > 0 else 'R'
    F = frame(s)
    C = np.array([cyl(p, F) for p in P0])
    if C[:, 2].mean() > 0.12 or not (-0.2 < C[:, 0].mean() < 1.3): continue   # not a forearm ring
    pieces.append((s, vs, P0, C, F))
for s, vs, P0, C, F in sorted(pieces, key=lambda x: (x[0], x[3][:, 0].mean())):
    t, th, r = C[:, 0].copy(), C[:, 1].copy(), C[:, 2].copy()
    info = {'side': s, 'vertices': len(vs), 't_mean': round(float(t.mean()), 3),
            't_span': [round(float(t.min()), 3), round(float(t.max()), 3)]}
    spiral = (t.max() - t.min()) > SPIRAL_T
    # 1. square to the axis
    if not spiral:
        X = np.c_[np.ones(len(t)), np.cos(th), np.sin(th)]
        coef = np.linalg.lstsq(X, t, rcond=None)[0]
        tilt = math.degrees(math.atan2(math.hypot(coef[1], coef[2]) * F[2], float(np.median(r))))
        tc = coef[0]
        if tc > 0.8: tc = T_WRIST[1] if tc > 1.0 else T_WRIST[0]
        t = tc + (t - X @ coef)
        info['tilt_deg'] = round(tilt, 1); info['t_new'] = round(float(tc), 3)
    # 2. close the C
    order = np.argsort(th); ths = th[order]
    gaps = np.diff(np.r_[ths, ths[0] + 2 * math.pi]); g = int(np.argmax(gaps)); gap = float(gaps[g])
    info['gap_deg'] = round(math.degrees(gap), 1)
    if math.degrees(gap) < MAX_GAP:
        th0 = ths[(g + 1) % len(ths)]
        u = (th - th0) % (2 * math.pi)
        th = th0 + u * (2 * math.pi) / (2 * math.pi - gap)
        info['closed'] = True
    # 3. shrink-wrap
    d2 = np.linalg.norm(P0[:, None, :] - P0[None, :, :], axis=2)
    nb = np.argsort(d2, axis=1)[:, :NB + 1]
    depth = np.clip(r - r[nb].min(1), 0, 0.03)
    newr = np.empty(len(vs)); miss = 0
    for k in range(len(vs)):
        sr = skin_r(t[k], th[k], F)
        if sr is None:
            sr = r[k] - depth[k] - OFF; miss += 1
        newr[k] = sr + OFF + depth[k]
    info['ray_miss'] = miss
    info['radius_change_cm'] = [round(float((newr - r).min() * 100), 2), round(float((newr - r).max() * 100), 2)]
    for k, v in enumerate(vs):
        v.co = Vector((MWi @ np.r_[to_world(t[k], th[k], newr[k], F), 1])[:3])
    # 4. one weight row: the mean skin row over the ring's t span
    t0, t1 = float(t.min()) - 0.02, float(t.max()) + 0.02
    rows = {}
    n = 0
    for v in skin_v:
        tv, _, rv = cyl(Wp(v), F)
        if not (t0 <= tv <= t1 and rv < R): continue
        ws = {gname[gi]: w for gi, w in v[dl].items() if w > 0}
        tot = sum(ws.values())
        if tot <= 0: continue
        for nm_, w in ws.items(): rows[nm_] = rows.get(nm_, 0.0) + w / tot
        n += 1
    if n:
        row = {k_: w / n for k_, w in rows.items() if w / n >= 0.02}
        top = dict(sorted(row.items(), key=lambda kv: -kv[1])[:4]); tot = sum(top.values())
        gidx = {g.name: g.index for g in body.vertex_groups}
        for v in vs:
            for gi in list(v[dl].keys()): del v[dl][gi]
            for nm_, w in top.items(): v[dl][gidx[nm_]] = w / tot
        info['weights'] = {k_: round(w / tot, 3) for k_, w in top.items()}
    info['skin_rows'] = n
    rep.setdefault(s, []).append(info)
    print('RING', s, json.dumps(info))
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('WROTE', OUT)
