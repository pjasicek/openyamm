"""The eyes for the head set: X24's ninja shows two narrow glowing yellow eyes in the hood's slit, but the Smart
Topology eye pieces (P07/P08) sit behind the hood peaks and the paint shows only the slit's tanned skin. Probe the
visible slit from the front: a grid of rays along -Y -> +Y over each eye's area (x around the eye piece's centre,
z 1.56-1.70 m); for each ray the first hit on the rest mesh, its garment and its head-set texture coordinate (u, v in
the head's own 0..1 square, glTF v-down). Writes work/eye_probe.json for paint_eyes.py. Args: none"""
import bpy, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'uv_v2.blend'))
ob = bpy.data.objects['Body']; me = ob.data
rig = bpy.data.objects['Rig']
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
co = [ob.matrix_world @ v.co for v in me.vertices]
faces = [tuple(p.vertices) for p in me.polygons]
tree = BVHTree.FromPolygons(co, faces)
gv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', gv)
pc = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pc)
hs = np.zeros(len(me.polygons), np.int32); me.attributes['headset'].data.foreach_get('value', hs)
uvd = me.uv_layers['UVMap'].data
C = np.array([tuple(c) for c in co])
eyes = {s: C[pc == p].mean(0) for s, p in (('R', 7), ('L', 8))}
out = {'eyes': {s: e.tolist() for s, e in eyes.items()}, 'rays': []}
for s, e in eyes.items():
    for x in np.linspace(e[0] - 0.035, e[0] + 0.035, 141):
        for z in np.linspace(1.57, 1.67, 201):
            o = Vector((x, -0.6, z)); loc, nrm, fi, dist = tree.ray_cast(o, Vector((0, 1, 0)), 2.0)
            if loc is None:
                continue
            p = me.polygons[fi]
            # barycentric UV of the hit on the (triangulated) face
            a, b, c = (co[i] for i in p.vertices[:3])
            v0, v1, v2 = b - a, c - a, loc - a
            d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
            den = d00 * d11 - d01 * d01
            if abs(den) < 1e-14:
                continue
            w1 = (d11 * d20 - d01 * d21) / den; w2 = (d00 * d21 - d01 * d20) / den; w0 = 1 - w1 - w2
            uvs = [uvd[li].uv for li in p.loop_indices[:3]]
            u = w0 * uvs[0][0] + w1 * uvs[1][0] + w2 * uvs[2][0]; v = w0 * uvs[0][1] + w1 * uvs[1][1] + w2 * uvs[2][1]
            out['rays'].append({'side': s, 'x': float(x), 'z': float(z), 'y': float(loc.y), 'garment': int(gv[p.vertices[0]]),
                                'head': int(hs[fi]), 'u': float((u - 0.5) * 2), 'v': float(1 - v * 2)})
json.dump(out, open(os.path.join(HERE, 'work', 'eye_probe.json'), 'w'))
print('EYEPROBE', {s: [round(x, 3) for x in e] for s, e in eyes.items()}, 'rays', len(out['rays']))
