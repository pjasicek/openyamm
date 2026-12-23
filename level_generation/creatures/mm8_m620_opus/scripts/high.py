"""Step 1g: the whole detailed figure in one file: work/high.blend."""
OPEN = 'skin.blend'; exec(open(__file__.replace('high.py', 'helpers.py')).read())
for f in ('hair', 'torn_vest', 'torn_trousers', 'parts'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects]
    for o in b.objects: sc.collection.objects.link(o)
# stronger limbs than the base body: girth added round the bones, nothing at the armhole, wrist and boot
def girth(v, a, b, prof, side):
    ab = b - a; u = (v - a) @ ab / (ab @ ab); e = v - a - np.outer(u, ab); k = np.interp(u, *zip(*prof)) * (np.linalg.norm(e, axis=1) < .095) * (v[:, 0] * side > .02); return e * k[:, None]
sk = bpy.data.objects['Skin'].data; v = vco(sk); add_ = np.zeros_like(v); jp = lambda n: np.asarray(J[n][0], float)
for s, k in (('L', 1), ('R', -1)):
    add_ += girth(v, jp('upperarm01.' + s), jp('lowerarm01.' + s), [(.22, 0), (.48, .13), (.72, .13), (1.0, .06), (1.001, 0)], k)
    add_ += girth(v, jp('lowerarm01.' + s), jp('wrist.' + s), [(-.001, 0), (0, .06), (.24, .20), (.50, .19), (.80, .09), (.97, 0)], k)
    add_ += girth(v, jp('lowerleg01.' + s), jp('foot.' + s), [(.10, 0), (.32, .09), (.50, .10), (.66, 0)], k)
me_ = bpy.data.objects['Skin'].data; ed_ = np.array(me_.edge_keys); n_ = np.maximum(np.bincount(ed_.ravel(), minlength=len(v)), 1)[:, None]
for _ in range(12): q = np.zeros_like(add_); np.add.at(q, ed_[:, 0], add_[ed_[:, 1]]); np.add.at(q, ed_[:, 1], add_[ed_[:, 0]]); add_ = q / n_
fin = np.zeros_like(v); best = np.full(len(v), 9.)      # stronger fingers: they must meet when the fist closes
for s in ('.L', '.R'):
    for i in (1, 2, 3, 4, 5):
        q = [jp(f'finger{i}-{z}{s}') for z in (1, 2, 3)] + [np.asarray(J[f'finger{i}-3{s}'][1], float)]
        for z in range(3):
            ab = q[z + 1] - q[z]; u = (v - q[z]) @ ab / (ab @ ab); e = v - q[z] - np.outer(np.clip(u, 0, 1), ab); r = np.linalg.norm(e, axis=1); m = (r < best) & (r < .016); best[m] = r[m]; fin[m] = e[m] * ((.11 if i > 1 else .05) * (ss(.15, .75, u[m]) if z == 0 else 1))[:, None] if z == 0 else e[m] * (.11 if i > 1 else .05)
add_ += fin; setco(sk, v + add_); print('girth: most mm', round(1000 * float(np.linalg.norm(add_, axis=1).max()), 1))
# the vest lies over the cord: push it out to just past the cord wherever it hangs in front of it
YC = -.005; cv = np.vstack([vco(bpy.data.objects[n].data) for n in ('Cord_1', 'Cord_2')]); ca = np.arctan2(cv[:, 0], -(cv[:, 1] - YC)); cr = np.hypot(cv[:, 0], cv[:, 1] - YC); T_ = np.linspace(-math.pi, math.pi, 73); Rc = np.array([cr[np.abs((ca - t + math.pi) % (2 * math.pi) - math.pi) < .08].max() for t in T_]) + .0085
me = bpy.data.objects['Vest'].data; v = vco(me); r = np.hypot(v[:, 0], v[:, 1] - YC); need = np.interp(np.arctan2(v[:, 0], -(v[:, 1] - YC)), T_, Rc); d = np.maximum(0, need - r) * ss(1.115, 1.066, v[:, 2]) * ss(.965, 1.032, v[:, 2]); u = np.c_[v[:, 0], v[:, 1] - YC, 0 * r] / r[:, None]; setco(me, v + u * d[:, None]); print('vest over cord: moved', int((d > .0005).sum()), 'verts, most mm', round(1000 * d.max(), 1))
print('HIGH', {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
