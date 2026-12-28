"""blender -b --factory-startup -P shot_cutlass.py: grey cutlass from the side, along the edge and three-quarter, with the native sprite above at the same size and the installed sword below -> review/stop0b/cutlass.png."""
import bpy, math, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path.insert(0, str(P / 'scripts'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'BLENDER_WORKBENCH'; sh = S.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; S.display.render_aa = '16'; w = bpy.data.worlds.new('w'); S.world = w; w.color = (.12, .13, .145); S.view_settings.view_transform = 'Standard'
def load(f, keep='Sword'):
    o0 = set(S.objects); bpy.ops.import_scene.gltf(filepath=str(f)); n = [o for o in S.objects if o not in o0 and o.type == 'MESH']
    for o in n: o.hide_render = o.name.split('.')[0] != keep
    return next(o for o in n if o.name.split('.')[0] == keep)
new = load(P / 'export/mm6_ske_sword_opus.glb'); old = load(R / 'assets_source/worlds/mm6/models/mm6_ske_sword.glb')
for m in bpy.data.materials:
    n = next((x for x in (m.node_tree.nodes if m.node_tree else []) if x.type == 'BSDF_PRINCIPLED'), None); m.diffuse_color = (.5, .5, .5, 1) if n is None or n.inputs[0].is_linked else n.inputs[0].default_value[:]
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; W, H = 1600, 460; S.render.resolution_x, S.render.resolution_y = W, H; cam.data.ortho_scale = .78; f = P / 'work/tmp/cut.png'; cells = []
def shot(o, right, up, mid=.264):
    for q in (new, old): q.hide_render = q is not o
    r, u = Vector(right).normalized(), Vector(up).normalized(); b = r.cross(u); u = b.cross(r); M = Matrix((r, u, b)).transposed(); G = o.matrix_world.to_3x3() @ Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).inverted() if False else Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))   # glTF axes -> Blender axes
    cam.matrix_world = Matrix.Translation(G @ (Vector((0, mid, .012)) + b * 2)) @ (G @ M).to_4x4(); S.render.filepath = str(f); bpy.ops.render.render(write_still=True); i = bpy.data.images.load(str(f)); p = np.empty(W * H * 4, 'f4'); i.pixels.foreach_get(p); bpy.data.images.remove(i); cells.append(p.reshape(H, W, 4)[..., :3])
shot(new, (0, 1, 0), (0, 0, 1)); shot(new, (0, 1, 0), (1, 0, 0)); shot(new, (.55, .8, .1), (-.3, 0, 1), .25); shot(old, (0, 1, 0), (0, 0, 1))
s = bpy.data.images.load(str(P.parent / 'mm6_ske/native/skesta2.png')); sw, shh = s.size; a = np.empty(sw * shh * 4, 'f4'); s.pixels.foreach_get(a); a = a.reshape(shh, sw, 4)[::-1]
k = W / .78 * .68 / 118; yy = ((np.arange(H) + .5 - H / 2) / k + 156 - .012 * 118 / .68).astype(int); xx = ((np.arange(W) + .5 - W / 2) / k + 119.2 + .264 * 118 / .68).astype(int); q = a[yy.clip(0, shh - 1)][:, xx.clip(0, sw - 1)]; c = np.where(q[..., 3:] > .5, q[..., :3], .38); cells.insert(0, c[::-1])
o = np.concatenate(cells[::-1], 0); im = bpy.data.images.new('o', W, o.shape[0]); im.pixels.foreach_set(np.concatenate([o, np.ones(o.shape[:2] + (1,))], 2).astype('f4').ravel()); im.filepath_raw = str(P / 'review/stop0b/cutlass.png'); im.file_format = 'PNG'; im.save(); print('SHEET', im.filepath_raw)
