"""Step 1c: arms with four-fingered clawed hands, legs with four-toed feet, joined to the trunk by a voxel remesh. Scales in staggered rings that follow each limb.
Writes work/skin.blend: SkinPlain, Skin (relief), Claw.* and work/digits.json (finger and toe joints)."""
exec(open(__file__.replace('skin.py', 'helpers.py')).read()); bpy.ops.wm.open_mainfile(filepath=str(P / 'work/body.blend')); body = bpy.data.objects['Body']; J = {k: np.array(v) for k, v in json.loads((P / 'work/body_joints.json').read_text()).items()}; DG = {}; parts = [body]; X, Y, Z = np.eye(3)
def loft(name, c, a, b, wa, wb, p=2.3, S=28):
    """Superellipse sections: centres c, axes a and b (per row or one), half sizes wa, wb."""
    c = np.asarray(c, float); n = len(c); a, b = np.broadcast_to(unit(a), (n, 3)), np.broadcast_to(unit(b), (n, 3)); t = np.linspace(0, 2 * math.pi, S, endpoint=False); q = lambda x: np.sign(x) * np.abs(x) ** (2 / p); rows = np.array([c[i] + np.outer(q(np.cos(t)) * wa[i], a[i]) + np.outer(q(np.sin(t)) * wb[i], b[i]) for i in range(n)]); v, f = grid(rows, cap0=True, cap1=True); return obj(name, v, f, 'skin')
def digit(tag, pts, r, knuck, claw_L, claw_r, down, n=40):
    """A finger or toe: joints pts, radius r along it, swollen at the joints; claw at the end bending towards `down`."""
    pts = np.array(pts); c = spline(pts, n); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; L = d[-1]; jd = [d[np.argmin(np.linalg.norm(c - p, axis=1))] for p in pts[1:-1]]; rad = np.interp(d / L, np.linspace(0, 1, len(r)), r)
    for q in jd: rad = rad * (1 + knuck * np.exp(-((d - q) / (.30 * L / len(pts))) ** 2))
    r1 = rad[-1]; rad *= np.where(d > L - r1, np.sqrt(np.clip(1 - ((d - (L - r1)) / r1) ** 2, .03, 1)), 1); parts.append(tube(tag, c, rad, 'skin', up=-unit(down), S=18)); e = unit(c[-1] - c[-4]); e = unit(e + [0, 0, .24 * ('Toe' in tag)]); claw(f'Claw_{tag}', c[-1] - e * r1 * .85, e, down, claw_L, claw_r, S=12, N=12, flat=.78); DG[tag] = [*pts.tolist(), (c[-1] + e * claw_L * .8).tolist()]
