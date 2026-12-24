"""belly_bake.py: normals and AO of the Cuirass alone on the frozen UVs, with bake.py's settings, from work/belly/cuirass.blend -> work/belly/normal.png (4096) and ao.png (2048)."""
from pathlib import Path
s = open(Path(__file__).with_name('bake.py')).read().split("todo = sorted(set(q['part']))")[0].replace("'work/frozen/high.blend'", "'work/belly/cuirass.blend'").replace("A_ = sys.argv[sys.argv.index('--') + 1:]", "A_ = ['Body']"); exec(s)
i = parts.index('Cuirass'); k = (q['part'] == i) & ~q['lin']; h = high['Cuirass']; o = mesh('low_C', q['v'], q['f'][k], q['uv'][k], q['n'][k]); o.data.materials.append(material(nm)); sc.render.bake.cage_extrusion = .006; sc.render.bake.max_ray_distance = .015; h.hide_render = False; select(h, o); bpy.ops.object.bake(type='NORMAL'); h.hide_render = True; bpy.data.objects.remove(o); nm.filepath_raw = str(P / 'work/belly/normal.png'); nm.file_format = 'PNG'; nm.save()
low = mesh('low', q['v'], q['f'][k], q['uv'][k], q['n'][k]); low.data.materials.append(material(ao)); fp = g['part'][g['f'][:, 0]]; rest = mesh('rest', g['v'], g['f'][fp != i]); sc.world.light_settings.distance = .08; sc.cycles.samples = 96; sc.render.bake.use_selected_to_active = False; select(low); bpy.ops.object.bake(type='AO', margin=6); ao.filepath_raw = str(P / 'work/belly/ao.png'); ao.file_format = 'PNG'; ao.save(); print('BELLY BAKED')
from mathutils import Vector
from mathutils.bvhtree import BVHTree
t = BVHTree.FromObject(h, bpy.context.evaluated_depsgraph_get()); X, Z = np.arange(-.145, .1455, .001), np.arange(1.015, 1.275, .001); D = np.full((len(Z), len(X)), np.nan)
for a, z_ in enumerate(Z):
    for b, x_ in enumerate(X): r = t.ray_cast(Vector((x_, -.4, z_)), Vector((0, 1, 0)), .5); D[a, b] = -r[0].y if r[0] else np.nan
np.savez(P / 'work/belly/depth.npz', X=X, Z=Z, D=D); print('DEPTH BAKED')
