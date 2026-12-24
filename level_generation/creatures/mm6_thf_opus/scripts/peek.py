"""peek.py out.blend src.blend[:hi|:low|:name,name] ... : appends objects of several files into one scene for a look (shot.py)."""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
for s in a[1:]:
    f, _, w = s.partition(':')
    with bpy.data.libraries.load(f) as (x, y): y.objects = [n for n in x.objects if (w == '' or (w == 'hi' and not n.endswith('_low')) or (w == 'low' and (n.endswith('_low') or n + '_low' not in x.objects and not n.startswith(('Stud', 'Trim', 'BootStud', 'BracerStrap', 'Gem')))) or n in w.split(','))]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=a[0])
