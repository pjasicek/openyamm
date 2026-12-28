"""Neck, chest, low back, pelvis, collar bones and shoulder blades after the native stand (front, side, back): ten thin round ribs a side that run back, round and down forward, the upper seven
to the breastbone, the next to the open arch; big vertebrae with processes; two wide pelvis wings with an open bowl. trunk.py ribs|spine|pelvis|shoulder -> work/s_<name>.npz"""
from geo import *; from sdf import *; from lay import *; import skel
from skel import *
which = sys.argv[1]; OUT = Parts(which); FINE = 'fine' in sys.argv
def field(p, m, h): p = np.asarray(p, float)[:, :3]; return Field(p.min(0) - m, p.max(0) + m, h if not FINE else h * .8)
def cloud(pts, t, m=.02):
    """solid within t[i] of the points (a sheet of varying thickness)"""
    pts = np.asarray(pts, float); T = cKDTree(pts); t = np.broadcast_to(np.asarray(t, float), len(pts))
    def fn(x, y, z):
        s = np.broadcast_shapes(x.shape, y.shape, z.shape); q = np.stack([np.broadcast_to(a, s).ravel() for a in (x, y, z)], 1); d, i = T.query(q, k=4, distance_upper_bound=m); i = np.minimum(i, len(pts) - 1); w = 1 / (d ** 2 + 1e-8); w[~np.isfinite(d)] = 0
        return np.where(np.isfinite(d[:, 0]), d[:, 0] - (t[i] * w).sum(1) / np.maximum(w.sum(1), 1e-9), m).reshape(s)
    return Prim(pts.min(0) - t.max(), pts.max(0) + t.max(), fn)
def grid(*curves, n=60, k=30):
    """surface through curves (each a list of points): spline across them -> dense points (k, n, 3)"""
    C = np.array([spline(np.asarray(c, float), n) for c in curves]); return np.stack([spline(C[:, i], k) for i in range(n)], 1)
