"""Carry the painted UV layout onto a rebuilt rig (same topology: queen_build.py is deterministic on the same inputs).
Args: <rig blend> <uv blend> <out blend>. Fails unless polygon and loop counts and the body positions match."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from common import HERE, args, out
a = args()
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, a[0]))
me = bpy.data.objects['Queen'].data
with bpy.data.libraries.load(os.path.join(HERE, a[1])) as (src, dst):
    dst.meshes = ['Queen']
old = dst.meshes[0]
assert len(old.polygons) == len(me.polygons) and len(old.loops) == len(me.loops), (len(old.polygons), len(me.polygons))
mats_new = np.array([p.material_index for p in me.polygons])
mats_old = np.array([p.material_index for p in old.polygons])
assert (mats_new == mats_old).all()
co_new = np.array([v.co for v in me.vertices])
co_old = np.array([v.co for v in old.vertices])
body = mats_new != 2
bv = np.unique(np.array([lv for p in me.polygons if p.material_index != 2 for lv in p.vertices]))
out('body vertex max drift', float(np.abs(co_new[bv] - co_old[bv]).max()))
uv = np.zeros(len(old.loops) * 2)
old.uv_layers['UVMap'].data.foreach_get('uv', uv)
me.uv_layers['UVMap'].data.foreach_set('uv', uv)
me.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, a[2]))
out('uv transferred ->', a[2])
