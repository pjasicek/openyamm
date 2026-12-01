"""Per texture set UV triangles of the locked layout (work/uv_v1.blend, uv_orc.py): the body set (u 0..0.5 of the
upload square) and the head set (u 0.5..1), each rescaled to its own 0..1 square, glTF v-down, as
work/uv_body.npz and work/uv_head.npz with `uv` (M x 3 x 2) for gutter_fill.py and `garment` / `piece` / `zcm` (rest centre height, cm) per triangle
for the compose rasters, plus `glove` and `leg` (orc: the triangle's mean forearm+hand+finger / thigh+calf+foot weight x 100: the gloves and trousers regions). Args: none"""
import bpy, os
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'uv_v1.blend'))
me = bpy.data.objects['Body'].data
uvd = me.uv_layers['UVMap'].data
hs = np.zeros(len(me.polygons), np.int32); me.attributes['headset'].data.foreach_get('value', hs)
gv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', gv)
pc = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pc)
ob = bpy.data.objects['Body']; gn = [g.name for g in ob.vertex_groups]
glw = np.zeros(len(me.vertices))
for v in me.vertices:
    glw[v.index] = sum(e.weight for e in v.groups if any(k in gn[e.group] for k in ('Forearm', 'Hand', 'Finger')))
lgw = np.zeros(len(me.vertices))
for v in me.vertices:
    lgw[v.index] = sum(e.weight for e in v.groups if any(k in gn[e.group] for k in ('Thigh', 'Calf', 'Foot', 'Toe')))
for name, flag, du in (('body', 0, 0.0), ('head', 1, 0.5)):
    tris, gar, pie, zc, glv, lgv = [], [], [], [], [], []
    for p in me.polygons:
        if hs[p.index] != flag:
            continue
        uv = np.array([tuple(uvd[li].uv) for li in p.loop_indices])
        uv = np.c_[(uv[:, 0] - du) * 2, 1 - uv[:, 1] * 2]
        tris.append(uv); gar.append(gv[p.vertices[0]]); pie.append(pc[p.vertices[0]])
        zc.append(min(254, int(round(p.center.z * 100)))); glv.append(int(round(100 * np.mean([glw[i] for i in p.vertices])))); lgv.append(int(round(100 * np.mean([lgw[i] for i in p.vertices]))))
    tris = np.array(tris)
    np.savez(os.path.join(HERE, 'work', f'uv_{name}.npz'), uv=tris, garment=np.array(gar), piece=np.array(pie), zcm=np.array(zc), glove=np.array(glv), leg=np.array(lgv))
    print('UVSET', name, len(tris), 'tris; uv range', np.round(tris.reshape(-1, 2).min(0), 3), np.round(tris.reshape(-1, 2).max(0), 3))
