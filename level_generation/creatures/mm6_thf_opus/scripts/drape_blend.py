"""The draped sheet as a Blender object next to the garments, for looking: drape_blend.py out.blend"""
import bpy, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for f in ('parts', 'head', 'hair'):
    with bpy.data.libraries.load(str(P / f'work/{f}.blend')) as (a, b): b.objects = [n for n in a.objects if not n.endswith('_low')]
    for o in b.objects: sc.collection.objects.link(o)
D = np.load(P / 'work/drape.npz'); me = bpy.data.meshes.new('Cloak'); me.from_pydata(D['x'].tolist(), [], D['quads'].tolist()); o = bpy.data.objects.new('Cloak', me); sc.collection.objects.link(o)
m = bpy.data.materials.new('cl'); m.diffuse_color = (.11, .15, .065, 1); me.materials.append(m)
for p in me.polygons: p.use_smooth = True
H = np.load(P / 'work/hood.npz')
for n_, key in (('Hood', 'x'), ('Hood0', 'x0')):
    h = bpy.data.meshes.new(n_); q = [list(dict.fromkeys(f)) for f in H['quads'].tolist()]; h.from_pydata(H[key].tolist(), [], [f for f in q if len(f) > 2]); o = bpy.data.objects.new(n_, h); sc.collection.objects.link(o); h.materials.append(m); o.hide_render = True
    for p in h.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
