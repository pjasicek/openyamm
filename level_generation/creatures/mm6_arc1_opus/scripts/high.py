"""Step 1g: the whole detailed figure in one file: work/high.blend."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
bpy.data.objects.remove(body)
for f in ('skin', 'gusset', 'garments', 'hair', 'gear'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if n != 'Body' and (f, n) != ('skin', 'Skin') and not (f == 'garments' and n.startswith('Sleeve'))]
    for o in b.objects: sc.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend')); print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
