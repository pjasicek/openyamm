"""Per-triangle UVs and part class of the locked layout (work/hornet_rig.blend) -> work/uv_classes.npz.
Class by the triangle's dominant bone: 0 core (Body, Head, Abdomen), 1 wings, 2 legs (Femur/Tibia/Tarsus),
3 proboscis, 4 antennae."""
import bpy, os
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'hornet_rig.blend'))
m = bpy.data.objects['Hornet']; me = m.data
names = [g.name for g in m.vertex_groups]
dom = [names[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]


def cls(n):
    if n.startswith('Wing'): return 1
    if n.split('_')[0] in ('Femur', 'Tibia', 'Tarsus'): return 2
    if n == 'Proboscis': return 3
    if n.startswith('Ant'): return 4
    return 0


uv = me.uv_layers['UVMap'].data
tris, cl, pos = [], [], []
for p in me.polygons:
    tris.append([uv[li].uv[:] for li in p.loop_indices])
    votes = [cls(dom[v]) for v in p.vertices]
    cl.append(max(set(votes), key=votes.count))
    pos.append(np.mean([me.vertices[v].co[:] for v in p.vertices], 0))
np.savez(os.path.join(HERE, 'work', 'uv_classes.npz'), uv=np.array(tris), cls=np.array(cl), pos=np.array(pos))
print('DUMPED', len(tris), np.bincount(cl))
