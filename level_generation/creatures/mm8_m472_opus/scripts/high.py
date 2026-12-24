"""Step 3a: the whole detailed figure in one file, work/high.blend: the source of the normal bake. Cords, waist rolls, collar and linings are not in it: their pattern is laid straight on the texels (patterns.py)."""
exec(open(__file__.replace('high.py', 'helpers.py')).read())
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
for f in ('cuirass', 'robe', 'head', 'hair'):
    for n, o in take(f).items():
        if n.startswith(('Cord', 'Knot', 'RimWaist', 'Eye')): bpy.data.objects.remove(o); continue
        o['grid'] = 0
        for p in o.data.polygons: p.use_smooth = True
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects), sorted(o.name for o in bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
