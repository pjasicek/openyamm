"""swap_high.py: after the freeze, studs, piping, buckle, tongue and sheath of work/parts.blend (parts.py) replace those of work/high.blend; every other part stays. Vest and skirt must be the same surface as before."""
import bpy, shutil; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; F = str(P / 'work/high.blend'); bpy.ops.wm.open_mainfile(filepath=F); NEW = lambda n: n.startswith(('Stud.', 'Trim_')) or n in ('Buckle', 'Tongue', 'Sheath'); co = lambda o: np.array([v.co[:] for v in o.data.vertices])
with bpy.data.libraries.load(str(P / 'work/parts.blend')) as (a, b): names = [n for n in a.objects if not n.endswith('_low')]; b.objects = list(names)
new = dict(zip(names, b.objects)); worst = {n: float(np.abs(co(new[n]) - co(bpy.data.objects[n])).max()) for n in names if not NEW(n) and n in bpy.data.objects}; print('largest shift of a part that stays', max(worst.values()), 'missing', [n for n in names if not NEW(n) and n not in worst])
assert max(worst.values()) < 1e-5
for o in [o for o in bpy.data.objects if o.library is None and NEW(o.name) and o not in b.objects]: bpy.data.objects.remove(o)
for n, o in new.items():
    if not NEW(n): bpy.data.objects.remove(o); continue
    o.name = n; bpy.context.scene.collection.objects.link(o)
for o in bpy.data.objects:
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name[-4:-3] == '.' and s.material.name[:-4] in bpy.data.materials: s.material = bpy.data.materials[s.material.name[:-4]]
print('SWAPPED', sum(NEW(o.name) for o in bpy.data.objects), 'objects', sorted({m.name for o in bpy.data.objects if o.type == 'MESH' for m in o.data.materials if m})); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=F, compress=False); shutil.copy2(F, P / 'work/frozen/high.blend')
