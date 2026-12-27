"""names.py: objects of work/high.blend against the parts of work/rig.npz, with their materials (Blender)."""
import bpy, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); parts = {str(x) for x in g['parts']}
bpy.ops.wm.open_mainfile(filepath=str(P / 'work/high.blend')); H = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
print('NOT IN HIGH', sorted(parts - set(H))); print('ONLY IN HIGH', sorted(set(H) - parts))
for n, o in sorted(H.items()):
    if not n.startswith('Stud') or n in ('Stud0', 'Studs'): print(n, len(o.data.polygons), [m.name for m in o.data.materials if m])
