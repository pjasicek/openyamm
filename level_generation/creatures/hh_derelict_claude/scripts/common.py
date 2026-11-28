"""Shared Blender helpers for hh_derelict_claude."""
import bpy, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def args():
    a = sys.argv
    return a[a.index('--') + 1:] if '--' in a else []


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_glb(path, keep=None):
    """Import a GLB; delete LOD/shadow meshes (anything whose name is not in keep, when keep is given)."""
    bpy.ops.import_scene.gltf(filepath=path)
    if keep is not None:
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and o.name not in keep:
                bpy.data.objects.remove(o, do_unlink=True)
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    return arm


def world_bbox(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]


VIEWS = {  # name: direction from the model to the camera (forward is -Y)
    'three_quarter': (-0.62, -0.78, 0.28), 'front': (0, -1, 0.08), 'back': (0, 1, 0.08),
    'left': (1, 0, 0.08), 'right': (-1, 0, 0.08), 'top': (0, -0.25, 1), 'under': (0, -0.3, -1),
}


def render_views(out_prefix, views=('three_quarter', 'front', 'back', 'left', 'right'), size=(1024, 1024),
                 transparent=True, engine='EEVEE', margin=1.12, sun_energy=3.0, world=0.7):
    import math
    import numpy as np
    sc = bpy.context.scene
    meshes = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
    dg = bpy.context.evaluated_depsgraph_get()
    co = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.evaluated_get(dg).data.vertices])
                         for o in meshes])
    lo, hi = co.min(0), co.max(0)
    c = Vector((lo + hi) / 2)
    rad = float(np.linalg.norm(co - np.array(c), axis=1).max())
    sc.render.engine = 'BLENDER_EEVEE' if engine == 'EEVEE' else 'BLENDER_WORKBENCH'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.5, 0.52, 0.56, 1)
    bg.inputs[1].default_value = world
    if 'hh_sun' not in sc.objects:
        sun = bpy.data.objects.new('hh_sun', bpy.data.lights.new('hh_sun', 'SUN'))
        sc.collection.objects.link(sun)
    sun = sc.objects['hh_sun']
    sun.data.energy = sun_energy
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'Standard'
    if 'hh_cam' not in sc.objects:
        cam = bpy.data.objects.new('hh_cam', bpy.data.cameras.new('hh_cam'))
        sc.collection.objects.link(cam)
    cam = sc.objects['hh_cam']
    sc.camera = cam
    cam.data.type = 'ORTHO'
    aspect = size[0] / size[1]
    cam.data.ortho_scale = 2 * rad * margin * max(1.0, aspect)
    outs = []
    for name in views:
        d = Vector(VIEWS[name]).normalized()
        cam.location = c + d * rad * 6
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.clip_end = rad * 20
        sun.rotation_euler = ((-d + Vector((0.3, 0.2, -0.9))).normalized()).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{out_prefix}_{name}.png'
        bpy.ops.render.render(write_still=True)
        outs.append(sc.render.filepath)
    return outs