for s, k in (('L', 1), ('R', -1)):
    M = np.array([k, 1, 1]); w, e = J['wrist.L'], J['lowerarm01.L']; F = unit(unit(w - e) * [.55, 1, 1]); T = unit(-Y - F * (-Y @ F)); T = unit(T + .25 * X); T = unit(T - F * (T @ F)); N_ = np.cross(F, T); N_ = N_ if N_ @ X < 0 else -N_      # fingers, thumb side, palm side (towards the body)
    at = lambda f, t, n: (w + F * f + T * t + N_ * n) * M; mm = lambda q: q * M
    c = [at(f, t, n) for f, t, n in ((-.030, 0, 0), (-.005, 0, 0), (.020, .002, .001), (.045, .003, .002), (.066, .002, .003), (.082, .001, .004))]; parts.append(loft(f'Palm_{s}', c, mm(T), mm(N_), [.021, .0255, .034, .0415, .0435, .041], [.019, .0205, .0195, .0190, .0175, .0140], 2.5))
    for i, (t0, spread, L, r) in enumerate(((.032, .24, (.038, .030, .024), .0125), (.001, -.02, (.042, .033, .026), .0130), (-.031, -.30, (.036, .028, .023), .0118))):
        d0 = unit(F + T * spread); p = [at(.060, t0 * .92, .001)]; ang = [.10, .42, .72]; q = np.array([.060, t0 * .92, .001]); loc = np.array([1, spread, 0.]) / math.hypot(1, spread)
        for l, a in zip(L, ang): q = q + l * (loc * math.cos(a) + np.array([0, 0, math.sin(a)])); p.append(at(*q))
        digit(f'Finger{i + 1}_{s}', p, [r * 1.05, r, r * .93, r * .80], .16, .041, .0086, mm(N_ + .15 * -F))
    p = [at(.012, .022, .004), at(.030, .048, .010), at(.054, .063, .018), at(.076, .066, .028)]; digit(f'Thumb_{s}', p, [.0175, .0145, .0130, .0105], .13, .040, .0088, mm(N_ + .2 * F))
    # foot: heel, instep and four toes, turned out 14 degrees
    an = J['foot.L']; ph = math.radians(14); fw = np.array([math.sin(ph), -math.cos(ph), 0]); si = np.array([math.cos(ph), math.sin(ph), 0]); ft = lambda f, l, z: (np.array([an[0], an[1], 0]) + fw * f + si * l + Z * z) * M
    c = [ft(f, 0, z) for f, z in ((.006, .24), (.004, .19), (.000, .145), (-.004, .105), (-.010, .066), (-.014, .036), (-.016, .015), (-.015, .004))]; parts.append(loft(f'Heel_{s}', c, mm(si), mm(fw), [.026, .031, .037, .043, .043, .041, .036, .024], [.032, .039, .047, .055, .054, .049, .042, .028], 2.2))
    fr = np.linspace(0, 1, 10); c = [ft(np.interp(u, [0, 1], [.010, .150]), .004 * u, np.interp(u, [0, .25, .5, .75, 1], [.082, .064, .047, .036, .028])) for u in fr]; hz = np.interp(fr, [0, .25, .5, .75, 1], [.066, .058, .046, .034, .025]); parts.append(loft(f'Instep_{s}', c, mm(si), Z, np.interp(fr, [0, .4, 1], [.042, .052, .068]), hz, 2.4))
    for i, (l0, a, L, r) in enumerate(((-.050, -.16, .078, .0185), (-.017, -.03, .098, .0200), (.018, .12, .096, .0195), (.050, .30, .076, .0175))):
        dd = unit(fw + si * a); b0 = ft(.122, l0, .0215); p = [b0, b0 + mm(dd) * L * .42 + Z * .014, b0 + mm(dd) * L * .78 + Z * .005, b0 + mm(dd) * L + Z * .002]; digit(f'Toe{i + 1}_{s}', p, [r * 1.05, r * 1.04, r * .98, r * .86], .10, .066, .0148, -Z + mm(fw) * .1)
# --- one closed skin
def app(o, kind, **kw):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('m', kind)
    for a, b in kw.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')
for x in bpy.data.objects: x.select_set(x in parts)
bpy.context.view_layer.objects.active = body; body.data.materials.clear(); body.data.materials.append(mat('skin')); src = body.copy(); src.data = body.data.copy(); app(body, 'SUBSURF', levels=1); bpy.ops.object.join(); body.name = 'SkinPlain'; body.vertex_groups.clear(); app(body, 'REMESH', mode='VOXEL', voxel_size=.0032, use_smooth_shade=True)
v = verts(body); e = neigh(body); v = lap(v, e, 14, taubin=True); v = lap(v, e, 2); jw = np.zeros(len(v))
for s in 'LR':
    for a_, r_ in ((J[f'wrist.{s}'], .030), (J[f'foot.{s}'] + [0, .01, .085], .066), (J[f'foot.{s}'] + [0, -.045, -.05], .035)): jw = np.maximum(jw, np.exp(-(np.linalg.norm(v - a_, axis=1) / r_) ** 4))
