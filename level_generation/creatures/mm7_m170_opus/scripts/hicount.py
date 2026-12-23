import bpy
from pathlib import Path
P = Path(__file__).resolve().parents[1]
with bpy.data.libraries.load(str(P/'work/high.blend')) as (a,b): b.objects=list(a.objects)
print('HI',sorted([(len(o.data.polygons),o.name) for o in b.objects if o and o.type=='MESH'],reverse=True)[:14])
