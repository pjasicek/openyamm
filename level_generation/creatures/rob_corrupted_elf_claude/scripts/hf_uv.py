"""Head-fix lane (Blender, headless): 1K layouts with claude_shared/uv_atlas.py for the new head set and tier A's hair,
and the Meshy upload GLBs.

Inputs (npz, glTF metres, welded): --head <npz with P, T> (the LOD0 head shell, triangle order = its primitive's),
--hair <npz with P, T> (hair + ears, LOD0). Face triangles (centroid z > --face-z and y > --face-y) are --face-factor
denser on the head layout.
Writes <out dir>/uv_head.npz and uv_hair.npz (uv per corner (T,3,2), glTF v down; tri; xyz), *_report.json, and
<out dir>/upload_a.glb (head in the top-left quadrant, hair in the top-right one: one 4K paint gives both layouts 2K),
<out dir>/upload_head.glb (head only, its own layout): static, smooth normals, no materials, glTF frame.
Args after --: head=<npz> hair=<npz> out=<dir> [face_factor=1.4] [face_z=0.03] [face_y=1.37]"""
import json
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'claude_shared'))
import uv_atlas  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
opt = dict(x.split('=', 1) for x in argv)
OUT = opt['out']
os.makedirs(OUT, exist_ok=True)
FF = float(opt.get('face_factor', 1.4))
FZ = float(opt.get('face_z', 0.03))
FY = float(opt.get('face_y', 1.37))
bpy.ops.wm.read_factory_settings(use_empty=True)


def to_blender(P):
    return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)


def unwrap(name, P, T, face_group):
    me = bpy.data.meshes.new(name)
    me.from_pydata(to_blender(P).tolist(), [], T.tolist())
    me.update()
    assert len(me.polygons) == len(T)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    factors = None
    if face_group is not None:
        g = obj.vertex_groups.new(name='Face')
        for v in np.flatnonzero(face_group):
            g.add([int(v)], 1.0, 'REPLACE')
        factors = {'Face': FF}
    rep = uv_atlas.unwrap(obj, size=1024, group_factors=factors)
    for p in me.polygons:
        assert tuple(p.vertices) == tuple(T[p.index]), 'face order changed'
    flat = np.zeros(len(me.loops) * 2, np.float32)
    me.uv_layers['UVMap'].data.foreach_get('uv', flat)
    flat = flat.reshape(-1, 2)
    uv = np.array([flat[list(p.loop_indices)] for p in me.polygons], np.float64)
    uv[..., 1] = 1 - uv[..., 1]
    np.savez(os.path.join(OUT, f'uv_{name}.npz'), uv=uv, tri=T, xyz=P[T])
    json.dump(rep, open(os.path.join(OUT, f'uv_{name}_report.json'), 'w'), indent=1, default=str)
    print('UV', name, json.dumps({k: rep.get(k) for k in ('charts_used', 'packer_used', 'use', 'stretch_p90',
                                                          'fragments', 'fallbacks')}, default=str))
    return uv


h = np.load(opt['head'])
HP, HT = h['P'].astype(float), h['T'].astype(int)
c = HP[HT].mean(1)
face = np.zeros(len(HP), bool)
ft = (c[:, 2] > FZ) & (c[:, 1] > FY)
face[np.unique(HT[ft])] = True
uv_head = unwrap('head', HP, HT, face)
r = np.load(opt['hair'])
RP, RT = r['P'].astype(float), r['T'].astype(int)
uv_hair = unwrap('hair', RP, RT, None)


def export(name, parts):
    P = np.concatenate([p for p, _, _ in parts])
    offs = np.cumsum([0] + [len(p) for p, _, _ in parts])[:-1]
    T = np.concatenate([t + o for (_, t, _), o in zip(parts, offs)])
    UV = np.concatenate([u for _, _, u in parts])
    me = bpy.data.meshes.new(name)
    me.from_pydata(to_blender(P).tolist(), [], T.tolist())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    layer = me.uv_layers.new(name='UVMap')
    loops = np.zeros((len(me.loops), 2), np.float32)
    for p in me.polygons:
        u = UV[p.index].copy()
        u[:, 1] = 1 - u[:, 1]                     # glTF v down -> Blender v up
        loops[list(p.loop_indices)] = u
    layer.data.foreach_set('uv', loops.ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for o in bpy.data.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), use_selection=True, export_format='GLB',
                              export_yup=True, export_skins=False, export_animations=False,
                              export_materials='NONE', export_attributes=False)
    print('UPLOAD', name, len(T))


quad_head = uv_head * 0.5
quad_hair = uv_hair * 0.5 + np.array([0.5, 0.0])
export('upload_a', [(HP, HT, quad_head), (RP, RT, quad_hair)])
export('upload_head', [(HP, HT, uv_head)])
print('HF_UV DONE')
