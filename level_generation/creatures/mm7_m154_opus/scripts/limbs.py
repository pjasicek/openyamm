"""Step 1e: mail sleeves, bare right hand, gauntlet on the left, boots, bare thighs and linen briefs. Writes work/limbs.blend."""
import sys; exec(open(__file__.replace('limbs.py', 'kit.py')).read())
start(); B = body_trees(); TAU = 2 * math.pi
WR = lambda t: float(np.interp(t, [1.45, 1.6, 1.8, 1.9, 2.0], [.07, .044, .036, .031, .030]))      # the thumb's ball does not widen a sleeve
WC = lambda t: float(np.interp(t, [1.45, 1.6, 1.8, 1.9, 2.0], [.07, .046, .039, .0365, .0360]))
def limb(tree, pts, ts, n, off, up, xm=.14, cap=None):
    """Rings round a polyline of joints: ts counts joints (1.5 = halfway from the second to the third). Returns (rows, centres, tangents)."""
    pts = np.asarray(pts, float); out, cs, tg = [], [], []; a = np.arange(n) / n * TAU
    for t in ts:
        i = min(int(t), len(pts) - 2); f = t - i; c = pts[i] * (1 - f) + pts[i + 1] * f; d0 = unit(pts[i + 1] - pts[i]); dj = d0
        for j in range(1, len(pts) - 1): w = np.clip(1 - abs(t - j) / .25, 0, 1); dj = unit(dj * (1 - w) + unit(unit(pts[j + 1] - pts[j]) + unit(pts[j] - pts[j - 1])) * w)
        t_, x, y = frame(dj, up); r = []
        for b in a: d = x * math.cos(b) + y * math.sin(b); h = cast(tree, c, d, xm, .05); r.append(np.linalg.norm(h - c))
        r = np.minimum(np.array(r), cap(t)) if cap else np.array(r); r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; o_ = off(t, a) if callable(off) else off; out.append(c + (np.outer(np.cos(a), x) + np.outer(np.sin(a), y)) * (r + o_)[:, None] if np.ndim(r + o_) else 0); cs.append(c); tg.append(dj)
    return np.array(out), np.array(cs), np.array(tg)
def lift(rows, tree, gap):                                  # stays gap over a tree of garments
    for x in rows.reshape(-1, 3):
        h = tree.find_nearest(Vector(x), .04)
        if h[0]: d = (Vector(x) - h[0]).dot(h[1]); x += np.array(h[1]) * max(0, gap - d)
    return rows