v = lap(v, e, 45, .6, jw)
no_ = None; setv(body, v)
# muscle and tendon hints along the forearm and the shin are in the base; add knuckle dimples between the toes only by the remesh
SEG = [('upperarm01', 'lowerarm01', .0125, .0135), ('lowerarm01', 'wrist', .0125, .0095), ('upperleg01', 'lowerleg01', .0175, .0155), ('lowerleg01', 'foot', .0145, .0115)]; n = norms(body); BV = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()); seeds, size, tip = [], [], []
def ring_seeds(c, t, ref, sz, phase, reach, where=None):
    b = unit(np.cross(t, ref)); a = np.cross(b, t); got = []
    for g in np.linspace(0, 2 * math.pi, 40, endpoint=False):
        d = a * math.cos(g) + b * math.sin(g); h = BV.ray_cast(Vector(c + d * .001), Vector(d), reach); got.append(np.array(h[0]) if h[0] else c + d * .001 if where is None else None)
    if any(x is None for x in got): return
    got = np.array(got); L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(got, -1, 0) - got, axis=1))]; m = max(5, round(L[-1] / sz)); 
    for q in (np.arange(m) + phase) / m * L[-1]: i = int(np.searchsorted(L, q, 'right') - 1) % 40; fr = (q - L[i]) / (L[i + 1] - L[i] + 1e-9); seeds.append(got[i] * (1 - fr) + got[(i + 1) % 40] * fr); size.append(L[-1] / m); tip.append(t)
for s in 'LR':
    for a, b, z0, z1 in SEG:
        A, B = J[f'{a}.{s}'], J[f'{b}.{s}']; t = unit(B - A); L = np.linalg.norm(B - A); q = -.02 if a == 'upperarm01' else 0; i = 0
        while q < L * (1.0 if b != 'foot' else .93): z = np.interp(q / L, [0, 1], [z0, z1]); ring_seeds(A + t * q, t, Y if abs(t[1]) < .9 else X, z, .5 * (i % 2), .14); q += z * .80; i += 1
    for tag, pts in DG.items():
        if tag.endswith(s):
            c = spline(np.array(pts[:-1]), 60); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; z = .0085 if 'Toe' not in tag else .0125; q = z; i = 0; st = .25 * d[-1]
            q = st
            while q < d[-1] - .006: k_ = int(np.searchsorted(d, q)); ring_seeds(c[k_], unit(c[min(k_ + 1, 59)] - c[k_ - 1]), Z if 'Toe' in tag else Y, z, .5 * (i % 2), .035); q += z * .85; i += 1
seeds = np.array(seeds); rng = np.random.default_rng(4); have = KDTree(len(seeds)); [have.insert(p, i) for i, p in enumerate(seeds)]; have.balance(); extra = []
def szat(p): return .0095 if abs(p[0]) > .33 and p[2] < .95 else .013 if p[2] < .15 else .018        # palms, foot, trunk: even random scales
order = rng.permutation(len(v)); cellsz = {}; kept = []
for i in order:
    p = v[i]; z = szat(p)
    if have.find(p)[2] < z * .86: continue
    g = tuple((p / .018).astype(int)); near = [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for q in cellsz.get((g[0] + dx, g[1] + dy, g[2] + dz), ())]
    if near and np.min(np.linalg.norm(np.array(near) - p, axis=1)) < z * .9: continue
    cellsz.setdefault(g, []).append(p); kept.append(p); size.append(z); tip.append(-Z)
seeds = np.vstack([seeds, np.array(kept)]); size = np.array(size); hi = body.copy(); hi.data = body.data.copy(); hi.name = 'Skin'; bpy.context.scene.collection.objects.link(hi)
bm = bmesh.new(); bm.from_mesh(hi.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if all(abs(q.co.x) > .17 or q.co.z < .72 for q in e.verts)], cuts=1, use_grid_fill=True); bm.to_mesh(hi.data); bm.free(); v = lap(verts(hi), neigh(hi), 3, taubin=True); setv(hi, v); n = norms(hi); h, _ = cells(v, seeds, size, np.array(tip)); amp = np.clip(np.array([size[i] for i in _]) * .16, .0009, .0024); setv(hi, v + n * ((h - .75) * amp)[:, None])
for q in (body, hi):
    q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); q.data.materials.clear(); q.data.materials.append(mat('skin')); q.data.polygons.foreach_set('material_index', [0] * len(q.data.polygons))
(P / 'work/digits.json').write_text(json.dumps(DG)); print('SKIN', len(v), 'verts', len(seeds), 'scales', v.min(0).round(3), v.max(0).round(3)); save('skin')
