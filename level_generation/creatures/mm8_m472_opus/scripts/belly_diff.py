"""belly_diff.py: the new detailed cuirass (work/belly/cuirass.blend) against the old one (work/frozen/high.blend): where they differ, and clay pictures."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; T = {}
for k, f in (('old', 'work/frozen/high.blend'), ('new', 'work/belly/cuirass.blend')):
    with bpy.data.libraries.load(str(P / f)) as (a, b): b.objects = [n for n in a.objects if n.startswith(('Cuirass', 'Rim'))]
    T[k] = {o.name.split('.0')[0]: o for o in b.objects}
co = lambda o: np.array([v.co[:] for v in o.data.vertices])
for n in T['old']:
    if n in T['new']:
        a, b = co(T['old'][n]), co(T['new'][n]); t = BVHTree.FromPolygons([tuple(x) for x in b], [tuple(p.vertices) for p in T['new'][n].data.polygons]); d = np.array([t.find_nearest(Vector(x))[3] for x in a]) * 1000; k = d > .05; print(n, len(a), len(b), 'max mm %.2f' % d.max(), 'over .05 mm:', int(k.sum()), 'box', a[k].min(0).round(3).tolist() if k.any() else '', a[k].max(0).round(3).tolist() if k.any() else '')
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'MATCAP'; sc.display.shading.studio_light = 'metal_carpaint.exr' if 'metal_carpaint.exr' in [s.name for s in bpy.context.preferences.studio_lights] else sc.display.shading.studio_light; sc.render.resolution_x = sc.render.resolution_y = 900; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = .42; sc.collection.objects.link(cam); sc.camera = cam; i = 0
for k in T:
    for o in T[k].values(): sc.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    for w in (0, 40):
        for q in T: [setattr(o, 'hide_render', q != k) for o in T[q].values() if o.name in sc.collection.objects]
        d = Vector((math.sin(math.radians(w)), -math.cos(math.radians(w)), 0)); cam.location = Vector((0, -.05, 1.18)) + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(P / f'work/tmp/bd_{k}_{w}.png'); bpy.ops.render.render(write_still=True)
print('DIFF done')
