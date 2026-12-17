"""Audit lane F3 (2026-12-12): close the executioner's broken forearms (audit blocker: the upper arm ended below the
elbow in an open, gold-rimmed shell; the grafted devil hand's bracer stub floated below it with background between).

rig_ad.py cut the body's arm and dropped the devil's MPFB hand piece with its forearm stub in, with no bridge; after
the inflate and the region reduction the body's opening (r 5-8 cm, about half way down the forearm) and the stub's
top ring (r ~5 cm, 3-4 cm further down, partly collapsed onto the axis by the reduction) no longer met. Per side, on
the textured blend (no new vertices, no new texels, no paid job):

1. the two rings: open boundary edges of Body within `R` of the forearm axis, body side (hand == 0) and stub side
   (hand == 1); stub faces that cap the stub's top (centroid nearer the axis than `CAP` x the ring radius) go;
2. the body ring: radius smoothed round the arm (the flared lip pulled onto its neighbours, never outward);
3. the stub: every stub vertex above the wrist (t < `TW`) is stretched along the axis so the top ring sits `GAP` (t)
   below the body ring at each angle, and its radius eases from the body ring's (top) to its own (at `TW`), so the
   forearm tapers from the elbow to the wrist with no step; collapsed top vertices come out to the ring;
4. a zipper band of triangles between the two rings (by angle round the axis), smooth, part/hand/fpart/material of
   the stub, UVs inside the stub face next to it (each triangle's corners from one stub face: the stub corners keep
   their texels, the body corners take the point half way to that face's centroid), so the band shows the bracer's
   black leather under the body ring's gold trim; weights are the rings' own (no new vertex).
Args: <in blend> <out blend> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector

IN, OUT, REP = sys.argv[sys.argv.index('--') + 1:]
R = 0.12        # search radius round the forearm axis, m
CAP = 0.55      # stub faces whose centroid is nearer the axis than CAP x ring radius are a cap
TW = 0.86       # t (elbow 0 -> wrist 1) where the stub keeps its own shape
GAP = 0.035     # t between the body ring and the stub's top after the stretch (about 1 cm)
SMOOTH = 2      # passes of radius smoothing round the body ring
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent; me = body.data
MW = np.array(body.matrix_world); MWi = np.linalg.inv(MW)
RM = np.array(rig.matrix_world)
J = {b.name: (RM @ np.r_[np.array(b.head_local), 1])[:3] for b in rig.data.bones}
rep = {'in': IN}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
hl = bm.faces.layers.int['hand']; pl = bm.faces.layers.int['part']
uvl = bm.loops.layers.uv['UVMap']
other_uv = [bm.loops.layers.uv[n] for n in bm.loops.layers.uv.keys() if n != 'UVMap']
W = lambda v: (MW @ np.r_[np.array(v.co[:]), 1])[:3]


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


def set_world(v, p):
    v.co = Vector((MWi @ np.r_[p, 1])[:3])


def angdiff(a, b):
    return (a - b + math.pi) % (2 * math.pi) - math.pi


def interp_ring(ring, th):
    """Value of a ring [(theta, value)] at angle th, linear round the circle."""
    ths = np.array([x[0] for x in ring]); vals = np.array([x[1] for x in ring])
    o = np.argsort(ths); ths, vals = ths[o], vals[o]
    ths2 = np.r_[ths[-1] - 2 * math.pi, ths, ths[0] + 2 * math.pi]; vals2 = np.r_[vals[-1], vals, vals[0]]
    return float(np.interp(th, ths2, vals2))


def ring_edges(F, hand_side):
    out = []
    for e in bm.edges:
        if not e.is_boundary: continue
        f = e.link_faces[0]
        if (f[hl] == 1) != hand_side: continue
        if hand_side == 0 and f[pl] != 1: continue
        ok = True
        for v in e.verts:
            t, th, r = cyl(W(v), F)
            if not (0.15 < t < 0.92 and r < R): ok = False
        if ok: out.append(e)
    return out


def chain(edges):
    """Largest connected set of the edges; its vertices."""
    adj = {}
    for e in edges:
        a, b = e.verts
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    best, seen = [], set()
    for v in adj:
        if v in seen: continue
        st, comp = [v], []
        seen.add(v)
        while st:
            x = st.pop(); comp.append(x)
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        if len(comp) > len(best): best = comp
    return best


for s in 'LR':
    F = frame(s)
    info = {}
    # stub faces of this side (hand piece, near the axis, above the wrist)
    stub_cap = []
    sb = ring_edges(F, 1)
    sv = chain(sb)
    r_ring = np.median([cyl(W(v), F)[2] for v in sv]) if sv else 0.05
    t_top = max(cyl(W(v), F)[0] for v in sv) if sv else 0.6
    for f in bm.faces:
        if f[hl] != 1: continue
        if any(cyl(W(v), F)[0] > t_top + 0.02 or cyl(W(v), F)[2] > R for v in f.verts): continue
        c = np.mean([W(v) for v in f.verts], 0); t, th, r = cyl(c, F)
        if 0.3 < t and r < CAP * r_ring: stub_cap.append(f)
    info['cap_faces'] = len(stub_cap)
    if stub_cap:
        bmesh.ops.delete(bm, geom=stub_cap, context='FACES_ONLY')
        bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    lone = [v for v in bm.verts if not v.link_faces]
    if lone: bmesh.ops.delete(bm, geom=lone, context='VERTS')
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    body_e = ring_edges(F, 0); stub_e = ring_edges(F, 1)
    bv = chain(body_e); sv = chain(stub_e)
    info['body_ring'] = len(bv); info['stub_ring'] = len(sv)
    assert len(bv) >= 6 and len(sv) >= 6, (s, len(bv), len(sv))
    bset = set(bv); sset = set(sv)
    body_e = [e for e in body_e if e.verts[0] in bset and e.verts[1] in bset]
    stub_e = [e for e in stub_e if e.verts[0] in sset and e.verts[1] in sset]
    # 2. body ring: radius smoothed round the arm, never outward
    bc = {v: cyl(W(v), F) for v in bv}
    info['body_t'] = [round(min(x[0] for x in bc.values()), 3), round(max(x[0] for x in bc.values()), 3)]
    info['body_r_cm'] = [round(min(x[2] for x in bc.values()) * 100, 2), round(max(x[2] for x in bc.values()) * 100, 2)]
    order = sorted(bv, key=lambda v: bc[v][1])
    rr = np.array([bc[v][2] for v in order])
    for _ in range(SMOOTH):
        rr = np.minimum(rr, 0.25 * np.roll(rr, 1) + 0.5 * rr + 0.25 * np.roll(rr, -1))
    for v, r in zip(order, rr):
        t, th, _ = bc[v]; bc[v] = (t, th, float(r)); set_world(v, to_world(t, th, float(r), F))
    body_t = [(bc[v][1], bc[v][0]) for v in bv]
    body_r = [(bc[v][1], bc[v][2]) for v in bv]
    # 3. stub: vertices of the hand piece above TW
    stubv = set()
    for f in bm.faces:
        if f[hl] != 1: continue
        for v in f.verts:
            t, th, r = cyl(W(v), F)
            if t < TW and r < R and 0.3 < t: stubv.add(v)
    sc = {v: cyl(W(v), F) for v in stubv}
    info['stub_vertices'] = len(stubv)
    info['stub_top_t'] = [round(min(sc[v][0] for v in sv), 3), round(max(sc[v][0] for v in sv), 3)]
    info['stub_top_r_cm'] = [round(min(sc[v][2] for v in sv) * 100, 2), round(max(sc[v][2] for v in sv) * 100, 2)]
    top_t = [(sc[v][1], sc[v][0]) for v in sv]
    # ring radius of the stub's top where it is not collapsed
    r_top_ok = [(sc[v][1], sc[v][2]) for v in sv if sc[v][2] > 0.7 * np.median([sc[u][2] for u in sv])]
    moved = 0
    for v in stubv:
        t, th, r = sc[v]
        t_old_top = interp_ring(top_t, th); t_new_top = interp_ring(body_t, th) + GAP
        if t >= TW: continue
        k = (TW - t) / max(TW - t_old_top, 1e-6)          # 1 at the old top, 0 at TW
        k = min(max(k, 0.0), 1.0)
        t_new = TW - k * (TW - t_new_top)
        # radius: the stub's own at TW, the body ring's at the top (collapsed top vertices take the ring radius)
        r_own = r if (v not in sset or r > 0.7 * r_ring) else interp_ring(r_top_ok, th)
        s_ = k * k * (3 - 2 * k)
        r_new = (1 - s_) * r_own + s_ * 0.97 * interp_ring(body_r, th)
        set_world(v, to_world(t_new, th, r_new, F)); moved += 1
    info['stub_moved'] = moved
    # 4. zipper band between the rings by angle
    bo = sorted(bv, key=lambda v: cyl(W(v), F)[1])
    so = sorted(sv, key=lambda v: cyl(W(v), F)[1])
    tb = [cyl(W(v), F)[1] for v in bo]; ts = [cyl(W(v), F)[1] for v in so]
    # stub face next to each stub ring edge (for UVs)
    sface = {}
    for e in stub_e:
        sface[frozenset(e.verts)] = e.link_faces[0]

    def uv_of(f, v):
        for lp in f.loops:
            if lp.vert is v: return Vector(lp[uvl].uv)
        return None

    def centroid_uv(f):
        return sum((Vector(lp[uvl].uv) for lp in f.loops), Vector((0, 0))) / len(f.loops)

    def stub_face_for(v, w=None):
        if w is not None and frozenset((v, w)) in sface and sface[frozenset((v, w))].is_valid:
            return sface[frozenset((v, w))]
        bad['fallback'] += 1
        for e in stub_e:
            if e.is_valid and v in e.verts and sface[frozenset(e.verts)].is_valid: return sface[frozenset(e.verts)]
        bad['fallback2'] += 1
        return next(f for f in v.link_faces if f[hl] == 1 and f.is_valid)
    bad = {'fallback': 0, 'fallback2': 0, 'invalid_sface': sum(not f.is_valid for f in sface.values()),
           'invalid_ring': sum(not v.is_valid for v in list(bv) + list(sv))}
    print('SFACE', s, json.dumps(bad))
    nb, ns = len(bo), len(so)
    # start both at the smallest angle; walk once round
    i = j = 0
    ub = lambda k: tb[k % nb] + 2 * math.pi * (k // nb)
    us = lambda k: ts[k % ns] + 2 * math.pi * (k // ns)
    tris = []
    while i < nb or j < ns:
        if j >= ns or (i < nb and ub(i + 1) <= us(j + 1)):
            tris.append(('b', bo[i % nb], bo[(i + 1) % nb], so[j % ns])); i += 1
        else:
            tris.append(('s', so[j % ns], so[(j + 1) % ns], bo[i % nb])); j += 1
    newf = 0; skipped = 0
    for kind, a, b, c in tris:
        vs = [a, b, c]
        if len(set(vs)) < 3 or bm.faces.get(vs) is not None:
            skipped += 1; continue
        if kind == 's':
            f0 = stub_face_for(a, b); su = {a: uv_of(f0, a), b: uv_of(f0, b)}
            cu = centroid_uv(f0); near = a if (W(c) - W(a)) @ (W(c) - W(a)) < (W(c) - W(b)) @ (W(c) - W(b)) else b
            su[c] = su[near] + 0.5 * (cu - su[near])
        else:
            f0 = stub_face_for(c); cuv = uv_of(f0, c); cu = centroid_uv(f0)
            su = {c: cuv, a: cuv + 0.5 * (cu - cuv), b: cuv + 0.5 * (cu - cuv)}
            # spread the two body corners a little along the stub ring so the triangle is not a line in UV
            other = [u for u in f0.verts if u in sset and u is not c]
            if other:
                ou = uv_of(f0, other[0])
                su[b] = su[b] + 0.25 * (ou - cuv)
        try:
            nf = bm.faces.new(vs)
        except ValueError:
            skipped += 1; continue
        if not f0.is_valid or not nf.is_valid:
            print('INVALID', s, kind, f0.is_valid, nf.is_valid); skipped += 1; continue
        # face data by hand (BMFace.copy_from invalidates the new face's wrapper in Blender 5.3)
        nf.material_index = f0.material_index; nf.smooth = True
        for lay in bm.faces.layers.int.values(): nf[lay] = f0[lay]
        for lp in nf.loops:
            lp[uvl].uv = su[lp.vert]
            for ol in other_uv:
                src = next((l2 for l2 in f0.loops if l2.vert is lp.vert), f0.loops[0])
                lp[ol].uv = src[ol].uv
        # outward winding: normal away from the axis
        cen = np.mean([W(v) for v in vs], 0); A, ax, L, e1, e2 = F
        rad = (cen - A) - ((cen - A) @ ax) * ax
        nf.normal_update()
        n_w = np.array(MW[:3, :3] @ np.array(nf.normal[:]))
        if n_w @ rad < 0: nf.normal_flip()
        newf += 1
    info['band_faces'] = newf; info['band_skipped'] = skipped; info['uv_fallbacks'] = dict(bad)
    rep[s] = info
    print('BRIDGE', s, json.dumps(info))
bm.normal_update()
open_after = {}
for s in 'LR':
    F = frame(s)
    open_after[s] = len(ring_edges(F, 0)) + len(ring_edges(F, 1))
rep['open_edges_after'] = open_after
print('OPEN_AFTER', json.dumps(open_after))
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('WROTE', OUT)
