"""His own falchion, export/mm7_m226_sword_opus.glb (the installed mm7_m226_sword.glb is shared with another creature and stays as it is). Same node frame: the grip's
middle at the origin, blade along +Y, the convex cutting edge towards +X. The outline is traced from references_hd/falchion.png and widened towards the sprite. No UVs yet."""
import bpy, bmesh, math, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.read_factory_settings(use_empty=True); K = .00073; Y0 = .058; WX = 1.14
px = lambda x, y: (-(x - 363) * K * WX, (1100 - y) * K + Y0)
def cr(p, n):
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; o = []
    for x in np.linspace(0, d[-1], n):
        i = min(np.searchsorted(d, x, 'right') - 1, len(d) - 2); t = (x - d[i]) / (d[i + 1] - d[i]); a, b, c, e = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(o)
EDGE = cr([px(*q) for q in ((306, 1100), (326, 1020), (316, 920), (290, 800), (258, 650), (234, 480), (230, 380), (243, 270), (278, 180), (330, 110), (400, 62))], 15); TIP = np.array(px(480, 26))
# the spine follows the same count of points; the notch and the two spikes sit between them
SP = [px(*q) for q in ((412, 1100), (411, 1030), (404, 930), (393, 830), (381, 730), (370, 640), (363, 555), (360, 475), (362, 405), (372, 340), (384, 268), (404, 224), (411, 168), (420, 118), (444, 72))]; SP = np.array(SP); spikes = {(9, 10): px(434, 302), (10, 11): px(446, 254)}
V, F, M = [], [], []
def vert(x, y, z): V.append((x, y, z)); return len(V) - 1
def face(f, m): F.append(tuple(f)); M.append(m)
n = len(EDGE); th = np.interp(np.arange(n), [0, 8, 14], [.0042, .0036, .0022]); E = [vert(*EDGE[i], 0) for i in range(n)]; tip = vert(*TIP, 0); side = {}
for s in (1, -1): side[s] = ([vert(*(EDGE[i] * .80 + SP[i] * .20), s * th[i]) for i in range(n)], [vert(*(EDGE[i] * .30 + SP[i] * .70), s * th[i] * .82) for i in range(n)], [vert(*SP[i], s * th[i] * .55) for i in range(n)])
for s in (1, -1):
    b, m, p = side[s]
    for i in range(n - 1):
        for q in ((E[i], b[i], b[i + 1], E[i + 1]), (b[i], m[i], m[i + 1], b[i + 1]), (m[i], p[i], p[i + 1], m[i + 1])): face(q if s > 0 else q[::-1], 0)
    for q in ((E[-1], b[-1], tip), (b[-1], m[-1], tip), (m[-1], p[-1], tip)): face(q if s > 0 else q[::-1], 0)
a, b = side[1][2], side[-1][2]
for i in range(n - 1):
    if (i, i + 1) in spikes:
        t = spikes[i, i + 1]; w = .5; tv = vert(*t, 0); [face(q, 0) for q in ((a[i], tv, a[i + 1]), (b[i], b[i + 1], tv), (a[i], b[i], tv), (tv, b[i + 1], a[i + 1]))]
    else: face((a[i], b[i], b[i + 1], a[i + 1]), 0)
face((a[-1], b[-1], tip), 0); face([E[0]] + [side[1][k][0] for k in range(3)] + [side[-1][k][0] for k in (2, 1, 0)], 0)
def ring(rows, m, S=12, cap=True):
    """rows of (y, half width x, half width z)"""
    o = len(V); t = np.arange(S) * 2 * math.pi / S; [vert(rx * math.cos(q), y, rz * math.sin(q)) for y, rx, rz in rows for q in t]; k = len(rows)
    for i in range(k - 1): [face((o + i * S + j, o + (i + 1) * S + j, o + (i + 1) * S + (j + 1) % S, o + i * S + (j + 1) % S), m) for j in range(S)]
    if cap: face([o + j for j in range(S)], m); face([o + (k - 1) * S + j for j in range(S)][::-1], m)
ring([(-.058, .0110, .0096), (-.048, .0114, .0099), (-.022, .0125, .0108), (.022, .0125, .0108), (.047, .0116, .0101)], 1, 10)
for y, w in ((-.0485, .0055), (.0440, .0060)): ring([(y - w, .0124, .0108), (y - w + .001, .0142, .0126), (y + w - .001, .0142, .0126), (y + w, .0124, .0108)], 2, 10)      # wide gold bands at both ends of the leather
def box(cs, m):                                            # a bar through sections (centre x, y, half height, half thickness)
    o = len(V)
    for x, y, h, t in cs: [vert(x, y + a_ * h, b_ * t) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(len(cs) - 1): [face((o + 4 * i + j, o + 4 * i + (j + 1) % 4, o + 4 * i + 4 + (j + 1) % 4, o + 4 * i + 4 + j), m) for j in range(4)]
    face([o + 3, o + 2, o + 1, o], m); k = o + 4 * (len(cs) - 1); face([k, k + 1, k + 2, k + 3], m)
box([(-.072, .066, .0085, .0060), (-.060, .060, .0052, .0065), (-.022, .0555, .0070, .0095), (.022, .0555, .0070, .0095), (.060, .060, .0052, .0065), (.072, .066, .0085, .0060)], 0)
o = len(V); S = 12; t = np.arange(S) * 2 * math.pi / S      # the pommel: a thick disc lying in the blade's plane
for z, r in ((-.0125, .0100), (-.0085, .0200), (.0085, .0200), (.0125, .0100)): [vert(r * math.cos(q), -.0745 + r * math.sin(q), z) for q in t]
for i in range(3): [face((o + i * S + j, o + i * S + (j + 1) % S, o + (i + 1) * S + (j + 1) % S, o + (i + 1) * S + j), 0) for j in range(S)]
face([o + j for j in range(S)][::-1], 0); face([o + 3 * S + j for j in range(S)], 0)
me = bpy.data.meshes.new('Sword'); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.polygons.foreach_set('material_index', M)
for nme, c, mt, ro in (('steel', (.52, .53, .57, 1), 0, .38), ('grip', (.10, .055, .035, 1), 0, .7), ('gold', (.62, .42, .13, 1), 0, .4)): m = bpy.data.materials.new(nme); m.use_nodes = True; q = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = c; q.inputs['Metallic'].default_value = mt; q.inputs['Roughness'].default_value = ro; m.diffuse_color = c; me.materials.append(m)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); print('open edges', sum(e.is_boundary for e in bm.edges), 'volume cm3', round(bm.calc_volume(signed=True) * 1e6, 1)); bm.to_mesh(me); bm.free()
me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35)); v = np.array(V); print('SWORD tris', len(me.polygons), 'y', v[:, 1].min().round(3), v[:, 1].max().round(3), 'x', v[:, 0].min().round(3), v[:, 0].max().round(3), 'tip', v[tip].round(3))
o = bpy.data.objects.new('Sword', me); bpy.context.scene.collection.objects.link(o); (P / 'export').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/sword.blend')); o.rotation_euler = (math.pi / 2, 0, 0); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(rotation=True)
bpy.ops.export_scene.gltf(filepath=str(P / 'export/mm7_m226_sword_opus.glb'), use_selection=True, export_yup=True, export_apply=True)
np.savez(P / 'work/sword.npz', v=v, f=np.array([p.vertices[:] for p in me.polygons]), m=np.array([p.material_index for p in me.polygons]))
