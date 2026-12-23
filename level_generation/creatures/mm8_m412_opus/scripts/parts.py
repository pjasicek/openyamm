"""Step 1c: boots, sash, belt, cuffs and hook: smooth, detailed surfaces (high). Writes work/parts.blend."""
exec(open(__file__.replace('parts.py', 'helpers.py')).read())
# ---------------------------------------------------------------- boots
def boot(s, k):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; name = 'Boot' + s; S = 64
    u = np.linspace(0, 2 * math.pi, S, endpoint=False); toe = J['foot' + s][1] - an; yaw = math.atan2(k * .20, 1.0)
    fw = np.array([math.sin(yaw), -math.cos(yaw), 0.]); sd = np.array([math.cos(yaw), math.sin(yaw), 0.])
    rows = []
    # shaft: along the shin from under the cuff to the ankle, slouched folds
    zt = np.linspace(.43, .125, 46)
    for i, z in enumerate(zt):
        t = (kn[2] - z) / (kn[2] - an[2]); c = kn + (an - kn) * t; c = np.array([c[0], c[1] + .016, z])
        w = float(np.interp(z, [.11, .15, .20, .28, .36, .43], [.054, .052, .055, .064, .070, .072])); dp = w * float(np.interp(z, [.11, .2, .43], [1.18, 1.10, 1.05]))
        a = u; slouch = ss(.33, .24, z) * ss(.12, .16, z)
        ph = 2 * math.pi * (z - .1) / .047; tilt = .9 * np.cos(a - .6 * k) + .35 * np.sin(2 * a + 1)
        f = slouch * (.0062 * np.sin(ph + tilt) + .003 * np.sin(ph * 1.7 + 2 * np.cos(a) + k)); fine = .0012 * noise(a * 1.0, np.full(S, z * 60), 4 + k, 5, 1, 3)
        rows.append(c + np.outer(np.cos(a) * (w + f + fine), sd) + np.outer(np.sin(a) * (dp + f + fine), fw))
    # foot: rings turn from horizontal to the vamp
    L = .185; heel = -.078
    # built as an implicit-looking loft: sections across the foot from heel to toe, joined to the shaft by a voxel union
    v, f = grid(np.array(rows)[::-1], cap0=True, cap1=True); shaft = fix(obj(name + '_shaft', v, f, 'leather')); del shaft['grid']
    secs = []; X = np.linspace(0, 1, 40)
    for x in X:
        y = heel + (L - heel + .02) * x
        hw = np.interp(x, [0, .03, .12, .30, .50, .68, .82, .92, .98, 1], [.014, .032, .044, .047, .045, .050, .049, .039, .021, .004])
        top = np.interp(x, [0, .03, .10, .25, .40, .52, .66, .80, .92, .98, 1], [.070, .120, .150, .158, .128, .096, .075, .067, .056, .041, .026]); bot = .020
        a = np.linspace(0, 2 * math.pi, 40, endpoint=False); ca, sa = np.cos(a), np.sin(a); pw = .72
        px = np.sign(ca) * np.abs(ca) ** pw * hw; h = (top - bot) / 2; pz = bot + h + np.sign(sa) * np.abs(sa) ** np.where(sa < 0, .45, .95) * h
        cr = .0022 * np.exp(-((x - .60) / .10) ** 2) * np.sin((x - .5) * 150) * np.clip(sa, 0, 1)     # creases where the toes bend
        skew = -.010 * math.sin(math.pi * x) * k
        secs.append(np.array([an[0], an[1], 0]) + np.outer(px + skew, sd) + np.outer(np.full(40, y), fw) + np.outer(pz + cr, (0, 0, 1)))
    v, f = grid(np.array(secs), cap0=True, cap1=True); foot = fix(obj(name + '_foot', v, f, 'leather'))
    bpy.ops.object.select_all(action='DESELECT'); foot.select_set(True); shaft.select_set(True); bpy.context.view_layer.objects.active = shaft; bpy.ops.object.join()
    o = shaft; o.name = name
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0035; bpy.ops.object.modifier_apply(modifier='r')
    m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 7; bpy.ops.object.modifier_apply(modifier='s')
    for p in o.data.polygons: p.use_smooth = True
    # sole and heel
    out = []
    for x in np.linspace(0, 1, 44):
        y = heel - .004 + (L - heel + .030) * x; hw = np.interp(x, [0, .02, .10, .30, .50, .68, .82, .92, .98, 1], [.014, .031, .043, .042, .045, .054, .053, .043, .025, .006]); out.append((y, hw, -.010 * math.sin(math.pi * x) * k))
    def slab(nm, z0, z1, sel, ins=0.0):
        r = [q for i, q in enumerate(out) if sel(i / 43)]; loop = [(q[1] - ins + q[2], q[0]) for q in r] + [(-q[1] + ins + q[2], q[0]) for q in r[::-1]]
        lp = np.array([np.array([an[0], an[1], 0]) + a * sd + b * fw for a, b in loop]); rows = np.array([lp + (0, 0, z0), lp + (0, 0, z0 + .002), lp + (0, 0, z1 - .002), lp + (0, 0, z1)])
        c = lp.mean(0); rows[0] = c + (rows[0] - c) * .985; rows[-1] = c + (rows[-1] - c) * .985; rows[0][:, 2] = z0; rows[-1][:, 2] = z1
        n = len(lp); v = rows.reshape(-1, 3); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [tuple(range(n))[::-1], tuple(3 * n + j for j in range(n))]
        return fix(obj(name + nm, v, f, 'sole'))
    slab('_sole', .012, .024, lambda x: True); slab('_heel', 0, .013, lambda x: x < .30, .002); slab('_ball', .002, .013, lambda x: x > .42, .003)
    # turned-down cuff: flares outwards and down over the shaft
    rows = []; prof = [(.462, .071, 0), (.470, .078, .1), (.472, .086, .2), (.466, .093, .3), (.44, .098, .5), (.40, .104, .7), (.36, .111, .9), (.332, .1165, 1), (.329, .114, 1), (.334, .1095, 1), (.37, .103, .8), (.42, .092, .5), (.45, .080, .3)]
    pr = spline([(a, b, c) for a, b, c in prof], 52)
    for z, w, fl in pr:
        t = (kn[2] - z) / (kn[2] - an[2]); c = kn + (an - kn) * min(t, .30); c = np.array([c[0], c[1] + .010, 0]); wav = fl * (.0045 * np.sin(3 * u + k) + .003 * np.sin(5 * u + 2 * k + 1)); dz = fl * (.008 * np.cos(u * 1 + 2.2) + .004 * np.sin(3 * u + 1 + k))
        rows.append(c + np.outer(np.cos(u) * (w + wav), sd) + np.outer(np.sin(u) * (w * 1.10 + wav), fw) + np.outer(z + dz - .012 * np.sin(u) * (z - .40) * 3, (0, 0, 1)))
    v, f = grid(np.array(rows)); fix(obj(name + '_cuff', v, f, 'leather'))
