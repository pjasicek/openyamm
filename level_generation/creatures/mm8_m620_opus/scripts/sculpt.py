"""Step 1b: the skin as a detailed surface: the MakeHuman body subdivided, with the anatomy a lean working man shows (collarbones,
neck muscles, chest, belly rows, ribs, arm and hand tendons, shins). Writes work/skin.blend ('Skin')."""
exec(open(__file__.replace('sculpt.py', 'helpers.py')).read())
o = body; o.name = 'Skin'; app(o, 'SUBSURF', levels=2); me = o.data; v = vco(me); n = vno(me); x, y, z = v.T; ax = np.abs(x); sx = np.sign(x); fr = ss(.1, -.35, n[:, 1]) * (ax < .20); bk = ss(-.1, .35, n[:, 1]) * (ax < .22); d = np.zeros(len(v))
trunk = (ax < .215) & (z > .95) & (z < 1.5)
def line(px, pz, pts, s, taper=.02):
    """Gaussian profile round a poly-line in the front view; fades at its ends."""
    pts = np.array(pts); best = np.full(len(px), 9.); u = np.zeros(len(px)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ab = b - a; t = np.clip(((px - a[0]) * ab[0] + (pz - a[1]) * ab[1]) / (ab @ ab), 0, 1); q = np.hypot(px - a[0] - ab[0] * t, pz - a[1] - ab[1] * t); k = q < best; best[k] = q[k]; u[k] = (L[i] + t * (L[i + 1] - L[i]))[k]
    return gau(best, s) * ss(-taper * .3, taper, u) * ss(L[-1] + taper * .3, L[-1] - taper, u)
F = lambda pts, s, a, taper=.02: fr * a * line(ax, z, pts, s, taper)
NAV = 1.095; T = trunk
d += T * F([(0, NAV + .012), (0, 1.300)], .0060, -.0036) + T * F([(0, 1.305), (0, 1.425)], .0075, -.0030)
for k, zz in enumerate((1.258, 1.203, 1.148)):                       # belly rows, not quite level left and right
    for s_, dz in ((1, .003), (-1, -.002)): d += (sx * s_ >= 0) * T * F([(.004, zz + dz), (.058, zz + dz + .006)], .0055, -.0028)
for zz in (1.285, 1.230, 1.175, 1.118): d += T * F([(.018, zz), (.046, zz + .003)], .017, .0022, .012)
d += T * F([(.074, 1.262), (.071, 1.17), (.064, 1.06), (.050, .99)], .0085, -.0030)
d += T * F([(.012, 1.287), (.050, 1.262), (.105, 1.205), (.130, 1.17)], .0075, -.0022)
d += T * F([(.018, 1.314), (.060, 1.304), (.110, 1.313), (.150, 1.345), (.172, 1.375)], .0085, -.0045)
d += T * F([(.035, 1.345), (.085, 1.338), (.135, 1.365)], .024, .0042, .03)
for zz in (1.255, 1.222, 1.190): d += T * F([(.108, zz), (.150, zz + .024)], .0060, -.0018, .012)
up = (z > 1.36) & (z < 1.62) & (ax < .24)
d += up * fr * .0045 * line(ax, z, [(.016, 1.446), (.060, 1.452), (.110, 1.466), (.175, 1.470)], .0062)
d += up * fr * -.0042 * line(ax, z, [(.050, 1.472), (.105, 1.487)], .011, .015) - up * fr * .0035 * line(ax, z, [(.030, 1.430), (.120, 1.440), (.170, 1.440)], .009)
d += up * fr * -.0050 * gau(np.hypot(ax, z - 1.452), .012)
side = up & (y < .02); d += side * .0036 * line(ax, z, [(.012, 1.456), (.032, 1.50), (.050, 1.545), (.062, 1.585)], .0075)
d += up * fr * .0022 * gau(ax, .010) * gau(z - 1.525, .014)
d += trunk * bk * (-.0035 * gau(ax, .0075) * ss(1.0, 1.06, z) * ss(1.47, 1.40, z) + .0035 * gau(ax - .040, .020) * ss(.98, 1.05, z) * ss(1.28, 1.15, z) + .0040 * line(ax, z, [(.060, 1.375), (.125, 1.405)], .010) - .0028 * line(ax, z, [(.070, 1.27), (.115, 1.29), (.145, 1.35)], .012))
for s, k in (('.L', 1), ('.R', -1)):                               # arms: muscle borders along the limb, tendons over the hand
    def ax_(a, b, hinge):
        a, b = J[a + s][0], J[b + s][0]; L = np.linalg.norm(b - a); f = (b - a) / L; h = np.array(hinge, float); h -= f * (h @ f); h /= np.linalg.norm(h); g = np.cross(f, h); q = v - a; t = q @ f / L; return t, np.degrees(np.arctan2(q @ g * k, q @ h)), np.hypot(q @ g, q @ h)
    t, a, r = ax_('upperarm01', 'lowerarm01', (0, -1, 0)); m = (x * k > .20) & (t > -.15) & (t < 1.05) & (r < .11); wd = lambda a0, w: gau((a - a0 + 180) % 360 - 180, w)
    out_ = 90 * 1; d += m * (-.0030 * wd(out_ - 28 + 30 * t, 13) * ss(.30, .45, t) * ss(.98, .80, t) - .0028 * wd(-95, 14) * ss(.18, .32, t) * ss(.95, .8, t) + .0030 * wd(0, 34) * gau(t - .60, .22) + .0024 * wd(170, 34) * gau(t - .42, .20))
    d += m * -.0030 * (gau(np.abs((a - out_ + 180) % 360 - 180) / 75 * .30 - (t - .06) * -1 - .42, .035)) * (np.abs((a - out_ + 180) % 360 - 180) < 78) * (t > .05)      # lower border of the shoulder cap
    t, a, r = ax_('lowerarm01', 'wrist', (0, -1, 0)); m = (x * k > .30) & (t > -.05) & (t < 1.02) & (r < .075); d += m * (-.0020 * wd(60, 11) * ss(.05, .2, t) * ss(.95, .7, t) - .0018 * wd(140, 11) * ss(.05, .2, t) * ss(.9, .6, t) + .0022 * wd(30, 26) * gau(t - .22, .16) + .0016 * wd(-70, 26) * gau(t - .24, .16) + .0012 * wd(-30, 6) * ss(.62, .8, t) + .0010 * wd(-52, 6) * ss(.62, .8, t))
    w = J['wrist' + s][0]; pal = np.mean([J[f'finger{i}-1{s}'][0] for i in (2, 3, 4, 5)], axis=0) - w; ac = J['finger2-1' + s][0] - J['finger5-1' + s][0]; nb = np.cross(pal, ac); nb /= np.linalg.norm(nb); nb *= np.sign(nb @ np.array([k, 0, 0]))      # back of the hand
    for i in (2, 3, 4, 5):
        b_ = J[f'finger{i}-1{s}'][0]; L = np.linalg.norm(b_ - w); f = (b_ - w) / L; q = v - w; t = q @ f / L; g = np.cross(f, nb); d += (x * k > .4) * (n @ nb > .25) * (np.abs(q @ nb) < .05) * (.0011 * gau(q @ g, .0032) * ss(.12, .35, t) * ss(1.02, .9, t) + .0014 * gau(np.linalg.norm(v - b_ - nb * .010, axis=1), .0085))
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; q = z < kn[2] + .10; c = kn + np.outer((kn[2] - z) / (kn[2] - an[2]), an - kn); lx = (x - c[:, 0]) * k; m = q & (x * k > 0) & (n[:, 1] < -.1)
    d += m * (.0028 * gau(lx + .006, .008) * ss(kn[2] - .06, kn[2] - .11, z) * ss(.12, .2, z) + .0050 * gau(np.hypot(lx, z - kn[2] - .012), .022) - .0025 * gau(np.hypot(np.abs(lx) - .030, z - kn[2] + .012), .013))
EZ = (J['eye.L'][0][2] + J['eye.R'][0][2]) / 2; fc = ss(-.10, -.30, n[:, 1]) * (ax < .075) * (z > EZ - .13) * (y < -.06); A = lambda px, pz: (px, EZ + pz)
d += fc * (-.0016 * line(ax, z, [A(.0085, .014), A(.0065, .026), A(.0075, .040)], .0022, .008) + .0012 * line(ax, z, [A(.0150, .020), A(.0130, .034)], .0040, .008))      # the frown: two furrows between the brows, a fold beside each
d += fc * (-.0007 * line(ax, z, [A(0, .054), A(.030, .057), A(.048, .052)], .0020, .012) - .0006 * line(ax, z, [A(0, .067), A(.034, .070)], .0022, .012))
d += fc * (-.0015 * line(ax, z, [A(.0215, -.046), A(.0285, -.060), A(.0330, -.078)], .0032, .010) + .0010 * line(ax, z, [A(.0270, -.044), A(.0350, -.058)], .0060, .010))      # beside the nose and mouth
d += fc * (-.0009 * line(ax, z, [A(.0180, -.0165), A(.0290, -.0215), A(.0400, -.0175)], .0020, .008)) - .0020 * gau(np.hypot(ax - .049, (z - EZ + .064) * .75), .015) * (y < -.03) * (z > EZ - .13) * (ax < .09)      # under the eyes; under the cheekbones
e, cnt = nbrs(me); d = relax(d[:, None], e, cnt, 2)[:, 0]; setco(me, v + n * d[:, None]); print('SKIN', len(me.vertices), 'relief mm', (d.min() * 1000).round(1), (d.max() * 1000).round(1)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/skin.blend'))
