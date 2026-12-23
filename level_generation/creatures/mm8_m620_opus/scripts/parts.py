"""Step 1e: short boots (slouched shaft, turned-down cuff, sole, heel, seam welt) and the cord round the waist with knot, bow and two
ends. Detailed surfaces. Needs work/torn_trousers.blend for the waist line. Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
def wob(a, z, s): return np.sin(2 * a + 31 * z + s) * .5 + np.sin(3 * a - 47 * z + 2.1 * s) * .3 + np.sin(5 * a + 23 * z + .7 * s) * .2
def boot(s, k):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 72; u = np.linspace(0, 2 * math.pi, S, endpoint=False); tj = J['toe2-1' + s][0]; yaw = math.atan2((tj - an)[0], -(tj - an)[1]); fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.]); ca, sa = np.cos(u), np.sin(u)
    axis = lambda z: kn + (an - kn) * ((kn[2] - z) / (kn[2] - an[2])); C = lambda z: np.array([*(axis(z)[:2] + np.array([0, .010])), z])
    rows = []
    for z in np.linspace(.234, .118, 38):                  # shaft: loose round the shin, two or three slouched folds above the ankle
        w = float(np.interp(z, [.115, .15, .19, .25], [.049, .049, .054, .056])); dp = w * float(np.interp(z, [.115, .19, .25], [1.22, 1.14, 1.12])); q = ss(.225, .185, z) * ss(.112, .135, z); ph = 2 * math.pi * z / .038 + 1.1 * np.cos(u - .7 * k) + .5 * np.sin(2 * u + 1.3 * k); f = q * (.0062 * np.sin(ph) * (.7 + .5 * np.sin(u + k)) + .0018 * np.sin(1.9 * ph + 2 * ca)) + .0007 * wob(u, z, k); rows.append(C(z) + np.outer(ca * (w + f), sd) + np.outer(sa * (dp + f), fw))
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_s', v, f, 'leather'))
    L, heel = .178, -.076; secs = []
    prof_w = ([0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.014, .031, .042, .044, .043, .049, .047, .037, .021, .005]); prof_h = ([0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.066, .112, .138, .145, .118, .090, .072, .063, .052, .040, .028])
    bv = vco(body.data) - [an[0], an[1], 0]; bv = bv[(bv[:, 0] + an[0]) * k > 0]; bv = bv[bv[:, 2] < .16]; ba, bb = bv @ fw, bv @ sd; heel = min(heel, ba.min() - .008); L = max(L, ba.max() - .004); QF = np.linspace(0, 1, 46); fit = []
    for q in QF:                                           # the sections clear the foot inside: half width, middle, top
        yv = heel + (L - heel + .018) * q; m = np.abs(ba - yv) < .014; lowm = m & (bv[:, 2] < .10); mid0 = -.009 * math.sin(math.pi * q) * k; hw = np.interp(q, *prof_w); top = np.interp(q, *prof_h); mid = mid0
        if lowm.sum() > 4: lo_, hi_ = bb[lowm].min() - .0085, bb[lowm].max() + .0085; mid = (lo_ + hi_) / 2; hw = max(hw, (hi_ - lo_) / 2)
        if m.sum() > 4 and yv > .02: top = max(top, bv[m][:, 2].max() + .013 + .010)
        fit.append((hw, mid, top))
    fit = np.array(fit)
    for _ in range(5): fit[1:-1] = .25 * fit[:-2] + .5 * fit[1:-1] + .25 * fit[2:]
    for q in QF:
        yv = heel + (L - heel + .018) * q; hw, md, top = (np.interp(q, QF, fit[:, c_]) for c_ in range(3)); bot = .022; h = (top - bot) / 2; px = np.sign(ca) * np.abs(ca) ** .74 * hw; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h
        cr = .0026 * gau(q - .60, .085) * np.sin((q - .5) * 130 + .8 * ca) * np.clip(sa + .25, 0, 1) + .0010 * wob(u, q * .3, k + 2) * np.clip(sa + .2, 0, 1); secs.append(np.array([an[0], an[1], 0]) + np.outer(px + md, sd) + np.outer(np.full(S, yv), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_f', v, f, 'leather')); only(shaft); foot.select_set(True); bpy.ops.object.join(); o = shaft; o.name = name
    app(o, 'REMESH', mode='VOXEL', voxel_size=.0032); app(o, 'SMOOTH', factor=.5, iterations=6); me = o.data; v = vco(me); n = vno(me); r = v - [an[0], an[1], 0]; a, b = r @ fw, r @ sd
    # seams: toe cap round the vamp, side seam up from the sole; a raised welt with a groove beside it
    q = (a - heel) / (L - heel); s1 = np.abs(a - (.070 - 1.6 * b * b / .05 * .6)); s2 = np.abs(a + .012 - (v[:, 2] - .03) * .25); d = .0016 * gau(s1, .0022) - .0014 * gau(s1 - .0045, .0018); m = (v[:, 2] > .03) & (n[:, 2] > -.3); side = np.abs(b) > .028; setco(me, v + n * (d * m * (v[:, 2] < .115) + (.0014 * gau(s2, .002) - .0012 * gau(s2 - .004, .0017)) * side * (v[:, 2] < .125) * m)[:, None]); [setattr(p, 'use_smooth', True) for p in me.polygons]
    out = []
    for q in np.linspace(0, 1, 44): out.append((heel - .004 + (L - heel + .028) * q, np.interp(q, QF, fit[:, 0]) + .0045, np.interp(q, QF, fit[:, 1])))
    def slab(nm, z0, z1, sel, ins=0.):
        r_ = [q for i, q in enumerate(out) if sel(i / 43)]; lp = [(q[1] - ins + q[2], q[0]) for q in r_] + [(-q[1] + ins + q[2], q[0]) for q in r_[::-1]]; lp = np.array([np.array([an[0], an[1], 0]) + a_ * sd + b_ * fw for a_, b_ in lp]); c = lp.mean(0) * [1, 1, 0]; rows = []
        for zz, f_ in ((z0, .985), (z0 + .002, 1), ((z0 + z1) / 2, 1.004), (z1 - .002, 1), (z1, .982)): w_ = c + (lp - c) * f_; w_[:, 2] = zz; rows.append(w_)
        nn = len(lp); v = np.array(rows).reshape(-1, 3); f = [(i * nn + j, i * nn + (j + 1) % nn, (i + 1) * nn + (j + 1) % nn, (i + 1) * nn + j) for i in range(4) for j in range(nn)] + [tuple(range(nn))[::-1], tuple(4 * nn + j for j in range(nn))]; me = bpy.data.meshes.new(nm); me.from_pydata([tuple(map(float, x)) for x in v], [], f); ob = bpy.data.objects.new(name + nm, me); sc.collection.objects.link(ob); me.materials.append(mat('sole')); fix(ob)
    slab('_sole', .013, .026, lambda q: True); slab('_heel', 0, .014, lambda q: q < .29, .002); slab('_ball', .003, .014, lambda q: q > .40, .003)
    rows = []; prof = [(.205, .057, 0), (.232, .0585, 0), (.243, .062, .1), (.247, .067, .25), (.243, .0725, .4), (.225, .0755, .6), (.200, .0775, .8), (.176, .0790, 1), (.172, .0765, 1), (.176, .0725, 1), (.200, .070, .8), (.222, .067, .5)]      # turned-down cuff
    for z, w, fl in spline(prof, 60): wv = fl * (.0046 * np.sin(2 * u + k) + .0042 * np.sin(5 * u + 2 * k + 1 + 14 * (z - .2)) + .0022 * np.sin(9 * u + k - 22 * (z - .2))) ; dz = fl * (.010 * np.cos(u + 2.2) + .007 * np.sin(3 * u + 1 + k) + .003 * np.sin(7 * u + 2 * k)) + .004 * np.sin(2 * u + 2 * k); rows.append(C(.2) * [1, 1, 0] + (axis(z) - axis(.2)) * [1, 1, 0] + np.outer(ca * (w + wv), sd) + np.outer(sa * (w * 1.10 + wv), fw) + np.outer(z + dz, (0, 0, 1)))
    v, f = grid(np.array(rows), close_v=True); o = fix(obj(name + '_cuff', v, f, 'leather'))
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)
# ---- the cord: two turns lying on the gathered waist
with bpy.data.libraries.load(str(P / 'work/torn_trousers.blend')) as (a, b): b.objects = ['Trousers']
TR = b.objects[0]; tv = vco(TR.data); YC = -.005; S = 180; u = np.linspace(-math.pi, math.pi, S, endpoint=False)
def ring(z, off):
    m = np.abs(tv[:, 2] - z) < .012; a = np.arctan2(tv[m, 0], -(tv[m, 1] - YC)); r = np.hypot(tv[m, 0], tv[m, 1] - YC); R = np.array([np.max(r[np.abs((a - q + math.pi) % (2 * math.pi) - math.pi) < .09]) for q in u]); F = np.fft.rfft(R); F[14:] = 0; R = np.fft.irfft(F, S) + off; return R
Z0 = 1.050; tilt = lambda q: .004 * np.cos(q) + .003 * np.sin(2 * q); pt = lambda q, R, z: np.array([math.sin(q) * R, YC - math.cos(q) * R, z])
for i, (dz, off, ph) in enumerate(((.0075, .0030, 0), (-.0075, .0036, 1.3))):
    R = ring(Z0 + dz, off); c = np.array([pt(q, R[j], Z0 + dz + tilt(q) + .0022 * math.sin(3 * q + ph)) for j, q in enumerate(u)]); tube(f'Cord_{i + 1}', c, .0072, 'cord', S=18, closed=True, sq=.62, rib=.10, ribs=3, twist=0)
R = ring(Z0, .010); K = pt(-.02, R[S // 2], Z0) + np.array([0, -.004, 0])
rows = []; a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
for q in np.linspace(-1, 1, 24)[1:-1]: w = (1 - abs(q) ** 2.6) ** .5; fd = 1 + .10 * np.sin(4 * a + 2.5 * q) + .06 * np.sin(7 * a - 3 * q); rows.append(K + np.outer(np.cos(a) * w * .0135 * fd, (1, 0, .15)) + np.outer(np.sin(a) * w * .0085 * fd, (0, 1, 0)) + np.array([0, 0, q * .0135]))
v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Knot', v, f, 'cord'))
front = lambda p, off: np.array([p[0], -.6 + BVT.ray_cast(Vector((p[0], -.6, p[2])), Vector((0, 1, 0)))[3] - off, p[2]]); BVT = tree(TR)
def lie(pts, off): return [K + np.array([0, -.004, 0])] + [front(K + np.array(p), o_) for p, o_ in zip(pts, off)]
for nm, pts, off in (('Loop.L', [(.014, 0, -.010), (.027, 0, -.030), (.026, 0, -.052), (.013, 0, -.052), (.006, 0, -.030)], [.012, .012, .008, .010, .014]), ('Loop.R', [(-.013, 0, -.008), (-.028, 0, -.024), (-.030, 0, -.043), (-.018, 0, -.046), (-.007, 0, -.026)], [.012, .012, .008, .010, .014])):
    c = spline(lie(pts, off) + [K + np.array([0, -.002, -.004])], 60); tube(nm, c, .0052, 'cord', up=(0, -1, 0), S=12, sq=1.25)
for nm, pts, off in (('End.L', [(.004, 0, -.020), (.012, 0, -.060), (.011, 0, -.110), (.018, 0, -.158)], [.013, .010, .009, .010]), ('End.R', [(-.004, 0, -.020), (-.014, 0, -.050), (-.020, 0, -.090), (-.017, 0, -.128)], [.016, .011, .010, .010])):
    c = spline(lie(pts, off), 60); q = np.linspace(0, 1, 60); tube(nm, c, np.interp(q, [0, .93, .97, 1], [.0052, .0058, .0072, .0050]), 'cord', up=(0, -1, 0), S=12, sq=1.35)
for x in (TR, body): bpy.data.objects.remove(x)
print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
