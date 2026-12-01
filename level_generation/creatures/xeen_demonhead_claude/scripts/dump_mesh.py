"""Dump work/clean_v1.blend's vertices, faces and piece labels to work/raw_mesh.npz (for numpy analysis)."""
import bpy, os
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v1.blend'))
me = bpy.data.objects['Head'].data
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
me.calc_loop_triangles()
tri = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('vertices', tri)
np.savez(os.path.join(HERE, 'work', 'raw_mesh.npz'), co=co.reshape(-1, 3), tri=tri.reshape(-1, 3),
         label=np.load(os.path.join(HERE, 'work', 'pieces.npy')))
print('DUMPED', len(me.vertices))
