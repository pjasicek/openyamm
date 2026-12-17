"""Imp UVs (after rob_horned_demon_claude/scripts/uv_hd.py): claude_shared/uv_atlas.py on the whole body (hands
denser, the head thin: it has its own set) and on the head alone (HeadUV, 0..1: the 1K head set). Head faces = every
vertex mostly on Bip01 Head (horns, ear frills, teeth, eyes). Writes the body and head Meshy uploads (bind pose, no
skin). Never re-run after an upload went to Meshy.
Args: <in blend> <out blend> <body upload glb> <head upload glb> <report json> [key=value uv_atlas options]"""
import bpy, bmesh, sys, os, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'claude_shared'))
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
n = len(me.polygons)
nv = len(me.vertices)
gi = {g.name: g.index for g in body.vertex_groups}


def wsum(keys):
    w = np.zeros(nv)
    ids = {gi[k] for k in gi if any(s in k for s in keys)}
    for v in me.vertices:
        for g in v.groups:
            if g.group in ids: w[v.index] += g.weight
    return w


wh = wsum(['Bip01 Head'])
whand = wsum(['L Hand', 'R Hand'])
wwing = wsum(['Xw', 'Xp', 'Xa'])
HEAD = np.array([wh[list(p.vertices)].min() > 0.5 for p in me.polygons])
HAND = np.array([whand[list(p.vertices)].min() > 0.5 for p in me.polygons])
WING = np.array([wwing[list(p.vertices)].min() > 0.5 for p in me.polygons])
me.attributes.new('head', 'INT', 'FACE').data.foreach_set('value', HEAD.astype(int).tolist())
report.update(faces=n, head_faces=int(HEAD.sum()), hand_faces=int(HAND.sum()), wing_faces=int(WING.sum()))
for ln in [u.name for u in me.uv_layers]:
    me.uv_layers.remove(me.uv_layers[ln])
me.uv_layers.new(name='UVMap')


def vgroup(name, mask):
    g = body.vertex_groups.new(name=name)
    g.add(sorted({v for p, m in zip(me.polygons, mask) if m for v in p.vertices}), 1.0, 'REPLACE')


vgroup('TP_skull', HEAD); vgroup('TP_hand', HAND); vgroup('TP_wing', WING & ~HAND)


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


report['body'] = uv_atlas.unwrap(body, group_factors={'TP_skull': 0.3, 'TP_hand': 1.4, 'TP_wing': 0.85}, **options)
for g in ('TP_skull', 'TP_hand', 'TP_wing'):
    body.vertex_groups.remove(body.vertex_groups[g])
me = body.data
assert len(me.polygons) == n, ('face count changed by the weld', n, len(me.polygons))
dh = single(HEAD)
report['head'] = uv_atlas.unwrap(dh, **options)
hu = me.uv_layers.get('HeadUV') or me.uv_layers.new(name='HeadUV')
idx = np.nonzero(HEAD)[0]
assert len(idx) == len(dh.data.polygons)
for k, p in enumerate(dh.data.polygons):
    q = me.polygons[int(idx[k])]
    pos = {tuple(np.round(dh.data.vertices[dh.data.loops[l].vertex_index].co, 5)): tuple(dh.data.uv_layers['UVMap'].data[l].uv)
           for l in p.loop_indices}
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
    print('UVREP', k, json.dumps({kk: r.get(kk) for kk in ('atlas', 'atlas_use', 'stretch_p90', 'fragments', 'charts_used',
                                                         'packer_used', 'fallbacks') if kk in r})[:400])
