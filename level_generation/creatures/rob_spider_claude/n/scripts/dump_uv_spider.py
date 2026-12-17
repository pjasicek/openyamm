"""Spider UV dump for the compose: npz with UV (faces x 3 x 2, Blender v-up), part (per face: 0 legs, 1 cephalothorax
and beads, 2 abdomen, 3 fangs; by the dominant bones of the face's vertices), leg segment (0 none, 1 femur, 2 tibia,
3 tarsus), co (rest, Blender), tri, vertex normals. Args: <uv tag>"""
import bpy, os, sys
import numpy as np

N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []) if a != '--']
TAG = argv[0]
bpy.ops.wm.open_mainfile(filepath=os.path.join(N, 'work', f'uv_{TAG}.blend'))
mesh = bpy.data.objects['Spider']; me = mesh.data
loops = np.array([p.loop_indices[:] for p in me.polygons])
a = np.zeros(len(me.loops) * 2); me.uv_layers['UVMap'].data.foreach_get('uv', a)
UV = a.reshape(-1, 2)[loops]
gn = {g.index: g.name for g in mesh.vertex_groups}
dom = [gn[max(v.groups, key=lambda g: g.weight).group] for v in me.vertices]


def vpart(d):
    if d.startswith(('Femur', 'Tibia', 'Tarsus')):
        return 0
    if d == 'Abdomen':
        return 2
    if d.startswith('Fang'):
        return 3
    return 1


def vseg(d):
    return 1 if d.startswith('Femur') else 2 if d.startswith('Tibia') else 3 if d.startswith('Tarsus') else 0


vp = np.array([vpart(d) for d in dom]); vs = np.array([vseg(d) for d in dom])
tri = np.array([p.vertices[:] for p in me.polygons])
part = np.array([np.bincount(vp[t], minlength=4).argmax() for t in tri])
seg = np.array([np.bincount(vs[t], minlength=4).argmax() for t in tri])
co = np.array([v.co[:] for v in me.vertices])
nv = np.array([v.normal[:] for v in me.vertices])
np.savez_compressed(os.path.join(N, 'work', f'uv_{TAG}_uv.npz'), UV=UV, part=part, seg=seg, tri=tri, co=co, nv=nv)
print('DUMP', len(tri), 'faces; parts', np.bincount(part, minlength=4).tolist(), 'segs', np.bincount(seg, minlength=4).tolist())
