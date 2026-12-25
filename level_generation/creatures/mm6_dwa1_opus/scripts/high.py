"""Step 1e: the whole detailed figure in one file: work/high.blend. high.py [files], default cloth parts head"""
import bpy, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for f in a or ('cloth', 'parts', 'head'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if n != 'Body']
    for o in b.objects: sc.collection.objects.link(o)
for m in list(bpy.data.materials):                         # one material per name
    k = m.name.split('.')[0]
    if k != m.name and k in bpy.data.materials: m.user_remap(bpy.data.materials[k])
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
