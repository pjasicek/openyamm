"""Pictures of the axe alone: side, edge-on, three-quarter. blender -b -P axe_view.py -> review/axe.png"""
import bpy, math, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q = np.load(P / 'work/axe.npz')
me = bpy.data.meshes.new('axe'); me.from_pydata(q['v'].tolist(), [], q['f'].tolist())
for c in ((.50, .30, .10), (.62, .40, .10), (.55, .58, .62)): m = bpy.data.materials.new('m'); m.diffuse_color = (*c, 1); me.materials.append(m)
me.polygons.foreach_set('material_index', q['mat'].astype('i4'))
for k, a in enumerate((0, 90, 40)): o = bpy.data.objects.new('a', me); o.rotation_euler = (math.pi / 2, 0, math.radians(a)); o.location = (k * .5, 0, 0); sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_backface_culling = True; sh.background_type = 'VIEWPORT'; sh.background_color = (.03, .035, .05); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.5; cam.location = (.5, -5, .13); cam.rotation_euler = (math.pi / 2, 0, 0); sc.render.resolution_x, sc.render.resolution_y = 1500, 760; sc.render.filepath = str(P / 'review/axe.png'); bpy.ops.render.render(write_still=True)