# ------------------------------------------------------------------ the column: centres of the bodies, straight from the native side view
COL = np.array([(0, .022, .930), (0, .020, .960), (0, .016, .990), (0, .014, 1.020), (0, .018, 1.060), (0, .030, 1.110), (0, .036, 1.155), (0, .024, 1.205), (0, .001, 1.245), (0, -.022, 1.278), (0, -.034, 1.310), (0, -.0435, 1.350), (0, -.0525, 1.390), (0, -.0610, 1.428), (0, -.0670, 1.456)]); col_ = spline(COL, 600)
def at(z): return np.array([np.interp(z, col_[:, 2], col_[:, i]) for i in range(3)])
def up_(z): return unit(at(z + .004) - at(z - .004))
LUM = [.9560, .9765, .9975, 1.0185]; THO = [1.0400 + .0198 * i for i in range(12)]; NEC = [1.2765 + .0246 * i for i in range(7)]
def vertebra(z, r, d, h, sp, spw, drop, tr, trz, neck=False):
    """body half-width r, half-depth d, half-height h; spine length sp; side processes tr long -> (add to field, low mesh)"""
    c, t = at(z), up_(z); b = np.cross(t, [1, 0, 0]); b = b * np.sign(b[1]); x = np.array([1., 0, 0]); f = lambda a, q, w: c + x * a + b * q + t * w
    def prim(F):
        F.add(tube([f(0, 0, -h * .94), f(0, 0, -h * .35), f(0, 0, h * .35), f(0, 0, h * .94)], [r, r * .84, r * .84, r], flat=(b, d / r)), k=.002)
        F.add(tube([f(0, d * .7, 0), f(0, d + sp * .45, -drop * .30), f(0, d + sp, -drop)], [spw * 1.5, spw, spw * 1.15], flat=(x, .62)), k=.003)
        for k in (1, -1): F.add(tube([f(k * r * .5, d * .75, 0), f(k * (r + tr * .5), d * .95 + trz * .4, .001), f(k * (r + tr), d + trz, 0)], [spw * 1.35, spw * .9, spw * 1.0]), k=.0025)
    n = 7 if neck else 6; g = math.sqrt(2 * math.pi / (n * math.sin(2 * math.pi / n))); a = 2 * math.pi * (np.arange(n) + .5) / n; ring = lambda s, w: [f(r * s * g * math.sin(q), d * s * g * math.cos(q) * (1 if math.cos(q) < .2 else .9), w) for q in a]; body = rings([ring(.99, -h), ring(.86, 0), ring(.99, h)] if neck or r > .021 else [ring(.95, -h), ring(.95, h)], caps=(True, True)); L = [outward(body)]
    def knob(p, w, hh, up, caps=(False, True)):                    # process: four-sided bar through the points p, half widths w, half heights hh, round end
        p = np.asarray(p); q = unit(np.gradient(p, axis=0)); R = []
        for a, d_, w_, h_ in zip(p, q, w, hh): o = unit(up - d_ * (up @ d_)); e = np.cross(d_, o); R.append([a + (e * w_ * math.cos(g_) + o * h_ * math.sin(g_)) * 1.18 for g_ in np.radians([0, 90, 180, 270])])
        return outward(rings(R, caps=caps))
    s = spw; full = neck or r > .021; L.append(knob([f(0, d * .55, 0), f(0, d + sp * .70, -drop * .7), f(0, d + sp + s * .55, -drop * 1.1)], (s * .9, s * 1.0, s * .55), (s * 1.6, s * 1.55, s * .8), t) if full else knob([f(0, d * .55, 0), f(0, d + sp + s * .3, -drop)], (s * 1.0, s * .8), (s * 1.6, s * 1.15), t))
    for k in (1, -1): L.append(knob([f(k * r * .5, d * .72, 0)] + ([f(k * (r + tr * .75), d * .94 + trz * .8, 0)] if r > .021 else []) + [f(k * (r + tr + s * .4), d + trz, 0)], (s * 1.1,) + ((s * 1.05, s * .6) if r > .021 else (s * .75,)), (s * 1.3,) + ((s * 1.15, s * .65) if r > .021 else (s * .8,)), t))
    return prim, join(*L)
if which == 'spine':
    from collections import OrderedDict
    for n, zs, pr in (('Lumbar', LUM, dict(r=.0235, d=.0170, h=.0095, sp=.018, spw=.0050, drop=.003, tr=.0105, trz=.002)), ('Chestbone', THO, None), ('Neck', NEC, None)):
        for i, z in enumerate(zs):
            if n == 'Chestbone': s = i / 11; pr = dict(r=.0190 - .0060 * s, d=.0150 - .0035 * s, h=.0092 - .0002 * s, sp=.016, spw=.0038, drop=.012, tr=.0095, trz=.006)
            if n == 'Neck': pr = dict(r=.0170, d=.0150, h=.0112, sp=.0190 + (.004 if i == 0 else 0), spw=.0046, drop=.006, tr=.0066, trz=.002, neck=True)
            pm, lo = vertebra(z, **pr); F = field([at(z)], .048, .0009); pm(F); F.noise(.0004, .012, 7 + i); v, f = F.mesh(); OUT.add(f'{n}.{i}', biggest(v, tri(f)), lo)
    # dark discs between the bodies: thin core inside the column, one piece per region; the rig blends it
    for n, a, b, r in (('Pad.low', .952, 1.045, .0115), ('Pad.neck', 1.262, 1.440, .0115)):
        z = np.linspace(a, b, 5 if n == 'Pad.low' else 6); m = outward(rings([[at(h) + np.array([r * math.sin(q), r * .8 * math.cos(q), 0]) for q in 2 * math.pi * np.arange(5) / 5] for h in z], caps=(True, True))); OUT.add(n, m, m)
    OUT.save()
