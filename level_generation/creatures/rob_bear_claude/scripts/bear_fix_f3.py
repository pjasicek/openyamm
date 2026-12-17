"""Audit lane F3 (2026-12-12): bear front wrists and hind heels on the textured blend (UVs kept; no paid job).

1. Front wrists (audit row 1: the forearm fur ends in an overhanging rim, like a sleeve, over a narrower paw): in each
   front leg's cylinder frame (ForeArm head t 0 -> FrontPaw head t 1), the radius of every vertex in the band
   t `W0`..`W1` (r < `R`) is smoothed over its mesh neighbours in the band (`ITER` rounds of `ALPHA`; the band's end
   rows fixed, a smoothstep fade over `FADE` of t), so the rim's lip and the paw's narrower top blend into one taper.
   Angle and t are kept. Then the wrist's weights: over t `WB0`..`WB1` (r < `RB`) each vertex's ForeArm + FrontPaw
   sum is shared by a smoothstep in t (the hard ForeArm / FrontPaw step stood the rim out when Standing bends the paw).
2. Hind heels (audit rows 2 and 5: the right heel is a slit loop of open triangles with a claw-like spike seen
   through it): open boundary loops within `HEEL` of a HindPaw head are welded where the two sides of the slit lie
   within `WELD` of each other (remove_doubles over the loop's vertices), and what stays open is filled: flattened onto
   its plane so the slit's lips meet, then a fan from a centre vertex with the loop's mean weights, wound with the rim
   faces; the fill's UVs extend the largest old rim face's UV map affinely, scaled into that face's UV triangle (one
   fur patch). The spike was the slit's far side seen through the open triangles. `WELD`, `PATCH` and `SMOOTH` are
   off (0): welding and smoothing a patch round the slit were tried and spoilt the heel.
Args: <in blend> <out blend> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector

IN, OUT, REP = sys.argv[sys.argv.index('--') + 1:][:3]
W0, W1, R = 0.62, 1.06, 0.12
# wrist steps off since f3b (2026-12-12): the smoothing dented the right forearm and the weight blend raised the wrist
# stretch (2.0 -> 2.6) without removing the Standing rim; kept for a later pass
ITER, ALPHA, FADE = 0, 0.5, 0.06
WBLEND = False
WB0, WB1, RB = 0.80, 1.10, 0.085
HEEL, WELD, PATCH, SMOOTH = 0.08, 0.0, 0.0, 0
bpy.ops.wm.open_mainfile(filepath=IN)
ob = bpy.data.objects['Bear']; rig = bpy.data.objects['Bear_Rig']; me = ob.data
MW = np.array(ob.matrix_world); MWi = np.linalg.inv(MW)
RM = np.array(rig.matrix_world)
J = {b.name: (RM @ np.r_[np.array(b.head_local), 1])[:3] for b in rig.data.bones}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv['UVMap']
Wp = lambda v: (MW @ np.r_[np.array(v.co[:]), 1])[:3]
rep = {'in': IN}


def frame(a, b):
    A = J[a]; d = J[b] - A; L = np.linalg.norm(d); ax = d / L
    e1 = np.cross(ax, [0, 0, 1.0])
    if np.linalg.norm(e1) < 1e-3: e1 = np.cross(ax, [1.0, 0, 0])
    e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    return A, ax, L, e1, e2


def cyl(p, F):
    A, ax, L, e1, e2 = F
    x = p - A
    return float(x @ ax / L), math.atan2(float(x @ e2), float(x @ e1)), math.hypot(float(x @ e1), float(x @ e2))


def to_world(t, th, r, F):
    A, ax, L, e1, e2 = F
    return A + ax * t * L + (math.cos(th) * e1 + math.sin(th) * e2) * r


# 1. front wrists
for s in 'LR':
    F = frame(f'ForeArm_{s}', f'FrontPaw_{s}')
    side_ok = (lambda p: p[0] > 0) if J[f'ForeArm_{s}'][0] > 0 else (lambda p: p[0] < 0)
    C = {}
    for v in bm.verts:
        p = Wp(v)
        if not side_ok(p): continue
        t, th, r = cyl(p, F)
        if W0 <= t <= W1 and r < R: C[v] = [t, th, r]
    band = set(C)
    r0 = {v: C[v][2] for v in band}
    rad = dict(r0)
    for _ in range(ITER):
        new = {}
        for v in band:
            nb = [e.other_vert(v) for e in v.link_edges if e.other_vert(v) in band]
            if not nb: new[v] = rad[v]; continue
            new[v] = (1 - ALPHA) * rad[v] + ALPHA * sum(rad[u] for u in nb) / len(nb)
        rad = new
    moved = []
    for v in band:
        t, th, r = C[v]
        k = min(1.0, (t - W0) / FADE, (W1 - t) / FADE); k = max(0.0, k); k = k * k * (3 - 2 * k)
        rn = r + k * (rad[v] - r)
        if abs(rn - r) > 1e-5:
            v.co = Vector((MWi @ np.r_[to_world(t, th, rn, F), 1])[:3]); moved.append(abs(rn - r))
    # weights: the forearm skin was ForeArm-only down to the rim and the paw's top FrontPaw-only, so the Standing pose
    # (paw bent) stepped the rim out over the paw. Over t WB0..WB1 (r < RB, the wrist barrel, not the toes) each
    # vertex's ForeArm + FrontPaw sum is shared by a smoothstep in t; other bones' weights are kept.
    dl = bm.verts.layers.deform.active
    ga, gb = ob.vertex_groups[f'ForeArm_{s}'].index, ob.vertex_groups[f'FrontPaw_{s}'].index
    nw = 0
    for v in (bm.verts if WBLEND else []):
        p = Wp(v)
        if not side_ok(p): continue
        t, th, r = cyl(p, F)
        if not (WB0 - 0.05 <= t <= WB1 + 0.05) or r >= RB: continue
        dv = v[dl]; wa, wb = dv.get(ga, 0.0), dv.get(gb, 0.0); sm = wa + wb
        if sm < 0.5: continue
        x = min(1.0, max(0.0, (t - WB0) / (WB1 - WB0))); x = x * x * (3 - 2 * x)
        dv[ga] = sm * (1 - x); dv[gb] = sm * x; nw += 1
    rep[f'wrist_{s}'] = {'band_vertices': len(band), 'moved': len(moved),
                         'max_move_cm': round(max(moved, default=0) * 100, 2), 'reweighted': nw}
    print('WRIST', s, json.dumps(rep[f'wrist_{s}']))

# 2. hind heels
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()


def boundary_loops():
    bv = {v for e in bm.edges if e.is_boundary for v in e.verts}
    seen = set(); out = []
    for v in bv:
        if v in seen: continue
        comp = []; st = [v]
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); comp.append(x)
            st.extend(e.other_vert(x) for e in x.link_edges if e.is_boundary)
        out.append(comp)
    return out


for s in 'LR':
    H = J[f'HindPaw_{s}']
    loops = [lp for lp in boundary_loops() if np.linalg.norm(np.mean([Wp(v) for v in lp], 0) - H) < HEEL]
    info = {'loops': [len(lp) for lp in loops]}
    if loops:
        vs = list({v for lp in loops for v in lp})
        n0 = len(bm.verts)
        if WELD > 0: bmesh.ops.remove_doubles(bm, verts=vs, dist=WELD * float(np.linalg.norm(MWi[:3, 0])))
        info['welded'] = n0 - len(bm.verts)
        bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        loops2 = [lp for lp in boundary_loops() if np.linalg.norm(np.mean([Wp(v) for v in lp], 0) - H) < HEEL]
        info['open_after_weld'] = [len(lp) for lp in loops2]
        # fan fill: one centre vertex per loop (mean position and weights), one triangle per rim edge wound against
        # the rim face's own edge direction, so the fill faces out with its neighbours
        dl = bm.verts.layers.deform.active
        newf = []
        for lp in loops2:
            es = list({e for v in lp for e in v.link_edges if e.is_boundary})
            cw = np.mean([np.array(v.co[:]) for v in lp], 0)
            # the loop is a horizontal slit through the back of the heel (centred on the paw's bone head, normal
            # mostly up): its vertices are flattened onto the loop's best-fit plane so the upper and lower lips meet,
            # their 1-ring neighbours follow by half, and the cap is flat
            Q = np.array([np.array(v.co[:]) for v in lp]); U_, S_, Vt = np.linalg.svd(Q - cw); nrm = Vt[2]
            hs = [(v, float((np.array(v.co[:]) - cw) @ nrm)) for v in lp]
            ring = {e.other_vert(v) for v in lp for e in v.link_edges} - set(lp)
            for u in ring:
                hu = [h for v, h in hs if v in {e.other_vert(u) for e in u.link_edges}]
                if hu: u.co = Vector((np.array(u.co[:]) - 0.5 * np.mean(hu) * nrm).tolist())
            for v, h in hs: v.co = Vector((np.array(v.co[:]) - h * nrm).tolist())
            info['flatten_max_cm'] = round(max(abs(h) for _, h in hs) * 100 * float(np.linalg.norm(MW[:3, 0])), 2)
            cv = bm.verts.new(Vector(cw.tolist()))
            if dl is not None:
                acc = {}
                for v in lp:
                    for g, w in v[dl].items(): acc[g] = acc.get(g, 0.0) + w / len(lp)
                for g, w in acc.items(): cv[dl][g] = w
            for e in es:
                f2 = e.link_faces[0]
                l2 = next(l for l in f2.loops if l.edge is e)
                a, b = l2.vert, l2.link_loop_next.vert
                newf.append(bm.faces.new((b, a, cv)))
            info.setdefault('fan', []).append(len(es))
            # the slit was a pocket: every vertex within PATCH x the loop's radius of the centre is smoothed
            # (Laplacian over the mesh, patch border fixed), and the patch's faces join the fill for the UV pass
            rl = max(np.linalg.norm(np.array(v.co[:]) - cw) for v in lp) * PATCH
            pv = {v for v in bm.verts if np.linalg.norm(np.array(v.co[:]) - cw) < rl} if PATCH > 0 else set()
            for _ in range(SMOOTH):
                newp = {}
                for v in pv:
                    nb = [e.other_vert(v) for e in v.link_edges]
                    if all(u in pv for u in nb) and nb:
                        m = sum((u.co for u in nb), Vector()) / len(nb)
                        newp[v] = v.co.lerp(m, 0.5)
                for v, c in newp.items(): v.co = c
            newf += [f for f in {f for v in pv for f in v.link_faces} if all(u in pv for u in f.verts)
                     and f not in newf]
            info.setdefault('patch_vertices', []).append(len(pv))
        # the fill takes one fur patch: the largest old face on its rim, its UV map extended affinely over the fill
        newf = list(dict.fromkeys(newf))
        nset = set(newf)
        rim = [f2 for f in newf for v in f.verts for f2 in v.link_faces if f2 not in nset]
        f0 = max(rim, key=lambda f2: f2.calc_area()) if rim else None
        if f0 is not None:
            a, b, c3 = [np.array(Wp(lp_.vert)) for lp_ in f0.loops[:3]]
            ua, ub, uc = [np.array(lp_[uvl].uv[:]) for lp_ in f0.loops[:3]]
            M3 = np.c_[b - a, c3 - a]
            def bary(p):
                return np.linalg.lstsq(M3, p - a, rcond=None)[0]
            # the affine map runs out of f0's chart over a hole wider than f0: every fill corner is scaled toward f0's
            # centroid until it lies inside f0 (fur stretched by 1/kmin instead of other paint)
            fv = {v for f in newf for v in f.verts}
            kmin = 1.0
            for v in fv:
                b2 = bary(np.array(Wp(v))); bb = (1 - b2[0] - b2[1], b2[0], b2[1])
                for x in bb:
                    if x < 0: kmin = min(kmin, (1 / 3) / (1 / 3 - x))
            kmin *= 0.92
            def uv_at(p):
                b2 = bary(p); b2 = 1 / 3 + kmin * (b2 - 1 / 3)
                return ua + b2[0] * (ub - ua) + b2[1] * (uc - ua)
            info['fill_uv_from_face_area_cm2'] = round(f0.calc_area() * 1e4, 2)
            info['fill_uv_scale'] = round(kmin, 3)
        for f in newf:
            f.smooth = True
            for lp_ in f.loops:
                if f0 is not None:
                    lp_[uvl].uv = Vector(uv_at(np.array(Wp(lp_.vert))).tolist())
            f.normal_update()
        info['filled_faces'] = len(newf)
    rep[f'heel_{s}'] = info
    print('HEEL', s, json.dumps(info))
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('WROTE', OUT)
