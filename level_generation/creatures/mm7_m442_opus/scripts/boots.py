"""Step 1e: tall laced boots. Writes work/boots.blend."""
exec(open(__file__.replace('boots.py', 'helpers.py')).read())
def boot(s, k):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * math.pi, S, endpoint=False); yaw = k * .10
    fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); rows = []; ctr = lambda z: kn + (an - kn) * ((kn[2] - z) / (kn[2] - an[2]))
    for z in np.linspace(.452, .100, 60):                  # the shaft follows the calf
        c = ctr(z); r = np.array([(BV.ray_cast(Vector(c), Vector(sd * math.cos(a) + fw * math.sin(a)))[3] or .05) for a in u]); r = np.minimum(r, .085); F = np.fft.rfft(r); F[4:] = 0; r = np.fft.irfft(F, S) + float(np.interp(z, [.10, .14, .25, .40, .452], [.012, .011, .010, .0095, .0085]))
        cr = ss(.19, .15, z) * ss(.105, .125, z); r += cr * (.0024 * np.sin(2 * math.pi * z / .021 + 1.3 * np.cos(u - .5 * k) + .8 * np.sin(2 * u))) + .0006 * noise(np.cos(u) * 2, np.sin(u) * 2 + z * 40, 4 + k) + .0013 * np.exp(-((z - .437) / .006) ** 2)
        c = c + fw * .000; rows.append(np.array([c[0], c[1], z]) + np.outer(np.cos(u) * r, sd) + np.outer(np.sin(u) * r, fw))
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'leather')); del shaft['grid']; K = .905; L = .185 * K; heel = -.066 * K; secs = []
    for x in np.linspace(0, 1, 44):
        y = heel + (L - heel + .018) * x; hw = K * np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.012, .026, .036, .041, .042, .049, .048, .039, .022, .004]); top = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.050, .082, .104, .128, .116, .091, .073, .066, .056, .041, .026]); bot = .021
        a = np.linspace(0, 2 * math.pi, 44, endpoint=False); ca, sa = np.cos(a), np.sin(a); px = np.sign(ca) * np.abs(ca) ** .74 * hw; h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h
        cr = .0018 * np.exp(-((x - .62) / .09) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1); cap = .0016 * ss(.765, .775, x) * np.clip(sa + .4, 0, 1)      # toe cap
        secs.append(np.array([an[0], an[1], 0]) + np.outer(px * (1 + cap * 20) - .010 * K * math.sin(math.pi * x) * k, sd) + np.outer(np.full(44, y), fw) + np.outer(pz + cr + cap, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'leather')); bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join(); o = shaft; o.name = name
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0028; bpy.ops.object.modifier_apply(modifier='r'); m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 14; bpy.ops.object.modifier_apply(modifier='s'); o.data.materials.clear(); o.data.materials.append(mat('leather'))
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    out = []
    for x in np.linspace(0, 1, 44):
        y = heel - .004 + (L - heel + .026) * x; hw = K * np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.014, .031, .043, .043, .045, .054, .053, .044, .027, .007]); out.append((y, hw, -.010 * K * math.sin(math.pi * x) * k))
    def slab(nm, z0, z1, sel, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; loop = [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]; lp = np.array([np.array([an[0], an[1], 0]) + a * sd + b * fw for a, b in loop]); c = lp.mean(0)
        rows = np.array([lp + (0, 0, z0), lp + (0, 0, z0 + .002), lp + (0, 0, z1 - .002), lp + (0, 0, z1)])
        for i, z in ((0, z0), (3, z1)): rows[i] = c + (rows[i] - c) * .985; rows[i][:, 2] = z
        n = len(lp); return fix(obj(name + nm, rows.reshape(-1, 3), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + j for j in range(n))], 'sole'))
    slab('_sole', .013, .024, lambda x: True); slab('_heel', 0, .014, lambda x: x < .30, .0015); slab('_ball', .002, .014, lambda x: x > .42, .003)
    # lacing: a line down the shin, over the ankle and on to the vamp
    FB = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); zq = [.418, .16, .115, .082]; yq = [0, 0, -.012, -.060]
    def on(q, x, off):
        """q 0..1 from the top to the vamp, x across."""
        z = np.interp(q, [0, .74, .87, 1], zq); y = np.interp(q, [0, .74, .87, 1], [0, 0, .015, .072]); tilt = np.interp(q, [0, .70, .85, 1], [0, 0, 38, 52]); c = ctr(max(z, .10)); base = np.array([c[0], c[1], z]) + fw * y + sd * x; dr = -fw * math.cos(math.radians(tilt)) - np.array([0, 0, math.sin(math.radians(tilt))]); h = FB.ray_cast(Vector(base - dr * .3), Vector(dr)); return np.array(h[0]) + np.array(h[1]) * off, np.array(h[1])
    # the tongue: padded, stitched, standing a finger above the shaft between the two flaps
    pts = [on(q, 0, .0010) for q in np.linspace(0, .93, 60)]; p = np.array([a for a, _ in pts]); nn = np.array([b for _, b in pts])
    for _ in range(6): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4; nn[1:-1] = (nn[:-2] + 2 * nn[1:-1] + nn[2:]) / 4
    strip(f'{name}_lacetongue', p, nn, np.interp(np.linspace(0, .93, 60), [0, .7, .93], [.036, .029, .020]), 'leather', .0024, [(-1, -.8), (-1, .1), (-.9, .75), (-.80, .45), (-.72, .85), (-.35, 1.15), (0, 1.25), (.35, 1.15), (.72, .85), (.80, .45), (.9, .75), (1, .1), (1, -.8)])
    Q = np.linspace(.02, .985, 9); W = np.interp(Q, [0, .7, 1], [.0245, .0195, .0165])
    for sg in (1, -1):
        pts = [on(q, sg * np.interp(q, [0, .7, 1], [.0245, .0195, .0165]), .0002) for q in np.linspace(-.02, 1, 70)]; p = np.array([a for a, _ in pts]); nn = np.array([b for _, b in pts])
        for _ in range(4): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4; nn[1:-1] = (nn[:-2] + 2 * nn[1:-1] + nn[2:]) / 4
        strip(f'{name}_flap{"ab"[sg > 0]}', p, nn, .0170, 'leather', .0030)
        for i, q in enumerate(Q):
            c, nn_ = on(q, sg * W[i], .0028); t = np.cross(nn_, (0, 0, 1)); t /= np.linalg.norm(t); w = np.cross(t, nn_); th = np.linspace(0, math.pi / 2, 7)[:-1][::-1]; al = np.linspace(0, 2 * math.pi, 18, endpoint=False); r = .0056
            a, b = grid(np.array([c + nn_ * math.cos(x) * r * .85 + np.outer(np.cos(al) * math.sin(x) * r, t) + np.outer(np.sin(al) * math.sin(x) * r, w) for x in th]), cap1=True); fix(obj(f'{name}_stud{i}{"ab"[sg > 0]}', a, b, 'brass'))
            if i < len(Q) - 1: pts = [on(q + (Q[i + 1] - q) * t_, sg * (W[i] - (W[i] + W[i + 1]) * t_),   .0052 + (.0020 if sg > 0 else 0) * math.exp(-((t_ - .5) / .2) ** 2))[0] for t_ in np.linspace(0, 1, 14)]; tube(f'{name}_lace{i}{"ab"[sg > 0]}', pts, .0017, 'lace', S=8)
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
save('boots')
