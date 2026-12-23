# exec'd by low.py after the skin is reduced: lids and lips of the game mesh as real loops. The reduced triangles round each eye and the mouth
# are taken out, rings of points are read off the detailed face (inner lid edge, front edge, fold, crease, socket; closing line, middle and
# border of each lip, outside) and sewn to the rest. Her right eye is her left one mirrored.
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector as Ve
_ns = {}; exec((P / 'scripts/face_sculpt.py').read_text(), globals(), _ns); lp_rims, LP_LID = _ns['rims'], _ns['LID']
UU = eL[0] - eR[0]; SKT = HI_['Skin'][0]; RB = max(np.linalg.norm(np.array(v.co[:]) - eL) for v in O['Eye.L'].data.vertices)
def front(x, z, y0=-.30):
    h = SKT.ray_cast(Ve((x, y0, z)), Ve((0, 1, 0)), .4); return h[0][1] if h[0] else None
def ball(x, z): q = RB ** 2 - (x - eL[0]) ** 2 - (z - eL[2]) ** 2; return eL[1] - math.sqrt(q) if q > 0 else 9.
def eye_rings(n=9):
    def covered(x, z): y = front(x, z); return y is not None and y < ball(x, z) - .0003
    zc = lambda x: eL[2] + UU * float(np.mean(lp_rims((x - eL[0]) / UU / LP_LID['half'], LP_LID)))
    ends = []
    for k in (-1, 1):
        x = eL[0]
        while not covered(x, zc(x)) and abs(x - eL[0]) < .02: x += k * .0002
        ends.append(x)
    t = -np.cos(np.linspace(0, math.pi, n)); xs = (ends[0] + ends[1]) / 2 + t * (ends[1] - ends[0]) / 2; up, lo = [], []
    for x in xs:
        for out, k in ((up, 1), (lo, -1)):
            z = zc(x)
            while not covered(x, z) and abs(z - eL[2]) < .012: z += k * .00015
            out.append(z)
    print('eye opening', round((ends[1] - ends[0]) * 1000, 1), 'x', round(max(np.array(up) - lo) * 1000, 1), 'mm'); up, lo = np.array(up), np.array(lo); up[[0, -1]] = lo[[0, -1]] = (up + lo)[[0, -1]] / 2
    cx = xs.mean(); X = np.r_[xs, xs[-2:0:-1]]; E_ = np.r_[up, lo[-2:0:-1]]; tt = np.r_[t, t[-2:0:-1]]; sg = np.r_[np.ones(n), -np.ones(n - 2)]; w = np.sqrt(np.maximum(1 - tt ** 2, 0)); rings = []
    q = np.c_[X, np.zeros(len(X)), E_ + sg * w * .0011]; q[:, 1] = [min(ball(a, c), eL[1] - .003) for a, c in q[:, [0, 2]]]; q = eL + (q - eL) * ((RB - .0016) / np.linalg.norm(q - eL, axis=1))[:, None]; rings.append(q)      # behind the edge, just inside the ball
    for eu, el, ex in ((.006, .006, .02), (.030, .040, .09), (.057, .085, .19), (.100, .150, .36)):
        x = cx + (X - cx) * (1 + ex); z = E_ + UU * np.where(sg > 0, eu, -el) * (.35 + .65 * w) * (w > 1e-6); rings.append(np.array([[a, front(a, c), c] for a, c in zip(x, z)]))
    return rings
def lip_rings():
    mz = eL[2] + (-1.028) * UU; hw = .352 * UU; s = np.array([0, .16, .34, .54, .74, .90, 1.0]); s = np.r_[-s[:0:-1], s]; up = lambda a: .150 * (1 - a ** 2.2) ** .9 - .022 * np.exp(-(a * .375 / .045) ** 2); lo = lambda a: .185 * (1 - a ** 2.4) ** .8; seam = []
    for a in s:                                            # the closing line: the deepest place between the lips
        zz = np.linspace(mz - .0035, mz + .0035, 29); y = np.array([front(abs(a) * hw, z) for z in zz]); lim = min(front(abs(a) * hw, mz + UU * (.5 * up(abs(a)) + .03)), front(abs(a) * hw, mz - UU * (.5 * lo(abs(a)) + .03))) + .0045 * (1 - abs(a) ** 4) + .0006; deep_ = zz[y >= min(lim, y.max() - 1e-5)]; seam.append((deep_.mean(), min(lim, y.max())))
    seam = np.array(seam); seam[:, 0] = np.convolve(np.pad(seam[:, 0], 1, mode='edge'), [.25, .5, .25], 'valid'); n = len(s); A = np.abs(s); S_ = [np.c_[s * hw, seam[:, 1], seam[:, 0]]]; rings = []
    for f, off, ex in ((.50, 0, .015), (1.0, 0, .05), (1.0, .05, .16)):
        r = []
        for idx, k, h in ((range(n), 1, up), (range(n - 2, 0, -1), -1, lo)):
            for i in idx: x = s[i] * hw * (1 + ex); z = seam[i, 0] + k * UU * (h(A[i]) * f + off * (1 - A[i] ** 4)); r.append([x, min(front(abs(x), z), front(abs(x), seam[i, 0] + k * UU * (h(A[i]) + .02)) + .0015 + .003 * (1 - A[i])), z])
        rings.append(np.array(r))
    print('mouth', round(2 * hw * 1000, 1), 'mm wide, closing line', round((seam[:, 0].mean() - eL[2]) / UU, 3)); return S_[0], rings
