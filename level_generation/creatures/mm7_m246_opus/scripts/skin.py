"""Step 1e: the visible skin (head, neck, chest and flanks beside the vest, right arm, both hands) from the body, subdivided, with the
muscles and the face sharpened, finger creases and brow furrows modelled. Writes work/skin.blend (Skin: head, trunk, right arm and hand; Hand.L)."""
exec(open(__file__.replace('skin.py', 'helpers.py')).read()); exec(open(__file__.replace('skin.py', 'sculpt.py')).read())
eL = J['eye.L'][0]; EZ = eL[2]; o = body; o.name = 'Skin'; o.vertex_groups.clear(); app(o, 'SUBSURF', levels=2); v = sculpt_face(arr(o), nrm(o), EZ, eL[1]); setv(o, v); v = sculpt_arm(v, nrm(o), *(J[k_][0] for k_ in ('upperarm01.R', 'lowerarm01.R', 'wrist.R'))); setv(o, v); v = close_fist(v, nrm(o), J, '.R'); setv(o, v); relax(o, 30, .5, webs(v, J, '.R')); v = fill_webs(arr(o), J, '.R'); setv(o, v); v = knuckles(v, nrm(o), J, '.R'); setv(o, v); v = knuckles(v, nrm(o), J, '.L'); setv(o, v); q_ = np.c_[np.abs(v[:, 0]) - .190, (v[:, 1] - .01) * .55, v[:, 2] - 1.335]; relax(o, 60, .5, ss(.080, .045, np.linalg.norm(q_, axis=1))); relax(o, 2, .5, ((v[:, 2] > EZ - .15) & (np.abs(v[:, 0]) < .09) | (v[:, 0] < -.2)).astype(float)); v = arr(o); n = nrm(o); print('verts', len(v))
e = np.array(o.data.edge_keys); k = np.bincount(e.ravel(), minlength=len(v))[:, None]
def lap(q, it):
    for _ in range(it): m = np.zeros_like(q); np.add.at(m, e[:, 0], q[e[:, 1]]); np.add.at(m, e[:, 1], q[e[:, 0]]); q = .5 * q + .5 * m / k
    return q
# definition: the difference to a smoothed copy is added once more, broad on trunk and arms, fine on face and hands
face = ss(EZ - .16, EZ - .12, v[:, 2]) * (np.abs(v[:, 0]) < .13); wr = np.minimum(np.linalg.norm(v - J['wrist.L'][0], axis=1), np.linalg.norm(v - J['wrist.R'][0], axis=1)); hand = np.clip(ss(.05, .02, wr) + (np.abs(v[:, 0]) > abs(J['wrist.L'][0][0])), 0, 1)
d1 = ((v - lap(v.copy(), 60)) * n).sum(1); d2 = ((v - lap(v.copy(), 12)) * n).sum(1); g = np.clip(1 - face - hand, 0, 1); f = g * np.clip(d1 * 1.1, -.0060, .0050) + face * np.clip(d2 * .9, -.0018, .0018) + hand * np.clip(d2 * .7, -.0014, .0014)
for s in ('.L', '.R'):
    for q in range(1, 6):
        for j in (2, 3): p = J[f'finger{q}-{j}{s}'][0]; ax_ = J[f'finger{q}-{j}{s}'][1] - p; ax_ /= np.linalg.norm(ax_); d = v - p; r = np.linalg.norm(d, axis=1); u = d @ ax_; f -= (r < .02) * .0007 * (np.exp(-(u / .0016) ** 2) + .6 * np.exp(-((u - .0045) / .0014) ** 2))
x, y, z = v.T; front = face * (y < eL[1] + .02)
for k_ in (1, -1): f -= front * .0034 * np.exp(-((x - k_ * (.0072 + (z - EZ - .006) * .30)) / .0024) ** 2) * ss(EZ - .008, EZ + .001, z) * ss(EZ + .030, EZ + .016, z)
f += lip_seam(v, n, EZ, eL[1]); f -= front * .0009 * np.exp(-((z - EZ + .012 - .004 * np.sin(np.abs(x) * 60)) / .0018) ** 2) * ss(.020, .026, np.abs(x)) * ss(.052, .044, np.abs(x))
setv(o, v + n * f[:, None]); app(o, 'SMOOTH', factor=.25, iterations=1)
# what the clothes and armour always hide is not needed
with bpy.data.libraries.load(str(P / 'work/vest.blend')) as (a, b): b.objects = ['Vest']
vest = b.objects[0]; BVV = bvh_of(vest); v = arr(o); n = nrm(o); x, y, z = v.T; SH, WL = J['upperarm01.L'][0], J['wrist.L'][0]; dl = WL - J['lowerarm01.L'][0]; dl /= np.linalg.norm(dl)
handL = ((v - WL) @ dl > -.055) & (x > .3); keep = (z > .98) & (x < SH[0] + .045); keep &= ~((x > .15) & ((v - SH) @ (J['lowerarm01.L'][0] - SH) > .012) & (z < 1.44))
bm = bmesh.new(); bm.from_mesh(vest.data); ed = np.array([w.co[:] for w in bm.verts if w.is_boundary and w.co.z > 1.05]); bm.free(); dist = dist_to(v, ed); hid = np.zeros(len(v), bool)
for i in np.nonzero(keep & (dist > .030))[0]: hid[i] = BVV.ray_cast(Vector(v[i] - n[i] * .002), Vector(n[i]), .05)[0] is not None
keep &= ~hid; keep &= ~((x < -.3) & (z < .97) & (np.linalg.norm(v - J['wrist.R'][0], axis=1) > .3)); keep &= ~((z < 1.0) & (x > -.4)); h = o.copy(); h.data = o.data.copy(); h.name = 'Hand.L'; sc.collection.objects.link(h)
def only(ob, m, big=3000):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~m)[0]], context='VERTS'); isl, seen = [], set()
    for f0 in bm.faces:
        if f0 in seen: continue
        st = [f0]; seen.add(f0); c = []
        while st:
            q = st.pop(); c.append(q)
            for e_ in q.edges:
                for w in e_.link_faces:
                    if w not in seen: seen.add(w); st.append(w)
        isl.append(c)
    isl.sort(key=len); print(ob.name, 'pieces', [len(c) for c in isl][-5:]); [bmesh.ops.delete(bm, geom=c, context='FACES') for c in isl[:-1] if len(c) < big]; bmesh.ops.delete(bm, geom=[w for w in bm.verts if not w.link_faces], context='VERTS'); bm.to_mesh(ob.data); bm.free()
only(h, handL); keep |= (x < -.4) & (z < 1.0); only(o, keep)
for q in (o, h):
    q.data.materials.clear(); q.data.materials.append(mat('skin'))
    for p in q.data.polygons: p.use_smooth = True; p.material_index = 0
save('skin', o, h)