# ------------------------------------------------------------------ ribs, breastbone, arch
W = [.050, .074, .091, .102, .109, .1125, .1135, .1130, .1095, .1020]
def yf(z): return np.interp(z, [1.02, 1.06, 1.15, 1.275, 1.29], [-.126, -.128, -.129, -.104, -.098])       # front line of the cage
STP = np.array([(0, -.101, 1.284), (0, -.107, 1.262), (0, -.114, 1.230), (0, -.121, 1.195), (0, -.126, 1.167), (0, -.128, 1.153)]); ARCH = np.array([(.006, -.128, 1.159), (.018, -.129, 1.140), (.037, -.128, 1.113), (.058, -.121, 1.087), (.074, -.108, 1.066), (.084, -.094, 1.054)])
def rib(i):
    s = i / 9; z = 1.2790 - .0196 * i; w = W[i]; drop = .034 + .050 * s; c = at(z); y0 = c[1] + .006; zf = z - drop
    if i < 7: e = np.array([0, 0, 0.]) + [.0075, 0, 0]; e[2] = 1.272 - .0185 * i; e[1] = np.interp(e[2], STP[::-1, 2], STP[::-1, 1]); e[2] = max(e[2], 1.158)
    elif i < 9: q = spline(ARCH, 100); e = q[int((.34, .80)[i - 7] * 99)]
    p = [(.011, y0, z), (w * .42, c[1] + .014 + .005 * s, z + .002), (w * .84, c[1] * .5 + .014, z - drop * .26), (w, -.026 - .012 * s, z - drop * .55)]
    if i < 9: fy = yf(zf); p += [(w * .84, fy * .70, z - drop * .84), (w * (.52 if i < 7 else .70), fy * (.93 if i < 7 else .86), z - drop * .99), tuple(e)]
    else: p += [(w * .90, -.075, z - drop * .86), (w * .78, -.094, z - drop * 1.0)]
    r = np.interp(np.linspace(0, 1, len(p)), [0, .15, .5, .85, 1], [.0044, .0046, .0049, .0045, .0042]); 
    if i == 9: r[-1] *= .75
    return np.array(p), r
if which == 'ribs':
    for i in range(10):
        p, r = rib(i); F = field(p, .012, .0011); F.add(tube(p, r, 44, ((0, 0, 1), 1.18))); F.noise(.0003, .010, i); lo = bar(p, r, 8 if i in (0, 9) else 9, 5, (0, 0, 1), fat=1.06); OUT.add(f'Rib.{i}.L', F.mesh(), lo)
    F = field(STP, .022, .0010); F.add(tube(STP, [.0130, .0118, .0082, .0090, .0092, .0040], 30, ((0, 1, 0), .48))); [F.groove(tube([(-.02, y - .006, z), (.02, y - .006, z)], .0004), .0012, .0016) for y, z in ((-.1185, 1.243),)]; F.noise(.0004, .012, 3)
    c = spline(np.c_[STP, [.0130, .0118, .0082, .0090, .0092, .0040]], 60); OUT.add('Sternum', F.mesh(), band(c[:, :3], c[:, 3], 7, 6, False, up=(0, 1, 0), flat=.52))
    F = field(ARCH, .012, .0010); r = [.0050, .0050, .0048, .0046, .0043, .0034]; F.add(tube(ARCH, r, 30)); F.noise(.0003, .010, 5); c = spline(np.c_[ARCH, r], 60); OUT.add('Arch.L', F.mesh(), bar(ARCH, r, 6, 5, (0, 0, 1))); OUT.save()
