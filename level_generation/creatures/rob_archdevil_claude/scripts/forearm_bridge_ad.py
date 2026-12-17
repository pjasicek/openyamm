"""Audit lane F3 (2026-12-12): join the Archdevil's grafted forearm (a copy of the devil's wrist_bridge_dv.py with
the Archdevil's planes). The Archdevil's own forearm (Meshy body, hand == 0) ends at t ~0.62 (elbow 0 -> wrist 1) in
a ragged open rim, and the devil's hand piece (hand == 1) starts at t ~0.58 with a capped stub; nothing joins them,
and the forearm chain spiral was the only thing over the gap (audit row 2: the rings stand off the arm, the gap
shows through). Per side, on the textured blend (no new texels, no paid job):

1. the body's forearm is cut by the plane t = `TB` across the axis (bmesh bisect) and everything past it goes;
2. the hand piece is cut by t = `TH` and its stub above the plane goes (the cap inside the forearm);
3. a zipper band of triangles joins the two planar rings by angle round the axis (band faces take the hand piece's
   face data and UVs next to their hand-ring edge, body corners `UVK` of the way to that face's centroid);
4. weights over the join become one smooth profile along the axis (per-bone mean rows by `WBIN` t bins between `W0`
   and `W1`, eased in over `WEASE`).
The body's forearm is whole only up to t ~0.40 (from there to its end the Meshy spiral chain stood in for the skin),
so `TB` sits there, and the hand piece's own forearm (t `TH` .. `TS`) is stretched up the axis to start `GAP` past
`TB`, its radius tapered per angle from the body ring's at the top to its own at `TS` (smoothstep); the band is then
a short straight continuation (`MATCH` of the way at the ring). Only skin (part 1) is cut; the chain rings (part 5) are refitted afterwards by ring_fix_ad.py.
Args: <in blend> <out blend> <report json> [TB TH]"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, REP = args[:3]
TB = float(args[3]) if len(args) > 3 else 0.38
TH = float(args[4]) if len(args) > 4 else 0.66
TS, GAP = 0.90, 0.02
R = 0.10
UVK = 0.5
MATCH = 1.0
W0, W1, WBIN, WEASE = 0.28, 0.92, 0.05, 0.10
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
MW = np.array(body.matrix_world); MWi = np.linalg.inv(MW)
RM = np.array(rig.matrix_world)
J = {b.name: (RM @ np.r_[np.array(b.head_local), 1])[:3] for b in rig.data.bones}
rep = {'in': IN, 'TB': TB, 'TH': TH}
bm = bmesh.new(); bm.from_mesh(me)
hl = bm.faces.layers.int['hand']; pl = bm.faces.layers.int['part']
uvl = bm.loops.layers.uv['UVMap']
other_uv = [bm.loops.layers.uv[n] for n in bm.loops.layers.uv.keys() if n != 'UVMap']
dl = bm.verts.layers.deform.active
gname = {g.index: g.name for g in body.vertex_groups}
gidx = {g.name: g.index for g in body.vertex_groups}
Wp = lambda v: (MW @ np.r_[np.array(v.co[:]), 1])[:3]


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


def region_faces(F, hand, t0, t1):
    out = []
    for f in bm.faces:
        if (f[hl] == 1) != hand: continue
        if f[pl] != 1: continue                       # skin only (rings are part 5)
        cs = [cyl(Wp(v), F) for v in f.verts]
        if all(c[2] < R for c in cs) and any(t0 < c[0] < t1 for c in cs): out.append(f)
    return out


def plane_world_to_local(F, t):
    A, ax, L, e1, e2 = F
    co = (MWi @ np.r_[A + ax * t * L, 1])[:3]
    no = MWi[:3, :3].T @ ax       # normals transform by the inverse transpose; MW is a similarity here
    return Vector(co), Vector(no / np.linalg.norm(no))


def ring_on_plane(F, t, hand):
    vs = set()
    for e in bm.edges:
        if not e.is_boundary: continue
        f = e.link_faces[0]
        if (f[hl] == 1) != hand: continue
        cs = [cyl(Wp(v), F) for v in e.verts]
        if all(abs(c[0] - t) < 2e-3 and c[2] < R for c in cs): vs.update(e.verts)
    return list(vs)


for s in 'LR':
    F = frame(s)
    info = {}
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    # 1. body: cut at TB, drop past it
    bf = region_faces(F, False, TB - 0.15, 1.6)
    geom = list({v for f in bf for v in f.verts}) + list({e for f in bf for e in f.edges}) + bf
    co, no = plane_world_to_local(F, TB)
    r1 = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
    info['body_cut_new'] = len([g for g in r1['geom_cut'] if isinstance(g, bmesh.types.BMVert)])
    # 2. hand: cut at TH, drop the stub above it
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    hf = region_faces(F, True, -0.5, TH + 0.15)
    geom = list({v for f in hf for v in f.verts}) + list({e for f in hf for e in f.edges}) + hf
    co, no = plane_world_to_local(F, TH)
    r2 = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_inner=True)
    info['hand_cut_new'] = len([g for g in r2['geom_cut'] if isinstance(g, bmesh.types.BMVert)])
    lone = [v for v in bm.verts if not v.link_faces]
    if lone: bmesh.ops.delete(bm, geom=lone, context='VERTS')
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    bv = ring_on_plane(F, TB, False); hv = ring_on_plane(F, TH, True)
    info['body_ring'] = len(bv); info['hand_ring'] = len(hv)
    assert len(bv) >= 6 and len(hv) >= 6, (s, len(bv), len(hv))
    # radius match: the hand ring onto the body ring's radius per angle
    bcyl = sorted((cyl(Wp(v), F)[1], cyl(Wp(v), F)[2]) for v in bv)
    ths = np.array([x[0] for x in bcyl]); rs = np.array([x[1] for x in bcyl])
    ths2 = np.r_[ths[-1] - 2 * math.pi, ths, ths[0] + 2 * math.pi]; rs2 = np.r_[rs[-1], rs, rs[0]]
    # stretch the hand piece's forearm up to the body ring, radius tapered per angle
    hcyl = sorted((cyl(Wp(v), F)[1], cyl(Wp(v), F)[2]) for v in hv)
    hth = np.array([x[0] for x in hcyl]); hrs = np.array([x[1] for x in hcyl])
    hth2 = np.r_[hth[-1] - 2 * math.pi, hth, hth[0] + 2 * math.pi]; hrs2 = np.r_[hrs[-1], hrs, hrs[0]]
    fing = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Finger')
    sv = [v for v in bm.verts if v.link_faces and all(f[hl] == 1 for f in v.link_faces)
          and TH - 1e-4 <= cyl(Wp(v), F)[0] <= TS and cyl(Wp(v), F)[2] < R
          and not any(any(k in gname[g] for k in fing) and w > 0.05 for g, w in v[dl].items())]
    for v in sv:
        t, th, r = cyl(Wp(v), F)
        u = min(1.0, max(0.0, (t - TH) / (TS - TH)))
        tn = TB + GAP + u * (TS - TB - GAP)
        k = float(np.interp(th, ths2, rs2)) / max(float(np.interp(th, hth2, hrs2)), 1e-4)
        sm = 1 - u * u * (3 - 2 * u)
        v.co = Vector((MWi @ np.r_[to_world(tn, th, r * (1 + (k - 1) * sm), F), 1])[:3])
    info['stretched'] = len(sv)
    hr = []
    for v in hv:
        t, th, r = cyl(Wp(v), F)
        rb = float(np.interp(th, ths2, rs2)); hr.append((r, rb))
        rn = r + MATCH * (rb - r)
        v.co = Vector((MWi @ np.r_[to_world(t, th, rn, F), 1])[:3])
    info['ring_r_cm'] = {'body': [round(float(rs.min()) * 100, 2), round(float(rs.max()) * 100, 2)],
                         'hand_before': [round(min(x[0] for x in hr) * 100, 2), round(max(x[0] for x in hr) * 100, 2)]}
    # 3. zipper
    bo = sorted(bv, key=lambda v: cyl(Wp(v), F)[1]); ho = sorted(hv, key=lambda v: cyl(Wp(v), F)[1])
    tb = [cyl(Wp(v), F)[1] for v in bo]; tt = [cyl(Wp(v), F)[1] for v in ho]
    hset = set(hv)
    hedge = {}
    for e in bm.edges:
        if e.is_boundary and e.verts[0] in hset and e.verts[1] in hset: hedge[frozenset(e.verts)] = e.link_faces[0]

    def uv_of(f, v):
        for lp in f.loops:
            if lp.vert is v: return Vector(lp[uvl].uv)

    def cuv(f):
        return sum((Vector(lp[uvl].uv) for lp in f.loops), Vector((0, 0))) / len(f.loops)

    def face_for(v, w=None):
        if w is not None and frozenset((v, w)) in hedge: return hedge[frozenset((v, w))]
        for k, f in hedge.items():
            if v in k: return f
        return next(f for f in v.link_faces if f[hl] == 1)
    nb, nh = len(bo), len(ho)
    ub = lambda k: tb[k % nb] + 2 * math.pi * (k // nb)
    uh = lambda k: tt[k % nh] + 2 * math.pi * (k // nh)
    i = j = 0; tris = []
    while i < nb or j < nh:
        if j >= nh or (i < nb and ub(i + 1) <= uh(j + 1)):
            tris.append(('b', bo[i % nb], bo[(i + 1) % nb], ho[j % nh])); i += 1
        else:
            tris.append(('h', ho[j % nh], ho[(j + 1) % nh], bo[i % nb])); j += 1
    newf, skipped, nonadj = 0, 0, 0
    A, ax, L, e1, e2 = F
    for kind, a, b, c in tris:
        vs = [a, b, c]
        if len(set(vs)) < 3 or bm.faces.get(vs) is not None:
            skipped += 1; continue
        if kind == 'h':
            f0 = face_for(a, b)
            if frozenset((a, b)) not in hedge: nonadj += 1
            su = {a: uv_of(f0, a), b: uv_of(f0, b)}
            near = a if np.linalg.norm(Wp(c) - Wp(a)) < np.linalg.norm(Wp(c) - Wp(b)) else b
            su[c] = su[near] + UVK * (cuv(f0) - su[near])
        else:
            f0 = face_for(c); u0 = uv_of(f0, c); cu = cuv(f0)
            su = {c: u0, a: u0 + UVK * (cu - u0), b: u0 + UVK * (cu - u0)}
            oth = [u for u in f0.verts if u in hset and u is not c]
            if oth: su[b] = su[b] + 0.25 * (uv_of(f0, oth[0]) - u0)
        try:
            nf = bm.faces.new(vs)
        except ValueError:
            skipped += 1; continue
        # face data by hand (BMFace.copy_from invalidates the new face's wrapper in Blender 5.3)
        nf.material_index = f0.material_index; nf.smooth = True
        for lay in bm.faces.layers.int.values(): nf[lay] = f0[lay]
        for lp in nf.loops:
            lp[uvl].uv = su[lp.vert]
            src = next((l2 for l2 in f0.loops if l2.vert is lp.vert), f0.loops[0])
            for ol in other_uv: lp[ol].uv = src[ol].uv
        cen = np.mean([Wp(v) for v in vs], 0); rad = (cen - A) - ((cen - A) @ ax) * ax
        nf.normal_update()
        if (MW[:3, :3] @ np.array(nf.normal[:])) @ rad < 0: nf.normal_flip()
        newf += 1
    info['band_faces'] = newf; info['band_skipped'] = skipped; info['band_nonadjacent_uv'] = nonadj
    # 4. one weight profile along the axis over the join
    reg = [v for v in bm.verts if v.link_faces and cyl(Wp(v), F)[2] < R and W0 - WEASE <= cyl(Wp(v), F)[0] <= W1 + WEASE]
    reg = [v for v in reg if not any(('Thumb' in gname[g] or 'Index' in gname[g] or 'Middle' in gname[g] or 'Ring' in gname[g]
                                      or 'Pinky' in gname[g] or 'Finger' in gname[g]) and w > 0.05 for g, w in v[dl].items())]
    ts = np.array([cyl(Wp(v), F)[0] for v in reg])
    names = sorted({gname[g] for v in reg for g in v[dl].keys()})
    M = np.zeros((len(reg), len(names)))
    for k, v in enumerate(reg):
        for g, w in v[dl].items(): M[k, names.index(gname[g])] = w
    M /= np.maximum(M.sum(1, keepdims=True), 1e-9)
    edges = np.arange(W0 - WEASE, W1 + WEASE + WBIN, WBIN); cen = 0.5 * (edges[1:] + edges[:-1])
    prof = np.array([M[(ts >= a_) & (ts < b_)].mean(0) if ((ts >= a_) & (ts < b_)).any() else np.full(len(names), np.nan)
                     for a_, b_ in zip(edges[:-1], edges[1:])])
    ok = ~np.isnan(prof[:, 0]); cen, prof = cen[ok], prof[ok]
    changed = 0
    for k, v in enumerate(reg):
        t = ts[k]
        row = np.array([np.interp(t, cen, prof[:, n]) for n in range(len(names))])
        w_in = 1.0 if W0 <= t <= W1 else max(0.0, 1 - min(abs(t - W0), abs(t - W1)) / WEASE)
        w_in = w_in * w_in * (3 - 2 * w_in)
        new = (1 - w_in) * M[k] + w_in * row
        new[new < 0.01] = 0
        if (new > 0).sum() > 4:
            keep = np.argsort(-new)[:4]; m_ = np.zeros_like(new); m_[keep] = new[keep]; new = m_
        new /= new.sum()
        for g in list(v[dl].keys()): del v[dl][g]
        for n, w in enumerate(new):
            if w > 0:
                if names[n] not in gidx: gidx[names[n]] = body.vertex_groups.new(name=names[n]).index; gname[gidx[names[n]]] = names[n]
                v[dl][gidx[names[n]]] = float(w)
        changed += 1
    info['weights_profile_vertices'] = changed
    info['profile'] = {f'{c:.2f}': {names[n]: round(float(p[n]), 2) for n in range(len(names)) if p[n] > 0.02}
                       for c, p in zip(cen, prof)}
    rep[s] = info
    print('BRIDGE', s, json.dumps({k: v for k, v in info.items() if k != 'profile'}))
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('WROTE', OUT)
