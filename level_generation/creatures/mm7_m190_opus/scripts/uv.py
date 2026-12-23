"""Step 5a: uv.py <Head|Body>: splits the frozen mesh into two texture sets and unwraps each with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow).
Head 1K = skin of the head, eyes, all hair; Body 2K = everything else, helmet included. Writes work/uv_<set>.blend, work/uv_<set>.json and
work/geo_<set>.npz (v, f, n per corner, uv per corner, part, fid = face in rig.npz). Frozen once painted."""
import bpy, bmesh, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; quick = 'quick' in sys.argv; g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]; V, F, CN, part = g['v'], g['f'], g['cn'], g['part']
HEAD = ('Skin', 'Eye', 'Beard', 'Moustache', 'Braid', 'Bead', 'Tuft', 'Hair'); pf = np.array(parts)[part[F[:, 0]]]; base = np.array([x.split('.')[0] for x in pf]); ce = V[F].mean(1); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; head = np.isin(base, HEAD); keep = head if which == 'Head' else ~head
bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new(which); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new(which, me); bpy.context.scene.collection.objects.link(o); assert len(me.polygons) == len(F)
a = me.attributes.new('fid', 'INT', 'FACE'); a.data.foreach_set('value', np.arange(len(F))); ov = o.copy(); ov.data = me.copy(); ov.name = 'Other'; bpy.context.scene.collection.objects.link(ov); GF = {}
def group(name, faces, k): q = o.vertex_groups.new(name=name); q.add([int(i) for i in np.unique(F[faces])], 1.0, 'REPLACE'); GF[name] = k
if which == 'Head':
    group('FACE', (base == 'Skin') & (ce[:, 1] < -.03) | (base == 'Eye'), 1.6); group('LIP', np.isin(base, ['Moustache']), 1.15)
else:
    group('HANDS', base == 'Hand', 1.35); group('HELM', np.isin(base, ['Helm', 'Helm_rim', 'Horn', 'Horn_ring', 'Spike', 'Spike_ring', 'Buckle']), 1.25); group('SOLES', np.array(['_sole' in x for x in pf]), .6); group('LEGS', np.isin(base, ['Legs', 'Breeches']), .6)
for x, k in ((o, keep), (ov, ~keep)):
    bm = bmesh.new(); bm.from_mesh(x.data); lay = bm.faces.layers.int['fid']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not k[f[lay]]], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(x.data); bm.free()
bpy.context.view_layer.objects.active = o; o.select_set(True); kw = dict(group_factors=GF, vis_objects=[ov])
if quick: kw.update(sparrow_seconds=8, sparrow_runs=1)
rep = uv_atlas.unwrap(o, size=dict(Body=2048, Head=1024)[which], margin_px=4 if which == 'Body' else 2, cut_closed=True, **kw); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); print('UV', which, json.dumps({k: v for k, v in rep.items() if k not in ('log', 'seam_log')}, default=str)[:1500])
bpy.data.objects.remove(ov); me = o.data; fid = np.array([x.value for x in me.attributes['fid'].data]); u = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2); co = np.array([v.co[:] for v in me.vertices]); UV = np.zeros((len(fid), 3, 2)); assert sorted(fid.tolist()) == np.flatnonzero(keep).tolist()
for i, p in enumerate(me.polygons):                        # corner by corner back to the frozen mesh
    q = co[list(p.vertices)]; t = V[F[fid[i]]]; d = np.linalg.norm(t[:, None] - q[None], axis=2); k = d.argmin(1); assert d.min(1).max() < 1e-4 and len(set(k.tolist())) == 3, (i, d); UV[i] = u[np.array(p.loop_indices)[k]]
np.savez(P / f'work/geo_{which}.npz', v=V, f=F[fid], n=CN[fid], uv=UV, part=part, fid=fid); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend')); print('GEO', which, len(fid), 'uv', UV.min((0, 1)), UV.max((0, 1)))