# ------------------------------------------------------------------ collar bone and shoulder blade
if which == 'shoulder':
    c = np.array([(.011, -.103, 1.2815), (.040, -.098, 1.2890), (.080, -.066, 1.2945), (.115, -.030, 1.2965), (.142, -.004, 1.2920)]); r = [.0078, .0058, .0052, .0060, .0068]; F = field(c, .014, .0010); F.add(tube(c, r, 40, ((0, 0, 1), .85))); F.noise(.0004, .012, 2); q = spline(np.c_[c, r], 60); OUT.add('Collar.L', F.mesh(), band(q[:, :3], q[:, 3], 8, 6, False, up=(0, 0, 1)))
    med = [(.036, .046, 1.287), (.029, .061, 1.264), (.031, .069, 1.232), (.041, .072, 1.201), (.054, .070, 1.177)]; mid = [(.072, .033, 1.288), (.072, .048, 1.262), (.071, .056, 1.232), (.068, .062, 1.204), (.061, .068, 1.179)]; lat = [(.112, .010, 1.283), (.116, .012, 1.262), (.103, .026, 1.232), (.086, .046, 1.203), (.068, .064, 1.179)]
    G = grid(med, mid, lat, n=70, k=50); a = np.linspace(0, 1, 50)[:, None]; t = np.broadcast_to(.0022 + .0022 * np.abs(2 * a - 1) ** 5, G.shape[:2]).copy(); t[:, :4] = .0036; F = Field(G.reshape(-1, 3).min(0) - .02, G.reshape(-1, 3).max(0) + [.055, .02, .03], .0011); F.add(cloud(G.reshape(-1, 3), t.ravel())); E = Field(F.lo, F.lo + (np.array(F.d.shape) - 1) * F.h, F.h); cor = tube([(.108, .008, 1.278), (.118, -.018, 1.287), (.126, -.036, 1.280)], [.0060, .0052, .0056], 14); E.add(cor).add(ell(SH + [-.0230, .003, .000], (.0100, .0130, .0165)), k=.010).cut(ball(SH, .0186), k=.002)
    F.add(tube([(.046, .057, 1.258), (.080, .053, 1.266), (.115, .040, 1.284), (.140, .020, 1.2935), (.151, .000, 1.2905)], [.0034, .0050, .0064, .0080, .0070], 30, ((0, 0, 1), .75)), k=.005)                                    # its spine, ending in the roof over the joint
    F.add(tube([(.108, .008, 1.278), (.118, -.018, 1.287), (.126, -.036, 1.280)], [.0060, .0052, .0056], 14), k=.004); F.add(ell(SH + [-.0230, .003, .000], (.0100, .0130, .0165)), k=.010); F.cut(ball(SH, .0186), k=.002); F.noise(.0004, .014, 4)
    v, f = F.mesh(); OUT.add('Scapula.L', biggest(v, tri(f)), join(sheet(G, t * 1.15, 6, 5, vlist=(0, .10, .36, .70, 1)), low(E, 72, edge=.0022), bar([(.046, .057, 1.258), (.080, .053, 1.266), (.115, .040, 1.284), (.140, .020, 1.2935), (.151, .000, 1.2905), (.1525, -.006, 1.2895)], [.0034, .0050, .0064, .0080, .0070, .0040], 7, 5, (0, 0, 1), flat=.8))); OUT.save()
