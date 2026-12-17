"""Set Body's vertex positions from an npz (warp_ad.py output, same vertex order). Args: <in blend> <npz> <out blend>"""
import bpy, sys
import numpy as np
IN, NPZ, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
b = bpy.data.objects['Body']; me = b.data
P = np.load(NPZ)['P']
assert len(P) == len(me.vertices), (len(P), len(me.vertices))
assert np.allclose(np.array(b.matrix_world), np.eye(4)), 'Body not at identity'
me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('WARPED', len(P))
