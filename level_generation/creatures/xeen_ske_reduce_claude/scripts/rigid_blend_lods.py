"""Copied 2026-12-01 from hh_tyrant_armour_reduce_mr/scripts/blend_lods.py (unchanged apart from this line and an
optional ratios argument: 0.5,0.25,0.12 by default).

Blender: LOD0 from a reduction (transferred custom normals) and LOD1-3 by the creature project's prop route
(hh_kreegan_lords_claude/scripts/blend_stage.py export: collapse decimation of LOD0 at 0.5 / 0.25 / 0.12, UVs kept,
triangulated, smooth shading). Dumps per level: positions, triangle corners, corner UVs and normals.
With <pre_b.npz> (a second qem.py result started from LOD0) LOD1-3 collapse that pre-cut to the same counts.
Usage: blender -b --factory-startup --python blend_lods.py -- <in_b.npz> <out_lods.npz> [<pre_b.npz> [levels, e.g. 1 or 123]]"""
import sys

import bpy
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
src, out = args[0], args[1]
lod1_src = args[2] if len(args) > 2 else None
pre_levels = {int(c) for c in args[3]} if len(args) > 3 else {1, 2, 3}
ratios = [float(r) for r in args[4].split(',')] if len(args) > 4 else [0.5, 0.25, 0.12]
bpy.ops.wm.read_factory_settings(use_empty=True)


def build(path, name):
    d = np.load(path)
    V, F, wuv, vn = d['verts'], d['faces'], d['wuv'], d['vnormal']
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist())
    me.update()
    uv = me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv', wuv.astype(np.float32).reshape(-1))
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o, me, vn


obj, me, vn = build(src, 'LOD0')


def dump(o):
    m = o.data
    m.calc_loop_triangles()
    nl = len(m.loops)
    lv = np.zeros(nl, np.int32)
    m.loops.foreach_get('vertex_index', lv)
    luv = np.zeros(nl * 2, np.float32)
    m.uv_layers.active.data.foreach_get('uv', luv)
    ln = np.zeros(nl * 3, np.float32)
    m.corner_normals.foreach_get('vector', ln)
    pos = np.zeros(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get('co', pos)
    tl = np.zeros(len(m.loop_triangles) * 3, np.int32)
    m.loop_triangles.foreach_get('loops', tl)
    return pos.reshape(-1, 3), lv, luv.reshape(-1, 2), ln.reshape(-1, 3), tl.reshape(-1, 3)


def keep_group(o):
    """Inverted decimate group (mm6_dwa1_reduce_claude/build_lods_keep_spike.py; Blender never collapses an edge of a
    zero-weight vertex) on the mesh's extreme vertices along 13 directions (axes, face and corner diagonals: the fit
    turns the part into its bone's frame, so the axis extremes alone do not keep the fitted bounds): every LOD keeps
    LOD0's bounds and its outermost horn, spike and blade points (the coarsest LOD's bounds feed picking).
    Keeping every tip and each piece's top as well stalled the LOD3 collapse at 1.8 x its count (pauldron 390 of 215)."""
    m = o.data
    co = np.zeros(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    used = np.zeros(len(co), bool)
    corner = np.zeros(len(m.loops), np.int32)
    m.loops.foreach_get('vertex_index', corner)
    used[corner] = True
    idx = np.where(used)[0]
    dirs = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1),
            (1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1)]
    proj = co[idx] @ np.array(dirs, float).T
    keep = {int(idx[i]) for i in proj.argmin(0)} | {int(idx[i]) for i in proj.argmax(0)}
    g = o.vertex_groups.new(name='LOD_Keep')
    g.add(sorted(keep), 1.0, 'REPLACE')
    return len(keep)


levels = {}
base = obj
if lod1_src:
    # LOD1-3 collapse a qem.py pre-cut (exact source vertices) to the same counts: fewer Blender collapses, fewer
    # UVs slid off the charts
    base, m1, vn1 = build(lod1_src, 'PRE')
    scale = len(me.polygons) / len(m1.polygons)
    print('PRE', len(m1.polygons), 'levels', sorted(pre_levels))
for level, ratio in enumerate(ratios, start=1):
    src_obj = base if level in pre_levels else obj
    if src_obj is not obj:
        ratio = min(1.0, ratio * scale)
    lod = src_obj.copy()
    lod.data = src_obj.data.copy()
    lod.name = f'LOD{level}'
    bpy.context.scene.collection.objects.link(lod)
    nkeep = keep_group(lod)
    mod = lod.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    mod.vertex_group = 'LOD_Keep'
    mod.invert_vertex_group = True
    for x in bpy.context.scene.objects:
        x.select_set(x == lod)
    bpy.context.view_layer.objects.active = lod
    bpy.ops.object.modifier_apply(modifier=mod.name)
    levels[level] = dump(lod)
    print('LOD', level, len(lod.data.polygons), 'kept vertices', nkeep)
# LOD0: the reduction's own corner normals (transferred from the source), set after the LOD copies were taken
me.normals_split_custom_set_from_vertices(vn.astype(np.float32).tolist())
levels[0] = dump(obj)
arrays = {}
for level, (pos, lv, luv, ln, tl) in levels.items():
    for k, v in (('pos', pos), ('lv', lv), ('luv', luv), ('ln', ln), ('tl', tl)):
        arrays[f'{k}{level}'] = v
np.savez(out, **arrays)
print('LODS', out, [len(levels[i][4]) for i in range(4)])
