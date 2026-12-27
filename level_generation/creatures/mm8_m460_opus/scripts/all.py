"""all.py <out blend> <part file> ...: puts the part files together for pictures."""
exec(open(__file__.replace('all.py', 'helpers.py')).read())
a = sys.argv[sys.argv.index('--') + 1:]; bpy.data.objects.remove(body); [take(f) for f in a[1:]]; bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/{a[0]}.blend'))