for s, k in (('.L', 1), ('.R', -1)): boot(s, k)

# ---------------------------------------------------------------- waist: sash with folds, belt over it, knot and two tails
WZ = 1.030; S = 160; u = np.linspace(0, 2 * math.pi, S, endpoint=False)
def waist(z, off):
    """Outline of the trunk at height z pushed out by off (rays from the axis onto the body, smoothed)."""
    r = np.empty(S); c = Vector((0, -.022, z))
    for i, a in enumerate(u):
        d = Vector((math.cos(a), math.sin(a), 0)); h = BV.ray_cast(c + d * .27, -d); r[i] = .27 - h[3]
    F = np.fft.rfft(r); F[7:] = 0; r = np.fft.irfft(F, S) + off
    return np.c_[np.cos(u) * r, -.022 + np.sin(u) * r, np.full(S, z)], r
prof = spline([(-.060, .017, 0), (-.057, .025, 0), (-.048, .030, 0), (-.03, .031, 1), (0, .031, 1), (.03, .031, 1), (.048, .029, 0), (.056, .023, 0), (.058, .014, 0)], 40)
rows = []
for dz, off, mid in prof:
    ring, r = waist(WZ + dz, 0); q = dz / .05; a = u
    fold = .0042 * np.sin(q * 7.5 + 1.1 * np.sin(a + .7) + .8 * np.sin(2 * a)) + .0026 * np.sin(q * 13 + 1.9 * np.cos(a - .5) + 2 * np.sin(3 * a)); drop = -.010 * np.sin(a) * -1 * .6 + .004 * np.sin(2 * a + 1)
    rr = off + fold * mid; d = np.c_[np.cos(a), np.sin(a), 0 * a]; rows.append(ring + d * rr[:, None] + np.c_[0 * a, 0 * a, drop])
v, f = grid(np.array(rows)); fix(obj('Sash', v, f, 'sash'))
rows = []; bp = [(-.0185, .034), (-.0195, .0385), (-.016, .0405), (.016, .0405), (.0195, .0385), (.0185, .034)]
for dz, off in bp:
    ring, r = waist(WZ + .004 + dz, 0); d = np.c_[np.cos(u), np.sin(u), 0 * u]; rows.append(ring + d * off + np.c_[0 * u, 0 * u, .006 * np.sin(u) + .004 * np.sin(2 * u + 1)])
v, f = grid(np.array(rows)); fix(obj('Belt', v, f, 'belt'))
def at(deg, z, off):
    a = math.radians(deg); ring, r = waist(z, off); i = int(round((a % (2 * math.pi)) / (2 * math.pi) * S)) % S; n = np.array([math.cos(a), math.sin(a), 0]); return ring[i], n
