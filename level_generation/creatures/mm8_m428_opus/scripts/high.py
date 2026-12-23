"""Step 1g: the whole detailed figure in one file: work/high.blend."""
import bpy
from pathlib import Path
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for f in ('dress', 'sleeve', 'skirt', 'hair'):
    if not (P / f'work/{f}.blend').exists(): print('missing', f); continue
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if n not in ('Body', 'Proxy')]
    for o in b.objects: sc.collection.objects.link(o)
seen = {}
for o in bpy.data.objects:                                 # one material per name
    for s in o.material_slots:
        n = s.material.name.split('.')[0]; s.material = seen.setdefault(n, s.material)
for n, m in seen.items(): m.name = n
import bmesh
sk = bpy.data.objects['Skin'].data; bm = bmesh.new(); bm.from_mesh(sk); bmesh.ops.delete(bm, geom=[f for f in bm.faces for c in [f.calc_center_median()] if c.z < (1.33 if c.y < -.02 and abs(c.x) < .10 or c.y < -.105 else 1.245)], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(sk); bm.free()      # the bust came through the bodice; low.py cuts a little more of the same place
print('HIGH', sum(len(o.data.polygons) for o in bpy.data.objects), len(bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/high.blend'))
