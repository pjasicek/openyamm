"""Audit lane F3 (2026-12-12): the left wrist of the swapped hand does not meet the sleeve cuff (audit
`rise_of_baa/audit_20261212/winged_priest/REVIEW.md` row 1: jagged torn flaps at the cuff edge, the hand showing
through them).

The base Cleric's sleeve (part of the body piece) ends in a sawtooth of reduced triangles between t 0.97 and 1.03
(elbow 0 -> wrist 1). The right hand piece fits under it; the mirrored right hand that `swap_left_hand.py` fitted to
the left wrist sits a few millimetres off the old fist's line, so on the left the hand cuts through the sawtooth and
shows through its gaps. Per side (both, so the two cuffs match), on the textured blend (no new texels, no paid job):

1. the sleeve (body-piece faces within `R` of the forearm axis) is cut by the plane t = `TB` across the axis (bmesh
   bisect, UVs and weights interpolated) and the sawtooth past it goes: the cuff ends in one clean ring;
2. every hand-piece vertex the sleeve covers (a ray from the axis out through it meets a sleeve face) is pulled in
   round the axis to at least `MARGIN` under the sleeve, so the stub never reaches the cloth;
3. weights over the cuff and the stub are one smooth profile along the axis (t `W0`..`W1`, the mean row per `WBIN`
   bin, eased over `WEASE`), so the hand cannot swing out through the cuff in motion.
The hand piece is the loose part round the hand bone (connectivity), the rest is the body; its faces get the face
attribute `hand` = 1 (export_body.py does not export attributes) so a dump can tell the pieces apart, and
`seam_tone.py` can repaint the hand's formerly covered (sleeve-blue) wrist texels as skin.
Args: <in blend> <out blend> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, REP = args[:3]
TB = 0.99
R = 0.07
MARGIN = 0.003
W0, W1, WBIN, WEASE = 0.80, 1.04, 0.04, 0.08
SIDES = (('L', 'LeftForeArm', 'LeftHand'), ('R', 'RightForeArm', 'RightHand'))
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = body.data
MW = np.array(body.matrix_world); MWi = np.linalg.inv(MW)
RM = np.array(rig.matrix_world)
J = {b.name: (RM @ np.r_[np.array(b.head_local), 1])[:3] for b in rig.data.bones}
rep = {'in': IN, 'TB': TB, 'MARGIN': MARGIN}
if 'hand' not in me.attributes:
    me.attributes.new('hand', 'INT', 'FACE')
bm = bmesh.new(); bm.from_mesh(me)
hl = bm.faces.layers.int['hand']
dl = bm.verts.layers.deform.active
gname = {g.index: g.name for g in body.vertex_groups}
gidx = {g.name: g.index for g in body.vertex_groups}
Wp = lambda v: (MW @ np.r_[np.array(v.co[:]), 1])[:3]


def frame(fa, ha):
    A = J[fa]; B = J[ha]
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


def hand_piece(F):
    """Faces of the loose part that holds the most vertices near the palm (t 1.15-1.35, near the axis)."""
    bm.verts.ensure_lookup_table()
    near = [v for v in bm.verts if v.link_faces and 1.15 < cyl(Wp(v), F)[0] < 1.35 and cyl(Wp(v), F)[2] < 0.05]
    seen, best = set(), set()
    for v0 in near:
        if v0 in seen: continue
        comp, stack = set(), [v0]
        while stack:
            v = stack.pop()
            if v in comp: continue
            comp.add(v)
            stack.extend(e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in comp)
        seen |= comp
        if len(comp & set(near)) > len(best & set(near)): best = comp
    return {f for v in best for f in v.link_faces}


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


for s, fa, ha in SIDES:
    F = frame(fa, ha); A, ax, L, e1, e2 = F
    info = {}
    hand = hand_piece(F)
    info['hand_faces'] = len(hand)
    for f in hand: f[hl] = 1
    # 1. sleeve cut
    bm.faces.ensure_lookup_table()
    sf = [f for f in bm.faces if f not in hand
          and all(cyl(Wp(v), F)[2] < R for v in f.verts) and any(TB - 0.15 < cyl(Wp(v), F)[0] < 1.6 for v in f.verts)]
    geom = list({v for f in sf for v in f.verts}) + list({e for f in sf for e in f.edges}) + sf
    co = Vector((MWi @ np.r_[A + ax * TB * L, 1])[:3]); no = MWi[:3, :3].T @ ax
    r1 = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=Vector(no / np.linalg.norm(no)),
                                clear_outer=True)
    info['sleeve_cut_new'] = len([g for g in r1['geom_cut'] if isinstance(g, bmesh.types.BMVert)])
    lone = [v for v in bm.verts if not v.link_faces]
    if lone: bmesh.ops.delete(bm, geom=lone, context='VERTS')
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    hand = {f for f in hand if f.is_valid}
    # 2. pull the covered stub under the sleeve
    sf = [f for f in bm.faces if f not in hand and all(cyl(Wp(v), F)[2] < R for v in f.verts)
          and any(0.5 < cyl(Wp(v), F)[0] < TB + 0.01 for v in f.verts)]
    vmap = {}; wv = []; tri = []
    for f in sf:
        ids = []
        for v in f.verts:
            if v not in vmap: vmap[v] = len(wv); wv.append(Vector(Wp(v)))
            ids.append(vmap[v])
        for k in range(1, len(ids) - 1): tri.append((ids[0], ids[k], ids[k + 1]))
    tree = BVHTree.FromPolygons(wv, tri)
    hv = {v for f in hand for v in f.verts}
    moved, worst = 0, 0.0
    for v in hv:
        p = Wp(v); t, th, r = cyl(p, F)
        if t > TB + 0.005 or r < 1e-4: continue
        c = A + ax * t * L
        hit = tree.ray_cast(Vector(c), Vector((p - c) / r), R)
        if hit[0] is None: continue
        rb = float(np.linalg.norm(np.array(hit[0]) - c))
        if r > rb - MARGIN:
            rn = max(0.5 * rb, rb - MARGIN); worst = max(worst, r - rn)
            v.co = Vector((MWi @ np.r_[to_world(t, th, rn, F), 1])[:3]); moved += 1
    info['stub_pulled'] = moved; info['stub_pull_max_cm'] = round(worst * 100, 2)
    # 3. one weight profile over cuff and stub
    reg = [v for v in hv | {v for f in sf for v in f.verts}
           if cyl(Wp(v), F)[2] < R and W0 - WEASE <= cyl(Wp(v), F)[0] <= W1 + WEASE]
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
    rep[s] = info
    print('CUFF', s, json.dumps({k: v for k, v in info.items() if k != 'profile'}))
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('WROTE', OUT)