# ------------------------------------------------------------------ pelvis: two wings, rings round the openings, sacrum
if which == 'pelvis':
    crest = [(.028, .061, .940), (.050, .056, .966), (.080, .036, .9755), (.109, .005, .966), (.1215, -.027, .940), (.1155, -.044, .908)]; mid = [(.026, .059, .915), (.050, .047, .928), (.078, .027, .930), (.101, .002, .919), (.1100, -.021, .902), (.1060, -.036, .885)]; inn = [(.024, .057, .888), (.040, .046, .873), (.056, .030, .863), (.071, .011, .858), (.083, -.008, .857), (.090, -.024, .860)]
    G = grid(crest, mid, inn, n=70, k=44); a = np.linspace(0, 1, 44)[:, None]; t = np.broadcast_to(.0030 + .0034 * np.clip(1 - a / .12, 0, 1) + .0030 * a ** 3, G.shape[:2]).copy(); F = Field((-.004, -.082, .762), (.134, .082, .986), .0013)
    F.add(tube([(.043, .040, .900), (.058, .024, .876), (.074, .008, .856)], [.0090, .0100, .0125], 16), k=.008); F.add(ell(HI + [-.004, .000, .002], (.0270, .0285, .0290)), k=.008)                                          # strut from the sacrum to the cup
    F.add(tube([HI + [-.012, -.014, .004], (.044, -.034, .846), (.020, -.046, .836), (.004, -.049, .826)], [.0100, .0072, .0074, .0092], 24), k=.006); F.add(tube([(.006, -.048, .830), (.0065, -.043, .806)], [.0080, .0070], 6), k=.004)         # upper branch, joint in front
    F.add(tube([HI + [-.010, .014, -.010], (.058, .022, .808), (.052, .014, .786)], [.0130, .0110, .0120], 16), k=.007); F.add(tube([(.050, .010, .785), (.034, -.014, .789), (.016, -.033, .800), (.006, -.043, .808)], [.0095, .0062, .0056, .0066], 20), k=.004)        # sit bone and lower branch: an open ring
    F.cut(box((-.02, 0, .87), (.0215, .2, .2))); E = Field(F.lo, F.lo + (np.array(F.d.shape) - 1) * F.h, F.h); E.add(ell(HI + [-.004, .000, .002], (.0270, .0285, .0290))).cut(ball(HI, .0216), k=.002).cut(box(HI + unit([.86, -.18, -.30]) * .0310, (.0215, .030, .030), np.stack([unit([.86, -.18, -.30]), unit(np.cross(unit([.86, -.18, -.30]), [0, 1, 0])), np.cross(unit([.86, -.18, -.30]), unit(np.cross(unit([.86, -.18, -.30]), [0, 1, 0])))], 1)), k=.002); RING = np.array([HI + [-.014, -.014, .004], (.044, -.034, .846), (.020, -.046, .836), (.0065, -.049, .824), (.0075, -.043, .806), (.016, -.033, .799), (.034, -.014, .789), (.051, .012, .787), (.057, .021, .806), HI + [-.010, .014, -.010]]); F.add(cloud(G.reshape(-1, 3), t.ravel()), k=.004); F.cut(ball(HI, .0216), k=.002).cut(box(HI + unit([.86, -.18, -.30]) * .0310, (.0215, .030, .030), np.stack([unit([.86, -.18, -.30]), unit(np.cross(unit([.86, -.18, -.30]), [0, 1, 0])), np.cross(unit([.86, -.18, -.30]), unit(np.cross(unit([.86, -.18, -.30]), [0, 1, 0])))], 1)), k=.002).noise(.0006, .016, 6)
    v, f = F.mesh(); OUT.add('Wing.L', biggest(v, tri(f)), join(sheet(G, t * 1.10, 9, 4, vlist=(0, .12, .50, 1)), low(E, 64, edge=.0030), bar(RING, [.0100, .0076, .0074, .0090, .0072, .0068, .0062, .0092, .0112, .0125], 13, 6, unit(np.cross(RING[2] - RING[0], RING[7] - RING[0])))))
    S = np.array([(0, .030, .950), (0, .044, .925), (0, .054, .895), (0, .052, .865), (0, .040, .842), (0, .028, .832)]); R = [.0400, .0360, .0255, .0155, .0085, .0040]; F = field(S, .05, .0012); F.add(tube(S, R, 34, ((0, 1, .25), .36))); F.add(ell((0, .024, .946), (.0215, .0165, .0100)), k=.005)
    for z in (.930, .908, .888, .868): c = np.array([np.interp(z, S[::-1, 2], S[::-1, i]) for i in range(3)]); F.add(ell(c + [0, .010, 0], (.0036, .0065, .0055)), k=.004); [F.groove(ell(c + [k * .0125 * (z - .80) / .11, s * .010, .004], (.0026, .006, .0026)), .0030, .003) for k in (1, -1) for s in (1, -1)]; F.groove(tube([c + [-.028, -.008, -.008], c + [.028, -.008, -.008]], .0004), .0008, .0016)
    F.noise(.0005, .014, 8); v, f = F.mesh(); OUT.add('Sacrum', biggest(v, tri(f)), wrap(F, [(0, .030, .950), (0, .037, .937), (0, .046, .921), (0, .053, .903), (0, .054, .885), (0, .052, .866), (0, .040, .842), (0, .031, .834)], (0, 1, 0), 10, reach=.06)); OUT.save()
