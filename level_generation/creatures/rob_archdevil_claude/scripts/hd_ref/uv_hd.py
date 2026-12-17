"""Horned Demon UVs (after mm6_gua_rebuild_claude/scripts/uv_gua.py). First the last geometry: two curved tusks
(Maestro's and the masters' white tusks; Smart Topology left only teeth) at the mouth corners, rigid on Bip01 Head,
fpart 5. Then claude_shared/uv_atlas.py on the whole body (2K set; hands denser, the head thin: it has its own set)
and on the head alone (HeadUV, 0..1: the head set). Head faces = every vertex mostly on Bip01 Head (horns, ears,
beard, tusks). Writes the body and head Meshy uploads. Never re-run after an upload went to Meshy.
Args: <in blend> <out blend> <body upload glb> <head upload glb> <report json> [key=value uv_atlas options]"""
import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas
argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, UP_BODY, UP_HEAD, REPORT = argv[:5]
options = {k: (float(v) if '.' in v else int(v) if v.isdigit() else v) for k, v in (a.split('=', 1) for a in argv[5:])}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
report = {}
# ---- tusks
B0, B1, B2 = np.array([0.045, -0.285, 0.735]), np.array([0.07, -0.318, 0.76]), np.array([0.08, -0.33, 0.815])
R0, R1, NS, NR = 0.0115, 0.0012, 8, 7
bm = bmesh.new(); bm.from_mesh(me)
fl = bm.faces.layers.int['fpart']
dl = bm.verts.layers.deform.active
hgi = body.vertex_groups['Bip01 Head'].index
new_faces = []
for sx in (1, -1):
    pts = []
    for k in range(NR + 1):
        t = k / NR
        c = (1 - t) ** 2 * B0 + 2 * (1 - t) * t * B1 + t * t * B2
        d = 2 * (1 - t) * (B1 - B0) + 2 * t * (B2 - B1); d /= np.linalg.norm(d)
        u = np.cross(d, [0, 1.0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
        r = R0 + (R1 - R0) * t ** 1.3
        ring = [bm.verts.new(Vector(((c + r * (np.cos(a) * u + np.sin(a) * w)) * [sx, 1, 1]).tolist()))
                for a in np.linspace(0, 2 * np.pi, NS, endpoint=False)]
        pts.append(ring)
    tip = bm.verts.new(Vector((B2 * [sx, 1, 1] + 0.004 * (B2 - B1) / np.linalg.norm(B2 - B1) * [sx, 1, 1]).tolist()))
    base = bm.verts.new(Vector((B0 * [sx, 1, 1]).tolist()))
    for k in range(NR):
        for j in range(NS):
            a, b_, c_, d_ = pts[k][j], pts[k][(j + 1) % NS], pts[k + 1][(j + 1) % NS], pts[k + 1][j]
            new_faces.append(bm.faces.new((a, b_, c_)) if sx > 0 else bm.faces.new((a, c_, b_)))
            new_faces.append(bm.faces.new((a, c_, d_)) if sx > 0 else bm.faces.new((a, d_, c_)))
    for j in range(NS):
        a, b_ = pts[-1][j], pts[-1][(j + 1) % NS]
        new_faces.append(bm.faces.new((a, b_, tip)) if sx > 0 else bm.faces.new((a, tip, b_)))
        a, b_ = pts[0][j], pts[0][(j + 1) % NS]
        new_faces.append(bm.faces.new((a, base, b_)) if sx > 0 else bm.faces.new((a, b_, base)))
for f in new_faces:
    f[fl] = 5; f.smooth = True
    for v in f.verts:
        v[dl].clear(); v[dl][hgi] = 1.0
bmesh.ops.recalc_face_normals(bm, faces=new_faces)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me); bm.free()
report['tusk_faces'] = len(new_faces)
# ---- masks
n = len(me.polygons)
fpart = np.zeros(n, np.int32); me.attributes['fpart'].data.foreach_get('value', fpart)
hand = np.zeros(n, np.int32); me.attributes['hand'].data.foreach_get('value', hand)
wh = np.zeros(len(me.vertices))
for v in me.vertices:
    for g in v.groups:
        if g.group == hgi: wh[v.index] = g.weight
HEAD = np.array([wh[list(p.vertices)].min() > 0.5 for p in me.polygons]) | (fpart == 5)
HAND = hand > 0
me.attributes.new('head', 'INT', 'FACE').data.foreach_set('value', HEAD.astype(int).tolist())
report['faces'] = n; report['head_faces'] = int(HEAD.sum()); report['hand_faces'] = int(HAND.sum())
for ln in [u.name for u in me.uv_layers]:
    me.uv_layers.remove(me.uv_layers[ln])
me.uv_layers.new(name='UVMap')


def vgroup(name, mask):
    g = body.vertex_groups.new(name=name)
    g.add(sorted({v for p, m in zip(me.polygons, mask) if m for v in p.vertices}), 1.0, 'REPLACE')


vgroup('TP_skull', HEAD); vgroup('TP_hand', HAND)


def single(mask):
    d = body.copy(); d.data = me.copy(); d.modifiers.clear(); d.parent = None; d.matrix_world = body.matrix_world
    bpy.context.scene.collection.objects.link(d)
    bm = bmesh.new(); bm.from_mesh(d.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not mask[f.index]], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(d.data); bm.free(); d.data.update()
    d.vertex_groups.clear()
    return d


def export(d, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.data.objects: o.select_set(o == d)
    bpy.context.view_layer.objects.active = d
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                              export_animations=False, export_materials='NONE', export_attributes=False)


report['body'] = uv_atlas.unwrap(body, group_factors={'TP_skull': 0.3, 'TP_hand': 1.5}, **options)
for g in ('TP_skull', 'TP_hand'):
    body.vertex_groups.remove(body.vertex_groups[g])
me = body.data
n2 = len(me.polygons)
assert n2 == n, ('face count changed by the weld', n, n2)
dh = single(HEAD)
report['head'] = uv_atlas.unwrap(dh, **options)
hu = me.uv_layers.get('HeadUV') or me.uv_layers.new(name='HeadUV')
idx = np.nonzero(HEAD)[0]
assert len(idx) == len(dh.data.polygons)
for k, p in enumerate(dh.data.polygons):
    q = me.polygons[int(idx[k])]
    pos = {tuple(np.round(dh.data.vertices[dh.data.loops[l].vertex_index].co, 5)): tuple(dh.data.uv_layers['UVMap'].data[l].uv) for l in p.loop_indices}
    for l in q.loop_indices:
        hu.data[l].uv = pos[tuple(np.round(me.vertices[me.loops[l].vertex_index].co, 5))]
for uvn in [u.name for u in dh.data.uv_layers if u.name != 'UVMap']:
    dh.data.uv_layers.remove(dh.data.uv_layers[uvn])
export(dh, UP_HEAD)
bpy.data.objects.remove(dh)
db = single(np.ones(n, bool))
for uvn in [u.name for u in db.data.uv_layers if u.name != 'UVMap']:
    db.data.uv_layers.remove(db.data.uv_layers[uvn])
export(db, UP_BODY)
bpy.data.objects.remove(db)
me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(report, open(REPORT, 'w'), indent=1)
print('UV ' + json.dumps({k: v for k, v in report.items() if k not in ('body', 'head')}))
for k in ('body', 'head'):
    r = report[k]
    print('UVREP', k, json.dumps({kk: r.get(kk) for kk in ('atlas', 'atlas_use', 'stretch_p90', 'fragments', 'charts_used', 'packer_used', 'fallbacks') if kk in r})[:400])