def inside(q, poly):
    x, z = q; c = False; j = len(poly) - 1
    for i in range(len(poly)):
        if (poly[i][1] > z) != (poly[j][1] > z) and x < (poly[j][0] - poly[i][0]) * (z - poly[i][1]) / (poly[j][1] - poly[i][1]) + poly[i][0]: c = not c
        j = i
    return c
def sew(bm, rings, seam=None, deep=.02, grow=1.10):
    out = rings[-1][:, [0, 2]]; m = out.mean(0); big = m + (out - m) * grow; y1 = rings[-1][:, 1].max() + deep
    kill = [f for f in bm.faces if any(v.co.y < y1 and inside((v.co.x, v.co.z), big) for v in f.verts) or f.calc_center_median().y < y1 and inside((f.calc_center_median().x, f.calc_center_median().z), big)]; bmesh.ops.delete(bm, geom=kill, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    seen, comp = set(), []                                 # loose rests of the socket or the mouth
    for f in bm.faces:
        if f in seen: continue
        st, c = [f], []; seen.add(f)
        while st:
            g_ = st.pop(); c.append(g_)
            for e in g_.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        comp.append(c)
    big_ = max(comp, key=len); bad = [f for c in comp if c is not big_ and len(c) < 60 for f in c]; bmesh.ops.delete(bm, geom=bad, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    near = [e for e in bm.edges if e.is_boundary and all(np.linalg.norm(np.array([v.co.x, v.co.z]) - m) < 3.2 * np.abs(out - m).max() and v.co.y < y1 + .03 for v in e.verts)]; loops_, left = [], set(near)
    while left:
        e = left.pop(); L = [e.verts[0], e.verts[1]]
        while L[-1] is not L[0]:
            nx = next((h for h in L[-1].link_edges if h in left), None)
            if nx is None: break
            left.remove(nx); L.append(nx.other_vert(L[-1]))
        loops_.append(L[:-1] if L[-1] is L[0] else [])
    B = max(loops_, key=len); print('sew: out', len(kill), 'rests', len(bad), 'border', [len(x) for x in loops_])
    R = [[bm.verts.new(p) for p in r] for r in rings]; mt = 0; new = []; n = len(R[0]); P2 = [(v.co.x, v.co.z) for v in B + R[-1]]; nb = len(B); E2 = [(i, (i + 1) % nb) for i in range(nb)] + [(nb + i, nb + (i + 1) % n) for i in range(n)]; vo, _, fo, ov, _, _ = delaunay_2d_cdt([Ve(p) for p in P2], E2, [], 0, 1e-7)
    if len(vo) != len(P2): print('WARNING: border crosses itself', len(vo), len(P2))
    pb, pr = P2[:nb], P2[nb:]; al = B + R[-1]
    for f in fo:
        c = np.mean([vo[i][:] for i in f], axis=0)
        if inside(c, pb) and not inside(c, pr) and all(ov[i] for i in f): new.append([al[ov[i][0]] for i in f])
    for a, b in zip(R, R[1:]): new += [[a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]] for i in range(n)]
    if seam is not None:
        s_ = [bm.verts.new(p) for p in seam]; k = len(s_); r = s_ + s_[k - 2:0:-1]; new += [list(dict.fromkeys([r[i], r[(i + 1) % n], R[0][(i + 1) % n], R[0][i]])) for i in range(n)]
    for q in new:
        if len(set(q)) < 3: continue
        try: f = bm.faces.new(q)
        except ValueError: continue
        f.normal_update(); f.smooth = True
        if f.normal.y > 0: f.normal_flip()
bm = bmesh.new(); bm.from_mesh(O['Skin'].data); a_ = len(bm.faces); er = eye_rings(); sew(bm, er); sew(bm, [r * [-1, 1, 1] for r in er]); sm_, lr = lip_rings(); SEAM_ = np.concatenate([sm_, lr[0][np.abs(lr[0][:, 0]) > .7 * sm_[-1, 0]]]); sew(bm, lr, sm_, .030, 1.08)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method='SHORT_EDGE'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); print('face loops', a_, '->', len(bm.faces), 'open edges in front', sum(e.is_boundary and all(v.co.y < -.06 and v.co.z > eL[2] - .1 for v in e.verts) for e in bm.edges)); bm.to_mesh(O['Skin'].data); bm.free()
