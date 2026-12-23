"""Pictures of the dagger beside the installed one -> review/st2_dagger.png."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def load(f, x, spin):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(f))
    for o in set(bpy.data.objects) - a:
        if o.type != 'MESH' or 'LOD' in o.name: bpy.data.objects.remove(o); continue
        o.matrix_world = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(spin), 4, 'Z') @ o.matrix_world
for i, s in enumerate((0, 35, 90, 180)): load(P / 'export/mm8_m424_dagger_opus.glb', -.18 + i * .13, s)
load(P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m424_dagger.glb', .40, 0)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .32, .35, 1)
for d, e in (((.5, .9, -.7), 4), ((-.8, .5, -.3), 2)):
    l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = e; l.data.angle = .3; l.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = .78; c.location = (.11, -2, .55); c.rotation_euler = (Vector((.11, 0, .15)) - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 1500, 960; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False; sc.render.filepath = str(P / 'review/st2_dagger.png'); bpy.ops.render.render(write_still=True)
