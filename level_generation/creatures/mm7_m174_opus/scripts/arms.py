"""Step 1e: the bare arms from the shoulder down with their hands, and the broad plain gold cuffs. Writes work/high_arms.npz and work/low_arms.npz."""
exec(open(__file__.replace('arms.py', 'helpers.py')).read()); HI, LO = {}, {}
def tri_of(o): o.data.calc_loop_triangles(); return coords(o), np.array([t.vertices[:] for t in o.data.loop_triangles]).reshape(-1, 3)
def put(D, name, v, f, m): D[name + '|v'], D[name + '|f'], D[name + '|m'], D[name + '|c'] = v, f, np.array([m] * len(f)), np.tile(COL[m], (len(f), 1))
el, wr = J['lowerarm01.L'][0], J['wrist.L'][0]; sh = J['upperarm01.L'][0]; ax = (wr - el) / np.linalg.norm(wr - el); LA = np.linalg.norm(wr - el); hd = J['finger3-1.L'][0]
me = body.data.copy(); o = bpy.data.objects.new('Arm.L', me); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table();
d = el - sh; d /= np.linalg.norm(d); cut = sh + d * .015; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(cut), plane_no=Vector((-.93, 0, .10)).normalized(), clear_outer=True)
bm.verts.ensure_lookup_table(); s0 = min(bm.verts, key=lambda v: (v.co - Vector(hd)).length); seen = {s0}; st = [s0]
while st:
    for e in st.pop().link_edges:
        for q in e.verts:
            if q not in seen: seen.add(q); st.append(q)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in seen], context='VERTS'); bm.to_mesh(me); bm.free(); o.vertex_groups.clear(); base = o.data.copy(); apply(o, 'SUBSURF', levels=2); v, f = tri_of(o); print('arm x range', v.min(0).round(3), v.max(0).round(3), 'elbow', el.round(3), 'wrist', wr.round(3)); put(HI, 'Arm.L', v, f, 'skin')
AV, AF = v, f; T = BVHTree.FromPolygons(v.tolist(), f.tolist())
low = bpy.data.objects.new('Low', base); sc.collection.objects.link(low); apply(low, 'SUBSURF', levels=1); q = coords(low); s = (q - wr) @ ax / LA; g = low.vertex_groups.new(name='d'); up = (q - sh) @ d
[g.add([i], float(np.clip(.95 if a > .06 else .55 if a > -.12 else .10 if a > -.72 else .50 if a > -1.25 else .05, 0, 1)), 'REPLACE') for i, a in enumerate(s)]
low.data.calc_loop_triangles(); m = low.modifiers.new('d', 'DECIMATE'); m.ratio = 860 / len(low.data.loop_triangles); m.use_collapse_triangulate = True; m.vertex_group = 'd'; m.invert_vertex_group = True; m.vertex_group_factor = .8; bpy.context.view_layer.objects.active = low; bpy.ops.object.modifier_apply(modifier='d'); v, f = tri_of(low); put(LO, 'Arm.L', v, f, 'skin'); hand = ((v[f].mean(1) - wr) @ ax > .01).sum(); print('low arm', len(f), 'of them hand', hand)
# the cuff: a plain cone of sheet gold, wider at the elbow end, rolled edges, its inside closed on the skin
u = np.cross(ax, [0, -1., 0]); u /= np.linalg.norm(u); w = np.cross(ax, u); t0, t1 = -.092, -.014
def radius(t, a):
    c = wr + ax * t; dr = u * math.cos(a) + w * math.sin(a); h = T.ray_cast(Vector(c + dr * .15), Vector(-dr)); return .15 - h[3] if h[0] else .03
def cuff(S, rows, L):
    a = np.linspace(0, 2 * np.pi, S, endpoint=False); G = []
    for t, off in rows: r = np.array([radius(t, x) for x in a]); r = np.maximum(r, r.mean() * .93); r = (r + np.roll(r, 1) + np.roll(r, -1)) / 3; G.append(wr + ax * t + np.outer(np.cos(a) * (r + off), u) + np.outer(np.sin(a) * (r + off), w))
    return np.array(G)
E_ = lambda t: .0055 + .0055 * ss(-.045, t0, t) + .0022 * ss(-.030, t1, t)
def prof(n): m_ = np.linspace(t0, t1, n); return [(t0 + .010, -.001), (t0 + .002, .0035), (t0 - .001, E_(t0) - .0010)] + [(t, float(E_(t))) for t in m_] + [(t1 + .001, float(E_(t1)) - .0010), (t1 - .002, .0020), (t1 - .008, -.001)]
for D, S, rows in ((HI, 96, prof(40)), (LO, 12, [(t0 + .010, -.001), (t0, float(E_(t0))), (-.050, float(E_(-.050))), (t1, float(E_(t1))), (t1 - .008, -.001)])):
    G = cuff(S, rows, None); R = len(G); r, c = np.meshgrid(np.arange(R - 1), np.arange(S), indexing='ij'); c2 = (c + 1) % S; a, b, e, h = [k.ravel() for k in (r * S + c, r * S + c2, (r + 1) * S + c2, (r + 1) * S + c)]; f = np.r_[np.c_[a, h, e], np.c_[a, e, b]]; v = G.reshape(-1, 3); t_ = v[f]; n_ = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); mid = np.repeat(G.mean(1), S, 0)[f[:, 0]]; k = R // 2 * S * 1; f = f if (n_[S * (R // 2):S * (R // 2) + S] * (t_.mean(1) - mid)[S * (R // 2):S * (R // 2) + S]).sum() > 0 else f[:, ::-1]; put(D, 'Cuff.L', v, f, 'gold')
for D in (HI, LO):
    for k in ('Arm', 'Cuff'): put(D, k + '.R', D[k + '.L|v'] * [-1, 1, 1], D[k + '.L|f'][:, ::-1], D[k + '.L|m'][0])
np.savez(P / 'work/high_arms.npz', **HI); np.savez(P / 'work/low_arms.npz', **LO); print('LOW', {k[:-2]: len(v) for k, v in LO.items() if k.endswith('|f')})
