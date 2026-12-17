"""Blender helpers for the fixes v2 stage (imported): mesh and pose dumps for the offline analysis, and close-up
Workbench renders of a mesh subset with per-face colours."""
import os

import bpy
import numpy as np

import wr_common as W


def iattr(me, name):
    a = np.zeros(len(me.vertices), np.int32)
    if name in me.attributes:
        me.attributes[name].data.foreach_get('value', a)
    return a


def mesh_arrays(me):
    co = np.empty(len(me.vertices) * 3, np.float64)
    me.vertices.foreach_get('co', co)
    tot = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('loop_total', tot)
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', lv)
    return co.reshape(-1, 3), lv, tot


def weights_arrays(ob):
    names = [g.name for g in ob.vertex_groups]
    vi, gi, w = [], [], []
    for v in ob.data.vertices:
        for g in v.groups:
            vi.append(v.index)
            gi.append(g.group)
            w.append(g.weight)
    return np.array(names), np.array(vi, np.int32), np.array(gi, np.int32), np.array(w, np.float64)


def dump_mesh(path, ob, extra=None, weights=False):
    me = ob.data
    co, lv, tot = mesh_arrays(me)
    d = {'co': co, 'loop_verts': lv, 'loop_tot': tot}
    for nm in ('piece', 'group', 'part', 'chain', 'graft_hand'):
        if nm in me.attributes:
            d[nm] = iattr(me, nm)
    if weights:
        d['vg_names'], d['w_v'], d['w_g'], d['w_w'] = weights_arrays(ob)
    if extra:
        d.update(extra)
    np.savez(path, **d)
    return d


def polys(lv, tot):
    off = np.concatenate([[0], np.cumsum(tot)])
    return [lv[off[i]:off[i + 1]] for i in range(len(tot))]


def tri_normals(co, plist):
    """Face normal per polygon (Newell)."""
    out = np.zeros((len(plist), 3))
    for i, p in enumerate(plist):
        P = co[p]
        Q = np.roll(P, -1, axis=0)
        out[i] = [((P[:, 1] - Q[:, 1]) * (P[:, 2] + Q[:, 2])).sum(), ((P[:, 2] - Q[:, 2]) * (P[:, 0] + Q[:, 0])).sum(),
                  ((P[:, 0] - Q[:, 0]) * (P[:, 1] + Q[:, 1])).sum()]
    return out


def make_object(name, co, plist, face_rgb=None, vert_rgb=None):
    """A new mesh object (world = identity) from positions and polygons, coloured per face (corner colours) or per
    vertex; smooth shaded. Returns the object."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(x) for x in co], [], [tuple(int(i) for i in p) for p in plist])
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    if face_rgb is not None:
        col = me.color_attributes.new('shade', 'BYTE_COLOR', 'CORNER')
        tot = np.array([len(p) for p in plist])
        rgb = np.repeat(np.asarray(face_rgb, float), tot, axis=0)
        col.data.foreach_set('color', np.hstack([rgb, np.ones((len(rgb), 1))]).ravel().astype(np.float32))
    else:
        col = me.color_attributes.new('shade', 'BYTE_COLOR', 'POINT')
        rgb = np.asarray(vert_rgb if vert_rgb is not None else np.tile([0.6, 0.6, 0.63], (len(co), 1)), float)
        col.data.foreach_set('color', np.hstack([rgb, np.ones((len(rgb), 1))]).ravel().astype(np.float32))
    me.color_attributes.active_color = col
    try:
        me.color_attributes.render_color_index = list(me.color_attributes).index(col)
    except Exception:
        pass
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


VIEWS = {
    'front': ((0, -1, 0.12), (0, 0, 1)),
    'tq': ((0.62, -0.72, 0.3), (0, 0, 1)),
    'left': ((1, 0, 0.08), (0, 0, 1)),
    'right': ((-1, 0, 0.08), (0, 0, 1)),
    'under': ((0, -0.5, -1), (0, -1, 0)),
}


def shoot(out_dir, prefix, pts, views=None, res=(700, 700), margin=1.1, culled=False):
    """Render the visible objects from each view, framed on pts."""
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene
    sc.display.shading.show_backface_culling = culled
    paths = []
    for name in (views or VIEWS):
        if isinstance(name, str):
            nm, (d, up) = name, VIEWS[name]
        else:
            nm, d, up = name
        cam = W.ortho_camera(pts, d, up, margin=margin, res=res, name='cam_' + nm)
        path = os.path.join(out_dir, f'{prefix}_{nm}.png')
        W.render_to(path, cam)
        W.remove_object(cam)
        paths.append(path)
    sc.display.shading.show_backface_culling = False
    return paths


def hide_all_but(keep):
    for o in bpy.data.objects:
        if o.type in ('MESH', 'ARMATURE'):
            o.hide_render = o not in keep


def evaluated_co(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m = ev.to_mesh()
    a = np.empty(len(m.vertices) * 3, np.float64)
    m.vertices.foreach_get('co', a)
    ev.to_mesh_clear()
    return a.reshape(-1, 3)


def assign(rig, act):
    rig.animation_data_create()
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act is not None and rig.animation_data.action_slot is None \
            and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


def pose_mats(rig):
    return np.array([np.array(pb.matrix) for pb in rig.pose.bones])


def dump_actions(rig, acts):
    """{action: (F, B, 4, 4) armature-space pose matrices per frame}, frame lists."""
    sc = bpy.context.scene
    out, frames = {}, {}
    for act in acts:
        assign(rig, act)
        f0, f1 = [int(round(x)) for x in act.frame_range]
        mats = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            mats.append(pose_mats(rig))
        out[act.name] = np.array(mats)
        frames[act.name] = (f0, f1)
    return out, frames
