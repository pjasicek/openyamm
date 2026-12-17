"""Shared helpers for the wolf raider Blender scripts (imported, never run on its own): project paths, script
arguments, group ids, connected components and fitted orthographic Workbench renders."""
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project
REPO = os.path.abspath(os.path.join(N, '..', '..', '..'))
MM9_RIG = os.path.join(REPO, 'level_generation', 'creatures', 'mm9_wolf_claude', 'work', 'mm9_wolf_rig.blend')
GROUPS = ['wolf_body', 'wolf_small', 'wolf_tack', 'rider']
GROUP_COLOURS = {0: (0.42, 0.42, 0.95), 1: (1.0, 0.85, 0.1), 2: (0.95, 0.25, 0.2), 3: (0.2, 0.85, 0.45)}


def args():
    return [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])]


def p(*parts):
    return os.path.join(N, *parts)


def components(bm):
    """Connected components of a bmesh: (label per vertex, list of vertex index lists)."""
    bm.verts.ensure_lookup_table()
    label = -np.ones(len(bm.verts), int)
    comps = []
    for v in bm.verts:
        if label[v.index] >= 0:
            continue
        k = len(comps)
        st = [v]
        label[v.index] = k
        idx = []
        while st:
            x = st.pop()
            idx.append(x.index)
            for e in x.link_edges:
                w = e.other_vert(x)
                if label[w.index] < 0:
                    label[w.index] = k
                    st.append(w)
        comps.append(idx)
    return label, comps


def setup_workbench(res=(1200, 900), color_type='VERTEX', bg=(0.2, 0.2, 0.22)):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'
    sh.color_type = color_type
    sh.show_cavity = True
    sh.background_type = 'VIEWPORT'
    sh.background_color = bg
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    return sc


def set_vertex_colours(ob, name, rgb):
    """rgb: (n, 3) per vertex; creates/overwrites a BYTE_COLOR point attribute and makes it the shown one."""
    me = ob.data
    if name in me.color_attributes:
        me.color_attributes.remove(me.color_attributes[name])
    col = me.color_attributes.new(name, 'BYTE_COLOR', 'POINT')
    flat = np.hstack([np.asarray(rgb, float), np.ones((len(rgb), 1))]).ravel()
    col.data.foreach_set('color', flat.astype(np.float32))
    me.color_attributes.active_color = col
    try:
        me.color_attributes.render_color_index = list(me.color_attributes).index(col)
    except Exception:
        pass
    return col


def ortho_camera(points, direction, up=(0, 0, 1), margin=1.08, res=(1200, 900), name='cam'):
    """An orthographic camera looking along -direction (from the side 'direction' points to), framing all points."""
    sc = bpy.context.scene
    P = np.asarray(points, float)
    d = Vector(direction).normalized()
    upv = Vector(up)
    right = d.cross(upv).normalized() * -1   # camera right when looking along -d with up 'up'
    camup = right.cross(-d).normalized()
    pr = P @ np.array(right)
    pu = P @ np.array(camup)
    pd = P @ np.array(d)
    w, h = pr.max() - pr.min(), pu.max() - pu.min()
    aspect = res[0] / res[1]
    scale = max(w, h * aspect) * margin
    ctr = Vector(right) * (pr.max() + pr.min()) / 2 + Vector(camup) * (pu.max() + pu.min()) / 2
    dist = (pd.max() - pd.min()) + 10.0
    loc = ctr + d * (pd.max() + 5.0)
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO'
    cd.ortho_scale = scale
    cd.clip_start = 0.01
    cd.clip_end = dist + 10
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    # camera axes: X right, Y up, Z back toward the viewer (it looks along its -Z)
    m = Matrix((tuple(right) + (0,), tuple(camup) + (0,), tuple(d) + (0,), (0, 0, 0, 1))).transposed()
    cam.matrix_world = Matrix.Translation(loc) @ m
    sc.camera = cam
    return cam


def render_to(path, cam=None):
    sc = bpy.context.scene
    if cam is not None:
        sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def remove_object(ob):
    bpy.data.objects.remove(ob, do_unlink=True)
