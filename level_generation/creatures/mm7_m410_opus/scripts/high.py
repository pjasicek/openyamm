"""Step 1f: the whole detailed figure in one file: work/high.blend."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
bpy.data.objects.remove(body)
for f_ in ('parts', 'skin'):
    with bpy.data.libraries.load(str(P / f'work/{f_}.blend')) as (a, b): b.objects = [n for n in a.objects if n != 'Body']
    for o in b.objects: sc.collection.objects.link(o)
for o in bpy.data.objects:                                 # one material per name after the merges
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[:-4] in COL: s.material = mat(s.material.name[:-4])
        for m in {s.material for s in o.material_slots if s.material}: m.diffuse_color = (*COL[m.name], 1)
    o.select_set(False)
if (P / 'scripts/detail.py').exists(): exec((P / 'scripts/detail.py').read_text())
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
