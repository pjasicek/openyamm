"""Audit lane F3 (2026-12-12): the torn gold bracers and the pinched elbows of the Horned Demon (audit
`rise_of_baa/audit_20261212/horned_demon/REVIEW.md` rows 1 and 2's elbow).

The Meshy forearm is one shell painted as a gold bracer from about t 0.45 to its end at t 1.12 (elbow 0 -> wrist 1).
The grafted MPFB claw hand's forearm stub runs inside it from t 0.35, but it is not inside everywhere: from t 0.5 to
0.8 it bulges out through the bracer's lower side (the loose flap and the spike), and from 0.8 to 1.1 it lies on the
bracer's own surface (z-fighting: the dark sawtooth notches and holes). Their weights differ too (the stub takes more
Hand_h at t 0.8), so motion opens more. Per side, on the textured blend (no new texels, no paid job):

1. the hand piece is cut by the plane t = `TH` across the axis (bmesh bisect, faces within `R_CUT` of the axis so
   the flap that stands out is taken too) and its stub above goes; its open ring sits inside the bracer;
2. every hand-piece vertex the bracer covers (a ray from the axis out through the vertex meets a body face within
   `R`) is pulled in round the axis to at least `MARGIN` under the bracer, so the stub can no longer reach the metal;
   a vertex whose ray misses (at the rim) tries again from `RIM_BACK` t further up, so nothing pokes through the
   rim's edge; past that nothing moves, and the bracer's rim stands over the wrist as a lip; below the rim (t
   `SPIKE_T`) a hand vertex standing more than `SPIKE` times its edge neighbours' mean radius out is brought back to
   that mean (the thin spike under the right bracer); then the bracer's open rim is drawn in to `RIM_GAP` off the
   hand (ray in towards the axis), the bracer above it following over `RIM_EASE` of t, so no dark gap shows under
   the lip (graft seam gate: no bare rim edge); before that the bracer's ragged end (t 1.10-1.14) is cut flat at
   `TE` (bisect), so the rim is one planar ring;
3. weights over the bracer and the stub are one smooth profile along the axis (t `W0`..`W1`, the mean row per
   `WBIN` bin, eased in over `WEASE`), so the stub moves with the bracer;
4. elbow: the body's UpperArm / Forearm_h / Forearm weights between t `E0` and `E1` are smoothed `EITER` times over
   the mesh edges (Laplacian, half step), which rounds the hard crease between upper arm and forearm.
Args: <in blend> <out blend> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, REP = args[:3]
TH = 0.80
R = 0.11
R_CUT = 0.20
RIM_BACK = (0.0, 0.01, 0.02)
TE = 1.08
MARGIN = 0.005
SPIKE_T, SPIKE = (1.04, 1.22), 1.12
RIM_GAP, RIM_EASE = 0.006, 0.08
W0, W1, WBIN, WEASE = 0.62, 1.10, 0.05, 0.10
E0, E1, EITER = -0.40, 0.35, 8
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
MW = np.array(body.matrix_world); MWi = np.linalg.inv(MW)
RM = np.array(rig.matrix_world)
J = {b.name: (RM @ np.r_[np.array(b.head_local), 1])[:3] for b in rig.data.bones}
rep = {'in': IN, 'TH': TH, 'MARGIN': MARGIN}
bm = bmesh.new(); bm.from_mesh(me)
hl = bm.faces.layers.int['hand']
dl = bm.verts.layers.deform.active
gname = {g.index: g.name for g in body.vertex_groups}
gidx = {g.name: g.index for g in body.vertex_groups}
Wp = lambda v: (MW @ np.r_[np.array(v.co[:]), 1])[:3]
FINGER = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Finger')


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


def region_faces(F, hand, t0, t1, rmax=None):
    rmax = rmax or R
    out = []
    for f in bm.faces:
        if (f[hl] == 1) != hand: continue
        cs = [cyl(Wp(v), F) for v in f.verts]
        if all(c[2] < rmax for c in cs) and any(t0 < c[0] < t1 for c in cs): out.append(f)
    return out


def weights(v):
    return {gname[g]: w for g, w in v[dl].items()}


def set_weights(v, names, row):
    row = np.array(row, float); row[row < 0.01] = 0
    if (row > 0).sum() > 4:
        keep = np.argsort(-row)[:4]; m_ = np.zeros_like(row); m_[keep] = row[keep]; row = m_
    row /= row.sum()
    for g in list(v[dl].keys()): del v[dl][g]
    for n, w in enumerate(row):
        if w > 0:
            if names[n] not in gidx:
                gidx[names[n]] = body.vertex_groups.new(name=names[n]).index; gname[gidx[names[n]]] = names[n]
            v[dl][gidx[names[n]]] = float(w)


def pull_stub(F, hv):
    """Every hand vertex the bracer covers (ray from the axis, or from RIM_BACK t further up at the rim) to at
    least MARGIN under it. Returns (moved, worst pull in m)."""
    A, ax, L, e1, e2 = F
    bf = region_faces(F, False, TH - 0.2, 1.4)
    vmap = {}; wv = []; tri = []
    for f in bf:
        ids = []
        for v in f.verts:
            if v not in vmap: vmap[v] = len(wv); wv.append(Vector(Wp(v)))
            ids.append(vmap[v])
        for k in range(1, len(ids) - 1): tri.append((ids[0], ids[k], ids[k + 1]))
    tree = BVHTree.FromPolygons(wv, tri)
    moved, worst = 0, 0.0
    for v in hv:
        p = Wp(v); t, th, r = cyl(p, F)
        if t < TH - 0.01 or r < 1e-4: continue
        dirn = (p - (A + ax * t * L)) / r
        rb = None
        for back in RIM_BACK:
            c2 = A + ax * (t - back) * L
            hit = tree.ray_cast(Vector(c2), Vector(dirn), R)
            if hit[0] is not None:
                rb = float(np.linalg.norm(np.array(hit[0]) - c2)); break
        if rb is None: continue
        if r > rb - MARGIN:
            rn = max(0.6 * rb, rb - MARGIN)
            worst = max(worst, r - rn)
            v.co = Vector((MWi @ np.r_[to_world(t, th, rn, F), 1])[:3]); moved += 1
    return moved, worst


for s in 'LR':
    F = frame(s); A, ax, L, e1, e2 = F
    info = {}
    # 1. cut the stub
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    hf = region_faces(F, True, -0.5, TH + 0.15, R_CUT)
    geom = list({v for f in hf for v in f.verts}) + list({e for f in hf for e in f.edges}) + hf
    co = Vector((MWi @ np.r_[A + ax * TH * L, 1])[:3]); no = MWi[:3, :3].T @ ax
    r1 = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=Vector(no / np.linalg.norm(no)),
                                clear_inner=True)
    info['hand_cut_new'] = len([g for g in r1['geom_cut'] if isinstance(g, bmesh.types.BMVert)])
    lone = [v for v in bm.verts if not v.link_faces]
    if lone: bmesh.ops.delete(bm, geom=lone, context='VERTS')
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    # 1b. the bracer's ragged end (t 1.10-1.14) is cut flat at TE: one planar rim ring
    bf0 = region_faces(F, False, TE - 0.15, 1.6)
    geom = list({v for f in bf0 for v in f.verts}) + list({e for f in bf0 for e in f.edges}) + bf0
    co = Vector((MWi @ np.r_[A + ax * TE * L, 1])[:3])
    r0 = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=Vector(no / np.linalg.norm(no)),
                                clear_outer=True)
    info['rim_cut_new'] = len([g for g in r0['geom_cut'] if isinstance(g, bmesh.types.BMVert)])
    lone = [v for v in bm.verts if not v.link_faces]
    if lone: bmesh.ops.delete(bm, geom=lone, context='VERTS')
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    # 2. pull the covered stub under the bracer
    hv = {v for f in region_faces(F, True, TH - 0.01, 1.3) for v in f.verts}
    moved, worst = pull_stub(F, hv)
    info['stub_pulled'] = moved; info['stub_pull_max_cm'] = round(worst * 100, 2)
    spikes = 0
    for v in [v for v in hv if v.is_valid and SPIKE_T[0] <= cyl(Wp(v), F)[0] <= SPIKE_T[1]]:
        t, th, r = cyl(Wp(v), F)
        nb = [cyl(Wp(e.other_vert(v)), F)[2] for e in v.link_edges]
        if nb and r > SPIKE * float(np.mean(nb)):
            v.co = Vector((MWi @ np.r_[to_world(t, th, float(np.mean(nb)), F), 1])[:3]); spikes += 1
    info['spikes_cut'] = spikes
    # 2c. the rim hugs the wrist: each open rim vertex of the bracer more than RIM_GAP off the hand (ray in towards
    # the axis) moves in to RIM_GAP; the bracer above it follows with a falloff over RIM_EASE of t
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    hf2 = [f for f in bm.faces if f[hl] == 1 and all(cyl(Wp(v), F)[2] < R for v in f.verts)
           and any(0.95 < cyl(Wp(v), F)[0] < 1.35 for v in f.verts)]
    vm2 = {}; wv2 = []; tri2 = []
    for f in hf2:
        ids = []
        for v in f.verts:
            if v not in vm2: vm2[v] = len(wv2); wv2.append(Vector(Wp(v)))
            ids.append(vm2[v])
        for k in range(1, len(ids) - 1): tri2.append((ids[0], ids[k], ids[k + 1]))
    htree = BVHTree.FromPolygons(wv2, tri2)
    rim = [v for v in bm.verts if v.is_boundary and v.link_faces and all(f[hl] == 0 for f in v.link_faces)
           and cyl(Wp(v), F)[2] < R and abs(cyl(Wp(v), F)[0] - TE) < 0.005]
    moves = []
    for v in rim:
        p = Wp(v); t, th, r = cyl(p, F)
        hit = htree.ray_cast(Vector(p), Vector(-(p - (A + ax * t * L)) / r), 0.04)
        if hit[0] is None: continue
        dgap = float(np.linalg.norm(np.array(hit[0]) - p))
        if dgap > RIM_GAP: moves.append((t, th, dgap - RIM_GAP))
    info['rim_vertices'] = len(rim); info['rim_tightened'] = len(moves)
    info['rim_move_max_cm'] = round(max([m[2] for m in moves], default=0) * 100, 2)
    if moves:
        mt = np.array([m[0] for m in moves]); mth = np.array([m[1] for m in moves]); md = np.array([m[2] for m in moves])
        trim = float(np.median([cyl(Wp(v), F)[0] for v in rim]))
        for v in bm.verts:
            if not v.link_faces or any(f[hl] == 1 for f in v.link_faces): continue
            t, th, r = cyl(Wp(v), F)
            if r > R or t < trim - RIM_EASE - 0.03: continue
            da = np.abs((mth - th + math.pi) % (2 * math.pi) - math.pi)
            w = np.exp(-(da / 0.35) ** 2)
            if w.sum() < 1e-3: continue
            dr = float((w * md).sum() / w.sum()) * min(1.0, float(w.max()) * 1.5)
            k = float(np.clip(1 - (trim - t) / RIM_EASE, 0, 1)); k = k * k * (3 - 2 * k)
            if dr * k > 1e-5:
                v.co = Vector((MWi @ np.r_[to_world(t, th, r - dr * k, F), 1])[:3])
        m2, w2 = pull_stub(F, {v for v in hv if v.is_valid})
        info['stub_pulled_after_rim'] = m2
    # 3. one weight profile over bracer and stub
    reg = [v for v in bm.verts if v.link_faces and cyl(Wp(v), F)[2] < R
           and W0 - WEASE <= cyl(Wp(v), F)[0] <= W1 + WEASE]
    reg = [v for v in reg if not any(any(k in n for k in FINGER) and w > 0.05 for n, w in weights(v).items())]
    ts = np.array([cyl(Wp(v), F)[0] for v in reg])
    names = sorted({n for v in reg for n in weights(v)})
    M = np.zeros((len(reg), len(names)))
    for k, v in enumerate(reg):
        for n, w in weights(v).items(): M[k, names.index(n)] = w
    M /= np.maximum(M.sum(1, keepdims=True), 1e-9)
    edges = np.arange(W0 - WEASE, W1 + WEASE + WBIN, WBIN); cen = 0.5 * (edges[1:] + edges[:-1])
    prof = np.array([M[(ts >= a_) & (ts < b_)].mean(0) if ((ts >= a_) & (ts < b_)).any() else np.full(len(names), np.nan)
                     for a_, b_ in zip(edges[:-1], edges[1:])])
    ok = ~np.isnan(prof[:, 0]); cen, prof = cen[ok], prof[ok]
    for k, v in enumerate(reg):
        t = ts[k]
        row = np.array([np.interp(t, cen, prof[:, n]) for n in range(len(names))])
        w_in = 1.0 if W0 <= t <= W1 else max(0.0, 1 - min(abs(t - W0), abs(t - W1)) / WEASE)
        w_in = w_in * w_in * (3 - 2 * w_in)
        set_weights(v, names, (1 - w_in) * M[k] + w_in * row)
    info['weights_profile_vertices'] = len(reg)
    info['profile'] = {f'{c:.2f}': {names[n]: round(float(p[n]), 2) for n in range(len(names)) if p[n] > 0.02}
                       for c, p in zip(cen, prof)}
    # 4. elbow weight smoothing (body only, arm bones only)
    arm = [f'Bip01 {s} UpperArm', f'Bip01 {s} Forearm_h', f'Bip01 {s} Forearm']
    ev = [v for v in bm.verts if v.link_faces and not any(f[hl] == 1 for f in v.link_faces)
          and cyl(Wp(v), F)[2] < 0.14 and E0 <= cyl(Wp(v), F)[0] <= E1
          and sum(w for n, w in weights(v).items() if n in arm) > 0.95]
    es = set(ev)
    cur = {v: np.array([weights(v).get(n, 0.0) for n in arm]) for v in ev}
    for _ in range(EITER):
        nxt = {}
        for v in ev:
            nb = [e.other_vert(v) for e in v.link_edges]
            nb = [cur[u] if u in es else np.array([weights(u).get(n, 0.0) for n in arm]) for u in nb]
            avg = np.mean(nb, 0) if nb else cur[v]
            nxt[v] = 0.5 * cur[v] + 0.5 * avg
        cur = nxt
    for v in ev:
        set_weights(v, arm, cur[v])
    info['elbow_smoothed'] = len(ev)
    rep[s] = info
    print('BRACER', s, json.dumps({k: v for k, v in info.items() if k != 'profile'}))
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('WROTE', OUT)
