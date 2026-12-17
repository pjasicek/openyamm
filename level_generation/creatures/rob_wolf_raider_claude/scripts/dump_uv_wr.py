"""Per-face UV corners and labels of the UV master for compose_wr.py. Writes an npz: UV and HU (faces x 3 x 2, Blender
v-up), head (bool), group and piece per face (majority of its vertices), tri, co. Args: <blend> <out npz>"""
import sys

import bpy
import numpy as np

IN, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']
me = body.data
n = len(me.polygons)
loops = np.array([p.loop_indices[:] for p in me.polygons])


def uvs(name):
    a = np.zeros(len(me.loops) * 2)
    me.uv_layers[name].data.foreach_get('uv', a)
    return a.reshape(-1, 2)[loops]


def vint(name):
    a = np.zeros(len(me.vertices), np.int32)
    me.attributes[name].data.foreach_get('value', a)
    return a


head = np.zeros(n, np.int32)
me.attributes['head'].data.foreach_get('value', head)
tri = np.array([p.vertices[:] for p in me.polygons])
g, pc = vint('group'), vint('piece')
group = np.array([np.bincount(g[t]).argmax() for t in tri])
piece = np.array([np.bincount(pc[t]).argmax() for t in tri])
co = np.array([v.co[:] for v in me.vertices])
np.savez_compressed(OUT, UV=uvs('UVMap'), HU=uvs('HeadUV'), head=head.astype(bool), group=group, piece=piece, tri=tri,
                    co=co)
print('DUMPUV', n, 'faces; groups', np.bincount(group, minlength=4).tolist(), 'head', int(head.sum()))
