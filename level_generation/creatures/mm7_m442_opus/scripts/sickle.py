"""Step 1g: the farm sickle in the grip frame: y up the handle to the blade, x towards the edge (the inside of the crescent), z across.
Writes work/sickle.blend: 'Sickle' (detailed) and 'Sickle_low'."""
import bpy
exec(open(__file__.replace('sickle.py', 'helpers.py')).read())
U = .000794; X0, Y0 = 2315, 400; Yb = .088
OUT = [(2303, 402), (2288, 374), (2222, 322), (2197, 250), (2206, 160), (2250, 92), (2318, 52), (2382, 41), (2452, 60), (2510, 100), (2541, 146)]; INN = [(2329, 402), (2319, 368), (2272, 328), (2246, 280), (2241, 220), (2262, 152), (2310, 106), (2372, 86), (2440, 90), (2500, 114), (2540, 147)]
cv = lambda q, n: spline([((x - X0) * U, (Y0 - y) * U + Yb, 0) for x, y in q], n)
def blade(name, n, fine):
    a, b = cv(OUT, n), cv(INN, n); u = np.linspace(0, 1, n); th = np.interp(u, [0, .1, .6, 1], [.0034, .0027, .0019, .0006]); rows = []; pr = [(0, .55), (.04, 1), (.45, .92), (.62, .80), (.985, .12), (1, .02)] if fine else [(0, .9), (.60, .82), (1, .02)]
    if fine: nk = .0006 * np.random.default_rng(4).normal(size=n); b = b + (a - b) / (np.linalg.norm(a - b, axis=1)[:, None] + 1e-6) * np.abs(nk)[:, None]
    for i in range(n):
        d = b[i] - a[i]; r = [a[i] + d * x + np.array([0, 0, th[i] * y]) for x, y in pr] + [a[i] + d * x - np.array([0, 0, th[i] * y]) for x, y in pr[::-1]]; rows.append(r)
    v, f = grid(np.array(rows), cap0=True, cap1=True); return fix(obj(name, v, f, 'steel'))
def turn(name, prof, S, m):
    a = np.linspace(0, 2 * math.pi, S, endpoint=False); v, f = grid(np.array([np.c_[np.cos(a) * r * 1.0, np.full(S, y), np.sin(a) * r * .94] for y, r in prof]), cap0=True, cap1=True); return fix(obj(name, v, f, m))
W = [(-.074, .004), (-.073, .0105), (-.068, .0150), (-.062, .0158), (-.056, .0142), (-.050, .0128), (-.030, .0134), (.0, .0136), (.030, .0132), (.050, .0126), (.060, .0128)]; F = [(.058, .0138), (.0595, .0146), (.066, .0140), (.080, .0128), (.0875, .0122), (.090, .0105), (.0905, .003)]
sp = lambda q, n: [(a, b) for a, b, _ in spline([(a, b, 0) for a, b in q], n)]
hi = [blade('Sickle', 150, True), turn('W', sp(W, 60), 40, 'wood'), turn('F', sp(F, 30), 40, 'brass')]; lo = [blade('Sickle_low', 17, False), turn('w', [W[i] for i in (0, 1, 3, 5, 7, 10)], 10, 'wood'), turn('f', [F[i] for i in (0, 3, 5)], 10, 'brass')]
for g in (hi, lo): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in g]; bpy.context.view_layer.objects.active = g[0]; bpy.ops.object.join()
bm = bmesh.new(); bm.from_mesh(lo[0].data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(lo[0].data); bm.free(); print('SICKLE low tris', len(lo[0].data.polygons), 'size', np.round(lo[0].dimensions, 3)); q_ = lo[0].data; np.savez(P / 'work/sickle_low.npz', v=np.array([v.co[:] for v in q_.vertices]), f=np.array([p.vertices[:] for p in q_.polygons])); (P / 'work/colours.json').write_text(json.dumps(COL)); save('sickle')
