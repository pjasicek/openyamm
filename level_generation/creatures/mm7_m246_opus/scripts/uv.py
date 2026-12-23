"""Step 5a: uv.py <Head|Body|Sword>: splits the frozen mesh into texture sets and unwraps each with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow).
Writes work/uv_<set>.blend, work/uv_<set>.json and work/geo_<set>.npz (v, w, f, n per corner, uv per corner, part, fid = face in rig.npz). Frozen once painted."""
import bpy, bmesh, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; quick = 'quick' in sys.argv; g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]
if which == 'Sword':
    bpy.ops.wm.read_factory_settings(use_empty=True); V, F, CN = g['sv'], g['sf'], g['sw_n']; me = bpy.data.meshes.new('Sword'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('Sword', me); bpy.context.scene.collection.objects.link(o); keep = np.ones(len(F), bool); part = np.zeros(len(V), int); other = None
else:
    bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); o = bpy.data.objects['M246']; V, F, CN, part = g['v'], g['f'], g['cn'], g['part']; assert len(o.data.polygons) == len(F) and (np.array([p.vertices[:] for p in o.data.polygons]) == F).all()
    pf = np.array(parts)[part[F[:, 0]]]; base = np.array([x.split('.')[0] for x in pf]); ce = V[F].mean(1); head = np.isin(base, ['Eye', 'Tusk', 'Goatee', 'Hair']) | ((pf == 'Skin') & (ce[:, 2] > 1.545) & (np.abs(ce[:, 0]) < .175)); keep = head if which == 'Head' else ~head
me = o.data; a = me.attributes.new('fid', 'INT', 'FACE'); a.data.foreach_set('value', np.arange(len(F))); kw = {}
if which != 'Sword':
    # what never shows needs no texels to speak of; faces and hands more
    ov = o.copy(); ov.data = me.copy(); ov.name = 'Other'; bpy.context.scene.collection.objects.link(ov); other = ov
    G = {}
    def group(name, faces): q = o.vertex_groups.new(name=name); q.add([int(i) for i in np.unique(F[faces])], 1.0, 'REPLACE'); return name
    if which == 'Head': kw['group_factors'] = {group('FACE', ((pf == 'Skin') & (ce[:, 1] < -.02)) | np.isin(base, ['Eye', 'Tusk'])): 1.45, group('BEARD', base == 'Goatee'): 1.2}
    else: kw['group_factors'] = {group('HANDS', (pf == 'Hand.L') | ((pf == 'Skin') & (ce[:, 0] < -.55))): 1.25, group('SOLES', base == 'Sole'): .6}
    for x, k in ((o, keep), (ov, ~keep)):
        bm = bmesh.new(); bm.from_mesh(x.data); lay = bm.faces.layers.int['fid']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not k[f[lay]]], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(x.data); bm.free()
    kw['vis_objects'] = [ov]
bpy.context.view_layer.objects.active = o; o.select_set(True)
if quick: kw.update(sparrow_seconds=8, sparrow_runs=1)
rep = uv_atlas.unwrap(o, size=dict(Body=2048).get(which, 1024), margin_px=2, cut_closed=True, **kw); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); print('UV', which, json.dumps({k: v for k, v in rep.items() if k not in ('log', 'seam_log')}, default=str)[:1500])
if other: bpy.data.objects.remove(other)
me = o.data; fid = np.array([x.value for x in me.attributes['fid'].data]); u = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2); co = np.array([v.co[:] for v in me.vertices]); UV = np.zeros((len(fid), 3, 2)); assert sorted(fid.tolist()) == np.flatnonzero(keep).tolist()
for i, p in enumerate(me.polygons):                        # corner by corner back to the frozen mesh
    q = co[list(p.vertices)]; t = V[F[fid[i]]]; d = np.linalg.norm(t[:, None] - q[None], axis=2); k = d.argmin(1); assert d.min(1).max() < 1e-4 and len(set(k.tolist())) == 3, (i, d); UV[i] = u[np.array(p.loop_indices)[k]]
np.savez(P / f'work/geo_{which}.npz', v=V, f=F[fid], n=CN[fid], uv=UV, part=part, fid=fid); o.name = which; bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend')); print('GEO', which, len(fid), 'uv', UV.min((0, 1)), UV.max((0, 1)))