# buckle, to his right of the knot
p0, n0 = at(-103, WZ + .004, .0455); tx = np.cross((0, 0, 1), n0); r = .028
loop = [p0 + tx * a + np.array([0, 0, b]) for a, b in [(-.021, -.026), (.021, -.026), (.0245, -.0225), (.0245, .0225), (.021, .026), (-.021, .026), (-.0245, .0225), (-.0245, -.0225)]]
tube('Buckle', loop, .0036, 'brass', up=n0, S=10, closed=True); tube('Buckle_pin', [p0 - tx * .022 + n0 * .003, p0 + n0 * .0045, p0 + tx * .024 + n0 * .003], .0024, 'brass', up=n0, S=8)
# knot
kp, kn_ = at(-76, WZ - .004, .044); kt = np.cross((0, 0, 1), kn_)
S2 = 48; rows = []
for x in np.linspace(-1, 1, 30):
    a = np.linspace(0, 2 * math.pi, S2, endpoint=False); w = math.sqrt(max(0, 1 - abs(x) ** 2.6)); fold = 1 + .10 * np.sin(5 * a + 3 * x) + .05 * np.sin(9 * a - 4 * x)
    rows.append(kp + np.outer(np.cos(a) * w * .027 * fold, kt) + np.outer(np.sin(a) * w * .023 * fold, kn_) + np.array([0, 0, x * .034]))
v, f = grid(np.array(rows)[1:-1], cap0=True, cap1=True); fix(obj('Knot', v, f, 'sash'))
def leg_surface(x, z, off):
    h = BV.ray_cast(Vector((max(x, .085), -1, z)), Vector((0, 1, 0))); return np.array([x, -1 + h[3] - off, z])
s0 = kp + kn_ * .006
tail('Tail_long', s0, [s0 + (0, 0, -.012), leg_surface(.075, .955, .052), leg_surface(.100, .87, .046), leg_surface(.130, .77, .044), leg_surface(.158, .68, .046), leg_surface(.172, .625, .046)], ([0, .1, .45, .8, 1], [.014, .024, .040, .049, .038]), .050, .4, nrm=kn_)
tail('Tail_short', s0, [s0 + (-.008, .004, -.012), leg_surface(.030, .955, .056), leg_surface(.028, .89, .050), leg_surface(.026, .815, .048)], ([0, .15, .6, 1], [.013, .021, .031, .033]), -.024, 2.1, nrm=kn_)

# ---------------------------------------------------------------- cuffs of the sleeves and the hook
def fr(s):
    e, w = J['lowerarm01' + s][0], J['wrist' + s][0]; d = (w - e) / np.linalg.norm(w - e); x = np.cross(d, (0, -1, 0)); x /= np.linalg.norm(x); return e, w, d, x, np.cross(d, x)
for s, k in (('.L', 1), ('.R', -1)):
    e, w, d, x, y = fr(s); L = np.linalg.norm(w - e); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); rows = []
    pr = spline([(-.098, .072, 0), (-.104, .0800, 0), (-.099, .0850, .3), (-.055, .0865, 1), (-.012, .0885, .7), (.002, .0875, .4), (.008, .0830, .2), (.004, .0780, 0), (-.03, .0700, 0), (-.055, .066, 0)], 46)
    for t, r, m in pr:
        wob = m * (.0022 * np.sin(3 * a + k) + .0014 * np.sin(7 * a + 9 * t * 10) + .0012 * np.sin(11 * a + 2)); q = w + d * (t + .004); sl = .006 * np.cos(a + .8)
        rows.append(q + np.outer(np.cos(a) * (r + wob), x) + np.outer(np.sin(a) * (r + wob) * 1.06, y) + np.outer(sl, d))
    v, f = grid(np.array(rows)); fix(obj('Cuff' + s, v, f, 'shirt'))
e, w, d, x, y = fr('.L'); a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
cup = spline([(-.035, .042, 0), (-.005, .0455, 0), (.004, .0470, 0), (.010, .0470, 0), (.014, .0445, 0), (.030, .0420, 0), (.050, .0330, 0), (.062, .0220, 0), (.066, .0165, 0), (.070, .0165, 0), (.074, .0190, 0), (.081, .0190, 0), (.085, .0150, 0), (.092, .0100, 0)], 60)
v, f = grid(np.array([w + d * t + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r, y) for t, r, _ in cup]), cap0=True, cap1=True); fix(obj('Hook_cup', v, f, 'steel'))
fwd = np.array([0, -1, 0]) - d * (d @ np.array([0, -1, 0])); fwd /= np.linalg.norm(fwd); q = w + d * .086
hk = [(0, 0), (.022, .004), (.048, .010), (.072, .006), (.094, -.008), (.116, -.012), (.136, -.002), (.146, .018), (.143, .040), (.128, .055), (.110, .058)]
c = spline([q + d * t + fwd * s for t, s in hk], 90); rad = np.interp(np.linspace(0, 1, 90), [0, .1, .5, .8, .95, 1], [.0095, .0088, .0078, .0062, .0030, .0008]); tube('Hook', c, rad, 'steel', up=x, S=18)
print('PARTS', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/parts.blend'))
