"""normal_look.py -- <out.png>: the baked normal map of the head on the game mesh: top row the map as colour, bottom row clay lit with it; cheek, ear and neck from both sides and the front."""
import bpy, sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; out = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/uv_Head.blend')); sc = bpy.context.scene; o = bpy.data.objects['Head']; g = np.load(P / 'work/bake_in.npz'); me = o.data; o.modifiers.clear()
sv = np.zeros(len(me.vertices), 'i4'); me.attributes['src'].data.foreach_get('value', sv); me.shade_smooth(); me.normals_split_custom_set_from_vertices(g['n'][sv].tolist()); im = bpy.data.images.load(str(P / 'work/Head_normal.png')); im.colorspace_settings.name = 'Non-Color'
def mat(shaded):
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); i = t.nodes.new('ShaderNodeTexImage'); i.image = im; u = t.nodes.new('ShaderNodeOutputMaterial')
    if shaded: b = t.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (.55, .36, .28, 1); b.inputs['Roughness'].default_value = .5; n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(i.outputs[0], n.inputs['Color']); t.links.new(n.outputs[0], b.inputs['Normal'])
    else: b = t.nodes.new('ShaderNodeEmission'); t.links.new(i.outputs[0], b.inputs[0])
    t.links.new(b.outputs[0], u.inputs[0]); return m
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.render.resolution_x = sc.render.resolution_y = 800; sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.18, .19, .21, 1)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.ortho_scale = .30; sc.collection.objects.link(c); sc.camera = c; l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3.2; l.data.angle = .1; sc.collection.objects.link(l); from mathutils import Euler; rows = []
for sh in (False, True):
    me.materials.clear(); me.materials.append(mat(sh)); [setattr(p, 'material_index', 0) for p in me.polygons]; row = []
    for az in (75, -75, 0, 130):                              # her left, her right, front, behind the ear
        a = math.radians(az); d = np.array([math.sin(a), -math.cos(a), 0]); c.location = np.array([0, -.03, 1.545]) + d * 2; c.rotation_euler = Euler((math.pi / 2, 0, a)); l.rotation_euler = Euler((math.radians(62), 0, a - .9)); sc.render.filepath = str(P / f'work/tmp/nl_{int(sh)}_{az}.png'); bpy.ops.render.render(write_still=True); i = bpy.data.images.load(sc.render.filepath); q = np.zeros(800 * 800 * 4, 'f4'); i.pixels.foreach_get(q); row.append(q.reshape(800, 800, 4))
    rows.append(np.concatenate(row, 1))
q = np.concatenate(rows[::-1], 0); i = bpy.data.images.new('o', q.shape[1], q.shape[0]); i.pixels.foreach_set(q.ravel()); i.filepath_raw = str(P / out); i.file_format = 'PNG'; i.save()
