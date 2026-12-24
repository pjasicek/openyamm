"""Step 1f: the whole detailed figure in one file: work/high.blend (the source of the bake)."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
bpy.data.objects.remove(body); Z = np.load(P / 'work/folds.npz')
DROP = set(np.load(P / 'work/jumper_drop.npy').tolist())
for n, m in (('Jumper', 'wool'), ('Trousers', 'dye')): LAST.clear(); obj(n, Z[n.lower() + '_v'], [tuple(int(i) for i in f if i >= 0) for k, f in enumerate(Z[n.lower() + '_f']) if n != 'Jumper' or k not in DROP], m)
for f in ('parts', 'head', 'beard'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if not n.endswith('_low')]
    for o in b.objects: sc.collection.objects.link(o)
for o in bpy.data.objects:
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[:-4] in COL: s.material = mat(s.material.name[:-4])
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), len(bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
