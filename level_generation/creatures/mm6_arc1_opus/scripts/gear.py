"""Step 1e: quiver with arrows on the strap (high). Writes work/gear.blend."""
exec(open(__file__.replace('gear.py', 'helpers.py')).read())
T, B = np.array([-.112, .080, 1.430]), np.array([.066, .040, 1.040]); ax = T - B; LQ = np.linalg.norm(ax); ax /= LQ; e1 = np.cross(ax, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); S = 56; a = np.linspace(0, 2 * math.pi, S, endpoint=False); ring = lambda c, r, e=1.0, w=0: c + np.outer(np.cos(a) * (r + w), e1) + np.outer(np.sin(a) * (r + w) * e, e2)
# never inside her back: push the axis away until the wall clears the bodice
V0, F0 = suit(1); SB = BVHTree.FromPolygons([tuple(q) for q in V0 + normals(V0, F0) * .012], [tuple(map(int, q)) for q in F0])
rq = lambda q: np.interp(q, [0, .04, .5, 1], [.026, .0300, .0345, .0395])
for _ in range(40):
    dep = {0: 0.0, 1: 0.0}
    for q in np.linspace(0, 1, 30):
        for p in ring(B + ax * LQ * q, rq(q) + .003)[::4]:
            h = SB.find_nearest(Vector(p)); d = (Vector(p) - h[0]).dot(h[1])
            if d < .001 and h[3] < .1: k = int(q > .5); dep[k] = max(dep[k], .001 - d)
    if max(dep.values()) < 1e-4: break
    B[1] += dep[0] * 1.02 + .3 * dep[1] * 0; T[1] += dep[1] * 1.02; ax = T - B; LQ = np.linalg.norm(ax); ax /= LQ; e1 = np.cross(ax, (0, 1, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
print('quiver bottom', B.round(3), 'top', T.round(3), 'length', round(LQ, 3))
prof = [(-.004, .0170), (-.004, .0235), (0, .0285), (.010, .0315), (.030, .0318), (.036, .0300)] + [(LQ * q, rq(q)) for q in np.linspace(.10, .80, 26)] + [(LQ * .86 - .006, rq(.86)), (LQ * .86 - .003, rq(.86) + .0026), (LQ - .010, rq(1) + .0030), (LQ - .004, rq(1) + .0044), (LQ + .002, rq(1) + .0040), (LQ + .004, rq(1) + .0018), (LQ + .003, rq(1) - .0020), (LQ - .010, rq(1) - .0040), (LQ - .030, rq(1) - .0060), (LQ - .032, .004)]
rows = [ring(B + ax * t, r, w=(.0009 * noise(a * 1.0, np.full(S, t * 40), 3, 5, 1, 3) - (.0014 * np.exp(-(((a - math.pi / 2) * .034) / .0018) ** 2))) if .05 < t < LQ * .85 else 0) for t, r in prof]
v, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj('Quiver', v, f, 'strap'))
# two loops of the strap round the case
for q in (.80, .16):
    c = B + ax * LQ * q; r0 = rq(q); rows = [ring(c + ax * t, r0 + o) for t, o in ((-.011, -.001), (-.011, .0022), (-.008, .0034), (.008, .0034), (.011, .0022), (.011, -.001))]; v, f = grid(np.array(rows)); fix(obj(f'Quiver_band{int(q * 100)}', v, f, 'trim'))
rng = np.random.default_rng(2); spots = [(0, 0, .030)] + [(math.cos(x) * .0215, math.sin(x) * .0215, y) for x, y in zip(np.linspace(0, 2 * math.pi, 6, endpoint=False) + .4, (.012, .040, .022, .050, .016, .034))]
for i, (px, py, ex) in enumerate(spots):
    o = T - ax * .030 + e1 * px + e2 * py; d = ax + e1 * px * 3.2 + e2 * py * 3.2 + e1 * rng.uniform(-.02, .02); d /= np.linalg.norm(d); L = .128 + ex; tip = o + d * L; g1 = np.cross(d, e2); g1 /= np.linalg.norm(g1); g2 = np.cross(d, g1); ro = rng.uniform(0, 2)
    tube(f'Shaft_{i}', [o + d * L * t for t in np.linspace(0, 1, 6)], .0032, 'wood', up=g1, S=10); tube(f'Nock_{i}', [tip - d * .006, tip, tip + d * .007], [.0036, .0042, .0034], 'dark', up=g1, S=8)
    for j in range(3):                                      # three vanes
        n_ = math.cos(ro + j * 2.094) * g1 + math.sin(ro + j * 2.094) * g2; s_ = np.cross(d, n_); u = np.linspace(0, 1, 14); h_ = np.interp(u, [0, .12, .55, .9, 1], [.002, .0085, .0145, .0135, .004]) * (1 + .05 * np.sin(u * 40 + i)); base = tip - d * .012 - np.outer((1 - u) * .068, d); rows = []
        for w_, t_ in ((.0025, .0007), (.6, .0006), (1, .0003), (1, -.0003), (.6, -.0006), (.0025, -.0007)): rows.append(base + np.outer(np.maximum(h_ * w_, .0022), n_) + s_ * t_ - np.outer(.010 * w_ * np.ones(14), d) * (w_ > .1))
        v, f = grid(np.array(rows), close_u=False, close_v=True); v2, f2 = np.array(v), list(f); R = 6; f2 += [tuple(r * 14 for r in range(R))[::-1], tuple(r * 14 + 13 for r in range(R))]; LAST.pop('g', None); fix(obj(f'Vane_{i}_{j}', v2, f2, 'feather'))
bpy.data.objects.remove(body); print('GEAR', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/gear.blend'))