for s, k in (('L', 1), ('R', -1)):
    A = [J['upperarm01.' + s][0], J['lowerarm01.' + s][0], J['wrist.' + s][0]]; up = [0, -1, 0]; ln = np.linalg.norm(A[1] - A[0])
    # ---- mail sleeve
    N = 14; ts = [.40, .56, .70, .84, .94, 1.04, 1.14, 1.28, 1.46, 1.66, 1.84, 1.965] if s == 'R' else [.40, .56, .70, .84, .94, 1.04, 1.14, 1.28, 1.44, 1.60, 1.70]
    of = lambda t, a: .0062 + .0035 * math.exp(-((t - 1.62) / .22) ** 2) + .002 * math.exp(-((t - .72) / .2) ** 2) + (.0015 if t > 1.9 else 0)
    rows, cs, tg = limb(B[s], A, ts, N, of, up, .085, WR); C = Cage(); dn = np.array([0, 0, -1.])
    for r_, t in enumerate(ts):                             # the weight of the rings: it bags under the elbow and over the wrist, between them it lies close
        q = rows[r_] - cs[r_]; low_ = np.clip(unit(q) @ unit(dn - tg[r_] * (dn @ tg[r_])), 0, 1)[:, None]; rows[r_] += dn * low_ * (.0085 * math.exp(-((t - 1.10) / .13) ** 2) + .0060 * math.exp(-((t - 1.78) / .10) ** 2)) + unit(q) * (.0024 * math.cos(math.pi * r_) * (math.exp(-((t - 1.04) / .16) ** 2) + math.exp(-((t - 1.76) / .13) ** 2)))
    if s == 'R': rows[-1] += tg[-1] * (.0042 * np.array([.4, -.9, .2, 1, .1, -.6, .8, -.2, -1, .3, .9, -.4, .6, -.7]))[:, None]      # no straight end
    if s == 'R':                                            # the cut edge at the wrist: 4 mm thick, then back to the skin
        c, t = cs[-1], tg[-1]; r1 = c + (rows[-1] - c) * .93 + t * .0018; r2 = c + (rows[-1] - c) * .84 - t * .012; rows = np.vstack([rows, r1[None], r2[None]])
    i = C.grid(rows, 'mail', flip=False); (s == 'R') and C.crease(i[len(ts) - 1], .5)
    par = np.vstack([cs, cs[-1:] + tg[-1] * .02])
    def slack(v, n, o, cs=cs, tg=tg):                       # the mail hangs in shallow rolls at the elbow and over the wrist
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cs, axis=0), axis=1))]; d = np.linalg.norm(v[:, None] - cs[None], axis=2); i = d.argmin(1); x = L[i] + ((v - cs[i]) * tg[i]).sum(1); el = L[5]; f, u_, w_ = frame(tg[5], [0, -1, 0]); g = ((v - cs[i]) @ u_) / np.maximum(d.min(1), .01)
        h = .0030 * np.sin((x - el) * 230 + 2.2 * g) * np.exp(-((x - el) / .035) ** 2) * ss(-.6, .6, g) + .0024 * np.sin(x * 230 + g * 2.6 + 1) * np.exp(-((x - L[-3]) / .05) ** 2) + noise(x * 26, g * 2.2, 21, 5, 1, 3) * .0011; return v + n * (h * (.0 + (d.min(1) > .012)))[:, None]
    o, l = part('Mail.' + s, C, 3, slack); outward(o); outward(l)
    # ---- hand: the skin itself; on the left it grows into a leather glove
    keep = [p for p in B['pol'] if all(B['co'][j][0] * k > .3 for j in p) and any(B['lab'][j].startswith(('finger', 'metacarpal', 'wrist')) or B['lab'][j].startswith('lowerarm02') and (B['co'][j] - A[2]) @ unit(A[2] - A[1]) > -.050 for j in p)]
    us = sorted({j for p in keep for j in p}); ix = {a: b for b, a in enumerate(us)}; C = Cage(); C.add(B['co'][us]); C.face([[ix[j] for j in p] for p in keep], 'skin' if s == 'R' else 'suede'); lab = [B['lab'][j] for j in us]
    K = {f: (J[f'finger{f}-1.' + s][0], J[f'finger{f}-2.' + s][0], J[f'finger{f}-3.' + s][0], J[f'finger{f}-3.' + s][1]) for f in range(1, 6)}; pn = unit(np.cross(K[2][0] - A[2], K[5][0] - A[2])) * k; back = pn if pn @ np.array([k, 0, .2]) > 0 else -pn; fd = unit(np.mean([K[f][0] for f in range(2, 6)], 0) - A[2])
    def handform(v, n, o, s=s):
        h = np.zeros(len(v))
        if s == 'R':                                       # knuckles, tendons and a vein: a man's hand
            for f in range(2, 6):
                h += .0011 * np.exp(-((v - K[f][0] - back * .010) ** 2).sum(1) / .0075 ** 2) + .0006 * np.exp(-((v - K[f][1] - back * .007) ** 2).sum(1) / .0055 ** 2)
                a_, b_ = A[2] + (K[f][0] - A[2]) * .35 + back * .012, K[f][0] + back * .012; t = np.clip((v - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); d = np.linalg.norm(v - a_ - np.outer(t, b_ - a_), axis=1); h += .0010 * np.exp(-(d / .0032) ** 2) * ((n @ back) > .2)
        else:                                              # leather: 1.7 mm thick, three points on the back, creases at the joints, a seam along the fingers' sides
            h += .0017 + .0006 * noise((v @ fd) * 90, (v @ back) * 70 + (v @ np.cross(fd, back)) * 60, 31)
            for f in range(1, 6):
                for j in (1, 2):
                    d = np.linalg.norm(v - K[f][j], axis=1); al = (v - K[f][j]) @ unit(K[f][j + 1] - K[f][j - 1]); h += -.0007 * np.exp(-(al / .0013) ** 2) * (d < .014) - .0005 * np.exp(-((np.abs(al) - .0045) / .0012) ** 2) * (d < .014)
            for f in (2, 3, 4):
                a_, b_ = A[2] + (K[f][0] - A[2]) * .45 + back * .012, K[f][0] * .97 + A[2] * .03 + back * .013; t = np.clip((v - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1); d = np.linalg.norm(v - a_ - np.outer(t, b_ - a_), axis=1); h += .0012 * np.exp(-(d / .0016) ** 2) * ((n @ back) > .2)
            wl = (v - A[2]) @ fd; h += .0014 * np.sin(wl * 420) * np.exp(-((wl + .004) / .016) ** 2)
        if s == 'L':                                       # no nails through the leather
            tip = np.zeros(len(v))
            for f in range(1, 6): d = np.linalg.norm(v - K[f][3], axis=1); tip = np.maximum(tip, ss(.016, .010, d))
            E_ = np.array([e.vertices[:] for e in o.data.edges]); cnt = np.bincount(E_.ravel(), minlength=len(v))[:, None]; v = v.copy()
            for _ in range(14): a_ = np.zeros_like(v); np.add.at(a_, E_[:, 0], v[E_[:, 1]]); np.add.at(a_, E_[:, 1], v[E_[:, 0]]); v += (tip * .6)[:, None] * (a_ / cnt - v)
            h += .0010 * tip
        return v + n * h[:, None]
    o, l = part('Hand.' + s, C, 2, handform); bpy.data.objects.remove(l); [o.vertex_groups.new(name=g) for g in sorted(set(lab))]
    if s == 'L':                                            # gauntlet cuff: stiff, flared, turned edge, lined
        N = 16; ts = [1.985, 1.93, 1.86, 1.78, 1.68, 1.58, 1.535]; rows, cs, tg = limb(B[s], A, ts, N, lambda t, a: float(np.interp(t, [1.53, 1.60, 1.70, 1.80, 1.90, 1.99], [.0205, .0175, .0125, .0095, .0062, .0052])) + .003 * np.maximum(0, np.cos(a)) * (t < 1.75), up, .085, WC)
        rows = np.vstack([(cs[0] + (rows[0] - cs[0]) * .80 + tg[0] * .003)[None], rows]); cs = np.vstack([cs[:1], cs]); tg = np.vstack([tg[:1], tg])      # the seam at the wrist turns in to the glove: closed all round
        c, t = cs[-1], tg[-1]; e1 = c + (rows[-1] - c) * .955 - t * .0016; e2 = c + (rows[-1] - c) * .90 + t * .010; e3 = cs[-3] + (rows[-3] - cs[-3]) * .80; rows = np.vstack([rows, e1[None], e2[None], e3[None]]); C = Cage(); i = C.grid(rows, 'suede', flip=True); C.crease(i[7], .5); C.crease(i[8], .5); C.crease(i[1], .5)
        def cuff(v, n, o, c=c, t=t):
            x = (v - c) @ t; d = np.linalg.norm(v - c - np.outer(x, t), axis=1); g = np.arctan2((v - c) @ np.cross(t, [0, -1, 0]), (v - c) @ np.array([0, -1., 0])); return v + n * ((-.0008 * np.exp(-((x - .010) / .0011) ** 2) + .0011 * ss(.0095, .0070, x) * (x > -.001) + .0016 * np.sin(x * 300 + 2 * np.sin(g)) * np.exp(-((x - .118) / .016) ** 2) + .0009 * noise(x * 40, g * 2, 33)) * (d > .034 - .0))[:, None]
        o, l = part('Cuff.L', C, 3, cuff); outward(o); outward(l)
    # ---- boot shaft and shoe in one skin
    zq = np.linspace(0, 1, 2001); lower = lambda z: z - .0115 * ss(.215, .115, z); higher = lambda z: np.interp(z, lower(zq), zq)
    H, KN, AN = J['upperleg01.' + s][0], J['lowerleg01.' + s][0], J['foot.' + s][0]; N = 14; LG = [H, KN, AN + [0, .006, 0]]; zt = lambda z: 0 + (H[2] - z) / (H[2] - KN[2]) if z > KN[2] else 1 + (KN[2] - z) / (KN[2] - AN[2])
    Zs = [.700, .672, .640, .590, .540, .506, .484, .464, .455, .444, .400, .345, .285, .232, .194, .174, .156, .139]; TW = {.590: 0, .540: .0015, .506: -.0015, .484: .0030, .464: -.0015, .455: .0072, .444: .0062, .400: .0035, .345: .0020, .232: .0010, .194: .0066, .174: -.0030, .156: .0070, .139: -.0024}; ofs = lambda t, a: float(np.interp(t, [.40, .60, .9, 1.0, 1.2, 1.5, 1.8, 2.0], [.0095, .0100, .0120, .0125, .0125, .0135, .0140, .0135]))
    rows, cs, tg = limb(B['torso'], LG, [zt(z) for z in Zs], N, ofs, [0, -1, 0], .13)
    for r_, z in enumerate(Zs):
        q = unit((rows[r_] - cs[r_]) * [1, 1, 0]); bk = .5 + .5 * q[:, 1]; w_ = (.35 + .65 * bk) if .46 < z < .55 else (.55 + .45 * (1 - bk)) if z < .2 else np.ones(N); rows[r_] += q * (TW.get(z, 0) * w_)[:, None]; rows[r_, :, 2] += (.006 * (1 - 2 * bk) if .44 < z < .47 else 0) + (.007 * np.sin(np.arange(N) / N * TAU + r_ * 1.7) if z < .2 else 0)      # uneven rolls
    yaw = k * .10; fw = np.array([math.sin(yaw), -math.cos(yaw), 0]); sw = np.array([math.cos(yaw), math.sin(yaw), 0]); an = np.arange(N) / N * TAU
    base = np.array([AN[0], 0, 0]); Y0 = .0                 # shoe sections: top point, bottom point (forward from the ankle axis, height), half width, shift outwards
    SEC = [((.050, .127), (-.055, .126), .0425, 0), ((.060, .110), (-.062, .092), .0405, 0), ((.075, .096), (-.068, .058), .0400, 0), ((.094, .085), (-.062, .030), .0395, 0), ((.114, .075), (.008, .028), .0420, .002), ((.142, .064), (.078, .019), .0478, .004), ((.172, .059), (.138, .016), .0465, .003), ((.199, .053), (.182, .017), .0375, -.001), ((.215, .043), (.209, .020), .0225, -.004)]
    sh = []; o0 = np.array([AN[0], AN[1], 0])
    for (tf, tz), (bf, bz), w_, sx in SEC:
        tf, bf = (x if x < .08 else .08 + (x - .08) * .90 for x in (tf, bf)); T_, B_ = o0 + fw * tf + [0, 0, tz], o0 + fw * bf + [0, 0, bz]; m_ = (T_ + B_) / 2; h_ = (T_ - B_) / 2; c_, s_ = np.cos(an), np.sin(an); pw = lambda x: np.sign(x) * np.abs(x) ** .86; sh.append(m_ + sw * sx * k + np.outer(pw(c_), h_) + np.outer(-pw(s_), sw) * w_)
    rows = np.vstack([rows, np.array(sh)]); d0, d1 = rows[len(Zs) - 1] - rows[len(Zs) - 1].mean(0), rows[len(Zs)] - rows[len(Zs)].mean(0); print(s, 'columns agree', round(float((unit(d0) * unit(d1)).sum(1).min()), 2))
    rows[:, :, 2] = lower(rows[:, :, 2])                      # the shoe sits lower, on a thin sole; the ankle folds take the difference
    top = rows[0]; c = cs[0]; inr = c + (top - c) * .945 + [0, 0, .0018]; inn = np.array([cast(B['torso'], c - [0, 0, .030], unit((p - c) * [1, 1, 0]), .13, .07) for p in top]) + unit((top - c) * [1, 1, 0]) * .0012; w_ = (rows[0] - rows[1])
    cuffb = [cs[1] + (rows[1] - cs[1]) * 1.050, cs[2] + (rows[2] - cs[2]) * 1.058, cs[2] + (rows[2] - cs[2]) * 1.0 + [0, 0, -.004]]; allr = np.vstack([inn[None], inr[None], (c + (top - c) * 1.01)[None], np.array(cuffb), rows[3:]])
    C = Cage(); i = C.grid(allr, 'suede', flip=False); C.cap(i[-1], 'suede'); C.crease(i[1], .4); C.crease(i[2], .5); C.crease(i[4], .8); C.crease(i[5], .8); C.crease(i[10], .5); C.crease(i[11], .7)
    kn_, ank = KN[2], .118
    def leather(v, n, o, s=s, o0=o0, fw=fw, sw=sw, k=k):
        z_ = higher(v[:, 2]); t = np.clip((z_ - AN[2]) / (KN[2] - AN[2]), 0, 1)[:, None]; t2 = np.clip((z_ - KN[2]) / (H[2] - KN[2]), 0, 1)[:, None]; ax = np.where(z_[:, None] > KN[2], KN + (H - KN) * t2, o0 * [1, 1, 0] + [0, 0, 0] + (KN * [1, 1, 0] - o0 * [1, 1, 0]) * t); w = (v - ax) * [1, 1, 0]; g = np.arctan2(w @ sw * k, w @ fw)      # 0 = in front, pi/2 = outside
        h = np.zeros(len(v)); shaft = z_ > .115
        h += shaft * .0030 * np.sin((z_ - ank) * 260 + 1.3 * np.sin(g + .6) + .8 * np.sin(2 * g)) * np.exp(-((z_ - .165) / .034) ** 2) * (.6 + .4 * np.cos(g + .8))                                  # finer creases between the rolls at the ankle
        h += .0038 * np.sin((z_ - kn_) * 210 - 1.8 * np.cos(g) + 1) * np.exp(-((z_ - kn_ - .010) / .034) ** 2) * ss(.3, -.7, np.cos(g)) * (z_ > .458) + .0022 * np.sin((z_ - kn_) * 150 + 2 * np.sin(g)) * np.exp(-((z_ - kn_ - .070) / .035) ** 2)   # behind the knee
        h += .0018 * noise(z_ * 26, g * 1.6, 41 + (k > 0)) * shaft * (z_ < .64) + .0005 * noise(z_ * 160, g * 14, 43, 8)
        for g0 in (math.pi, .55): se = np.abs(np.angle(np.exp(1j * (g - g0)))); h += shaft * (z_ < .635) * (.0014 * np.exp(-((se - .085) / .040) ** 2) - .0018 * np.exp(-(se / .020) ** 2))      # seams behind and in front, outside
        h += -.0012 * np.exp(-((z_ - .646) / .0016) ** 2) * (n[:, 2] < .5) - .0010 * np.exp(-((z_ - .438 - .006 * np.cos(g)) / .0014) ** 2)                                                       # stitches on the turned edge and under the rim
        fo, la = (v - o0) @ fw, (v - o0) @ sw; ce = z_ - (.052 + .035 * ss(.020, -.055, fo)) ; h += (z_ < .125) * (fo < .035) * (-.0014 * np.exp(-((fo - .012 + .25 * (z_ - .06)) / .0014) ** 2) + .0010 * ss(.012, .004, fo)) * (np.abs(la) > .018)      # the heel piece, sewn on
        h += (z_ < .125) * (.0013 * np.sin(fo * 230 + 14 * la + 1.2 * np.sin(la * 60)) * np.exp(-((fo - .135) / .022) ** 2) * ss(.030, .046, z_) + .0010 * np.exp(-((z_ - .062 - .10 * (.17 - fo)) / .0035) ** 2) * (fo > .10) * 0); return v + n * h[:, None]
    o, l = part('Boot.' + s, C, 3, leather); outward(o); outward(l)
    # ---- sole and heel: the outline is the foot's own, 2.5 mm wider; arch free, a heel block with a straight breast
    ZT = lambda f: np.interp(f, [-.070, -.02, .03, .080, .16, .22], [.0180, .0178, .0160, .0115, .0105, .0135]); fv = arr(bpy.data.objects['Boot.' + s]); fv = fv[(fv[:, 2] < .10) & (fv[:, 2] < ZT((fv - o0) @ fw) + .009)]; pt = sorted({(round(float((x - o0) @ fw), 4), round(float((x - o0) @ sw), 4)) for x in fv})
    def half_(p):
        o_ = []
        for x in p:
            while len(o_) > 1 and (o_[-1][0] - o_[-2][0]) * (x[1] - o_[-2][1]) - (o_[-1][1] - o_[-2][1]) * (x[0] - o_[-2][0]) <= 0: o_.pop()
            o_.append(x)
        return np.array(o_)
    lo_, hi_ = half_(pt), half_(pt[::-1])[::-1]; f0, f1 = pt[0][0] - .0025, pt[-1][0] + .0030; ST = np.array([f1, f1 - .010, f1 - .030, .150, .112, .070, .034, .0135, .0095, -.022, f0 + .012, f0]); arch = lambda f: 1 - .10 * np.exp(-((f - .045) / .035) ** 2)
    def wid(f, L): x = np.clip(f, pt[0][0] + .001, pt[-1][0] - .001); return np.interp(x, L[:, 0], L[:, 1])
    e_ = np.where((ST > f1 - .001) | (ST < f0 + .001), .45, np.where((ST > f1 - .011) | (ST < f0 + .013), .88, 1.)); a_, b_ = (wid(ST, lo_) - .0025) * e_ * arch(ST), (wid(ST, hi_) + .0025) * e_ * arch(ST); n_ = len(ST)
    zt_ = ZT(ST); zb_ = np.where(ST < .011, 0., np.interp(ST, [.0135, .034, .070, .095, .19, .222], [.0095, .0085, .0040, .0008, .0, .0035])); mk = lambda A_, B_, z_, g_=1., q_=1.: np.array([o0 * [1, 1, 0] + fw * ((f - .07) * q_ + .07) + sw * l * g_ + [0, 0, z] for f, l, z in list(zip(ST, A_, z_)) + list(zip(ST[::-1], B_[::-1], z_[::-1]))])
    C = Cage(); i = C.grid([mk(a_, b_, zt_ + .0110, .84, .86), mk(a_, b_, zt_ + .0024, .97, .975), mk(a_, b_, zt_ + .0014, 1.), mk(a_, b_, zt_, 1.) * [1, 1, 0] + [0, 0, 1] * np.r_[zb_ + .0012, zb_[::-1] + .0012][:, None], mk(a_, b_, zb_, .97)], 'sole'); L_ = 2 * n_; C.face([(int(i[-1][q]), int(i[-1][q + 1]), int(i[-1][L_ - 2 - q]), int(i[-1][L_ - 1 - q])) for q in range(n_ - 1)], 'sole'); [C.crease(i[r], .9) for r in (2, 3, 4)]
    for q in (7, 8): C.cr.update({(min(x, y), max(x, y)): 1. for x, y in ((int(i[3][q]), int(i[4][q])), (int(i[3][L_ - 1 - q]), int(i[4][L_ - 1 - q])), (int(i[4][q]), int(i[4][L_ - 1 - q])))})
    o, l = part('Sole.' + s, C, 2); outward(o); outward(l)
# ---- thighs and briefs: the skin between belt and boot
co, pol = B['co'], B['pol']; arm = np.array([l.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')) for l in B['lab']]); keep = [p for p in pol if all(.625 < co[j][2] < .93 and not arm[j] for j in p)]; us = sorted({j for p in keep for j in p}); ix = {a: b for b, a in enumerate(us)}; C = Cage(); C.add(co[us])
lin = lambda c: c[2] > .797 + .30 * max(0, abs(c[0]) - .07)
C.face([[ix[j] for j in p] for p in keep], 'skin'); C.m = ['linen' if lin(co[list(p)].mean(0)) else 'skin' for p in keep]
def cloth_(v, n, o): z = v[:, 2]; f = z - .797 - .30 * np.maximum(0, np.abs(v[:, 0]) - .07); return v + n * ((ss(-.003, .003, f) * (.0030 + .0012 * noise(v[:, 0] * 60, z * 50 + v[:, 1] * 40, 51))) - .0012 * ss(.004, -.004, f))[:, None]
o, l = part('Thighs', C, 2, cloth_); bpy.data.objects.remove(l); save('limbs')
