"""Step 1g: the goblin's broadsword (attachment). Its own frame: origin in the middle of the fist, +y up the blade, +x the cutting edge.
Writes work/sword.blend: high parts (Blade, Guard, Grip, Pommel) and the game mesh SwordLow."""
exec(open(__file__.replace('sword.py', 'helpers.py')).read())
bpy.data.objects.remove(body); G = json.loads((P / 'work/grip.json').read_text()); R = G['radius']; g0, g1 = -.070, .066                                    # grip from pommel to guard
# outline of the blade: (height, back edge x, cutting edge x); it widens towards the slanted tip like the sprite's
B0 = g1 + .034; out = [(0, -.026, .026), (.030, -.030, .031), (.055, -.0335, .036), (.075, -.0300, .0330), (.30, -.0310, .0340), (.60, -.0335, .0385), (.80, -.0350, .0430), (.90, -.0345, .0450), (1.00, -.0300, .0170), (1.055, -.0265, -.0240)]
def blade(name, heights, prof, m):
    h = np.array([o[0] for o in out]); xb = np.array([o[1] for o in out]); xe = np.array([o[2] for o in out]); rows = []
    for t in heights:
        a, b = np.interp(t, h, xb), np.interp(t, h, xe); w = b - a; th = .0062 * np.interp(t, [0, .9, 1.055], [1, .72, .12]); rows.append([[a + w * u, B0 + t, th * z] for u, z in prof])
    v, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, v, f, m, smooth=False))
hs = np.unique(np.r_[np.linspace(0, 1.055, 60), [o[0] for o in out]]); full = [(0, .12), (.13, .80), (.24, .98), (.27, .70), (.60, .70), (.63, .98), (.80, .60), (1, 0)]; full = full + [(u, -z) for u, z in full[::-1][1:]]; blade('Blade', hs, full, 'steel')
# guard: two horns that curve up beside the blade, a ridged block in the middle
def horn(k, n, S):
    c = spline([(0, g1 + .012, 0), (k * .040, g1 + .008, 0), (k * .078, g1 + .014, 0), (k * .104, g1 + .042, 0), (k * .108, g1 + .078, 0), (k * .092, g1 + .108, 0)], n); q = np.linspace(0, 1, n); wd = np.interp(q, [0, .25, .5, .75, 1], [.017, .015, .0165, .0110, .0012]); th = np.interp(q, [0, .3, .7, 1], [.0135, .0105, .0080, .0010]); t, nn, b = frames(c, (0, 0, 1)); a = np.linspace(0, 2 * math.pi, S, endpoint=False)
    return np.array([c[i] + np.outer(np.cos(a) * th[i], nn[i]) + np.outer(np.sin(a) * wd[i], b[i]) for i in range(n)])
def lathe(name, pr, S, m, sx=1.0): a = np.linspace(0, 2 * math.pi, S, endpoint=False); v, f = grid(np.array([np.c_[np.cos(a) * r * sx, np.full(S, y), np.sin(a) * r] for y, r in pr]), cap0=True, cap1=True); return fix(obj(name, v, f, m))
hi = [fix(obj(f'h{k}', *grid(horn(k, 40, 20), cap0=True, cap1=True), 'gold')) for k in (1, -1)]; mid = lathe('m', [(g1 - .004, .019), (g1, .0205), (g1 + .008, .0200), (g1 + .026, .0165), (g1 + .038, .010)], 24, 'gold', 1.55); join('Guard', hi + [mid])
wrap_ = [(y, R * (1.0 + .05 * math.sin((y - g0) / .0115 * 2 * math.pi) + .06 * math.cos((y - g0) / (g1 - g0) * 2 * math.pi + math.pi))) for y in np.linspace(g0, g1, 90)]; lathe('Grip', wrap_, 28, 'belt'); c = [(math.cos(a) * R * 1.0, y, math.sin(a) * R * 1.0) for a, y in ((t * 2 * math.pi * 3.2, g0 + .006 + (g1 - g0 - .012) * t) for t in np.linspace(0, 1, 120))]; tube('Grip_wire', c, .0019, 'gold', up=(0, 1, 0), S=8)
lathe('Pommel', [(g0 + .002, .0165), (g0 - .003, .0205), (g0 - .008, .0205), (g0 - .011, .0165)] + [(g0 - .036 + .0265 * math.cos(q), .0265 * math.sin(q)) for q in np.linspace(.55, 2.75, 14)] + [(g0 - .064, .0085), (g0 - .068, .0080), (g0 - .071, .003)], 28, 'gold')
# game mesh
lo = [blade('b', [0, .055, .075, .60, .90, 1.00, 1.055], [(0, .10), (.24, .98), (.63, .98), (1, 0), (.63, -.98), (.24, -.98)], 'steel')]
for k in (1, -1): v, f = grid(horn(k, 8, 6), cap0=False, cap1=True); lo.append(fix(obj('h', v, f, 'gold')))
lo.append(lathe('m', [(g1 - .004, .019), (g1 + .008, .0200), (g1 + .038, .010)], 8, 'gold', 1.55)); lo.append(lathe('g', [(g0, R), (0, R * 1.06), (g1, R)], 9, 'belt')); lo.append(lathe('p', [(g0 + .002, .0165), (g0 - .008, .0205), (g0 - .012, .0150), (g0 - .024, .0245), (g0 - .040, .0255), (g0 - .056, .0165), (g0 - .071, .004)], 10, 'gold')); o = join('SwordLow', lo); app(o, 'TRIANGULATE'); print('sword low', len(o.data.polygons), 'length', np.ptp(arr(o)[:, 1]).round(3)); save('sword')
