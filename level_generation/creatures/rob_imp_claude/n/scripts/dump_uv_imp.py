"""Imp copy of the Horned Demon dump_uv_hd.py (zone 4 = wing bones, fpart = the cleaned mesh part label). Writes an npz: UV and HU (faces x 3 x 2,
Blender v-up), head (bool), fpart, zone (0 upper body skin, 1 legs, 2 tail, 3 hands; by the dominant bone of the
face's vertices). Args: <blend> <out npz>"""
import bpy, sys
import numpy as np
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; me = body.data
n = len(me.polygons)
loops = np.array([p.loop_indices[:] for p in me.polygons])


def uvs(name):
    a = np.zeros(len(me.loops) * 2); me.uv_layers[name].data.foreach_get('uv', a)
    return a.reshape(-1, 2)[loops]


head = np.zeros(n, np.int32); me.attributes['head'].data.foreach_get('value', head)
fpart = np.zeros(n, np.int32); me.attributes['part'].data.foreach_get('value', fpart)
gn = {g.index: g.name for g in body.vertex_groups}
dom = []
for v in me.vertices:
    best = max(v.groups, key=lambda g: g.weight, default=None)
    dom.append(gn[best.group] if best else '')
LEG = ('Thigh', 'Calf', 'HorseLink', 'Foot', 'Hoof')
zv = np.array([3 if ('Hand' in d or 'Finger' in d) else 2 if d.startswith('Tail') else 4 if d.startswith('X') else 1 if any(k in d for k in LEG) else 0 for d in dom])
tri = np.array([p.vertices[:] for p in me.polygons])
zone = np.array([np.bincount(zv[t], minlength=5).argmax() for t in tri])
co = np.array([v.co[:] for v in me.vertices])
cz = co[tri][:, :, 2].mean(1)
np.savez_compressed(OUT, UV=uvs('UVMap'), HU=uvs('HeadUV'), head=head.astype(bool), fpart=fpart, zone=zone, cz=cz, tri=tri, co=co)
print('DUMP', n, 'faces; zones', np.bincount(zone, minlength=5).tolist(), 'head', int(head.sum()))
