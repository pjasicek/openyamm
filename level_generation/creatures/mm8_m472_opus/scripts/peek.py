"""Throwaway assembly for looking: peek.py [low] -> work/peek.blend."""
import bpy, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; low = 'low' in sys.argv; bpy.ops.wm.read_factory_settings(use_empty=True)
for f in (('game',) if low else ('cuirass', 'robe', 'head', 'hair')):
    if not (P / f'work/{f}.blend').exists(): continue
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = list(a.objects)
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/peek.blend'))
