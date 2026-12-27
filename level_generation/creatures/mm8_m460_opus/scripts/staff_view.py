"""work/staff.npz in the rest pose's grip -> work/staff.blend (for pictures), and the 4x4 rest place of the staff -> work/staff_rest.npy."""
exec(open(__file__.replace('staff_view.py', 'helpers.py')).read())
g = json.loads((P / 'work/grip.json').read_text()); ax = np.array(g['axis']); al = np.array(g['along']); x = al - ax * (al @ ax); x /= np.linalg.norm(x); a = math.radians(40); z = np.cross(x, ax); x = x * math.cos(a) + z * math.sin(a); z = np.cross(x, ax); M = np.eye(4); M[:3, 0] = x; M[:3, 1] = ax; M[:3, 2] = z; M[:3, 3] = g['centre']; np.save(P / 'work/staff_rest.npy', M); print('det', np.linalg.det(M[:3, :3]).round(3), 'foot', (M[:3, 1] * -1.30 + M[:3, 3]).round(3))
d = np.load(P / 'work/staff.npz'); me = bpy.data.meshes.new('Staff'); me.from_pydata((d['v'] @ M[:3, :3].T + M[:3, 3]).tolist(), [], d['f'].tolist()); o = bpy.data.objects.new('Staff', me); sc.collection.objects.link(o); [me.materials.append(mat(m)) for m in ('gold', 'shaft', 'gem', 'pale')]; me.polygons.foreach_set('material_index', d['c'].tolist())
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(38)); save('staff', ['Staff'])
