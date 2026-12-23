import bpy; from pathlib import Path
P=Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P/'work/high.blend'))
print('NAMES',' '.join(sorted(f'{o.name}:{len(o.data.polygons)}' for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith(('Lace','Toggle')))))
