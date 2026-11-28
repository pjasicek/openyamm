"""Shared Blender helpers for the Bile Bloat project (run inside Blender)."""
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))


def args():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def out(*a):
    print('OUT', *a, flush=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def mesh_objects():
    return [o for o in bpy.data.objects if o.type == 'MESH']


def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def components(obj):
    """Connected vertex components (list of index arrays), largest first."""
    me = obj.data
    n = len(me.vertices)
    parent = np.arange(n)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    ev = np.zeros(len(me.edges) * 2, np.int64)
    me.edges.foreach_get('vertices', ev)
    for a, b in ev.reshape(-1, 2):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    roots = np.array([find(i) for i in range(n)])
    groups = {}
    for i, r in enumerate(roots):
        groups.setdefault(r, []).append(i)
    return sorted((np.array(g) for g in groups.values()), key=len, reverse=True)


def verts(obj):
    co = np.zeros(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get('co', co)
    return co.reshape(-1, 3)


def set_verts(obj, co):
    obj.data.vertices.foreach_set('co', np.asarray(co, np.float64).ravel())
    obj.data.update()


def clay_render(path, objs, views=('front', 'side', 'tq', 'back'), res=(1600, 1000), color=None, engine='WORKBENCH',
                lens_ortho=True, look_at=None, extent=None):
    """Orthographic clay renders of the given objects into one horizontal strip (one image per view, joined)."""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = {'texture': 'TEXTURE', 'vertex': 'VERTEX'}.get(color, 'OBJECT')
    scene.display.shading.show_cavity = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.film_transparent = False
    scene.world = scene.world or bpy.data.worlds.new('W')
    pts = []
    for o in objs:
        dg = bpy.context.evaluated_depsgraph_get()
        ev = o.evaluated_get(dg)
        m = ev.to_mesh()
        pts.append(np.array([ev.matrix_world @ v.co for v in m.vertices]))
        ev.to_mesh_clear()
    pts = np.concatenate(pts)
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2 if look_at is None else np.array(look_at)
    size = float(np.max(hi - lo)) * 1.1 if extent is None else extent
    cam_data = bpy.data.cameras.new('Cam')
    cam_data.type = 'ORTHO' if lens_ortho else 'PERSP'
    cam_data.ortho_scale = size
    cam = bpy.data.objects.new('Cam', cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    dirs = {'front': (0, -1, 0), 'back': (0, 1, 0), 'side': (1, 0, 0), 'left': (-1, 0, 0),
            'tq': (0.6, -0.8, 0.25), 'top': (0, -0.001, 1), 'low': (0.3, -0.9, -0.3)}
    files = []
    for v in views:
        d = Vector(dirs[v]).normalized()
        cam.location = Vector(c) + d * size * 3
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam_data.clip_end = size * 10
        f = f'{path}_{v}.png'
        scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        files.append(f)
    bpy.data.objects.remove(cam)
    return files
