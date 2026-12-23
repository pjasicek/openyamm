"""Step 5a: uv.py <Head|Body|Sickle> [quick] [freeze]: splits the game mesh into texture sets and unwraps each with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow, 8 texels between islands on the body, 4 on the small sets).
Head = face, ears, neck above the collar, eyes (1K, no ramps); Body = the rest (2K). Without 'freeze' it is a trial and writes to work/uv_try/, never to work/."""
import bpy, bmesh, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; quick = 'quick' in sys.argv; freeze = 'freeze' in sys.argv; D = P / ('work' if freeze else 'work/uv_try'); D.mkdir(exist_ok=True)
if freeze and (D / f'geo_{which}.npz').exists(): raise SystemExit(f'UVs of {which} are frozen already: move the files away by hand if the lead allows a new layout')
g = np.load(P / 'work/rig.npz'); parts = np.array([str(x) for x in g['parts']]); kw = {}; other = None
if which == 'Sickle':
    s = np.load(P / 'work/sickle_low.npz'); V, F = s['v'], s['f']; bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('Sickle'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('Sickle', me); bpy.context.scene.collection.objects.link(o); keep = np.ones(len(F), bool); part = np.zeros(len(V), int)
else:
    bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); o = bpy.data.objects['Goblin']; V, F, part = g['v'], g['f'], g['part']; assert len(o.data.polygons) == len(F) and (np.array([p.vertices[:] for p in o.data.polygons]) == F).all()
    pf = parts[part[F[:, 0]]]; base = np.array([x.split('.')[0] for x in pf]); ce = V[F].mean(1); keep = (base == 'Eye') | ((pf == 'Skin') & (ce[:, 2] > 1.355)); keep = keep if which == 'Head' else ~keep
me = o.data; a = me.attributes.new('fid', 'INT', 'FACE'); a.data.foreach_set('value', np.arange(len(F)))
if which != 'Sickle':
    ov = o.copy(); ov.data = me.copy(); ov.name = 'Other'; bpy.context.scene.collection.objects.link(ov); other = ov
    def group(name, faces): q = o.vertex_groups.new(name=name); q.add([int(i) for i in np.unique(F[faces])], 1.0, 'REPLACE'); return name
    if which == 'Head': kw['group_factors'] = {group('FACE', ((pf == 'Skin') & (ce[:, 1] < -.05) & (ce[:, 2] > 1.38)) | (base == 'Eye')): 1.45}
    else: kw['group_factors'] = {group('HANDS', base == 'Hand'): 1.25, group('HAIR', np.isin(base, ['Hair', 'Tail'])): 1.1, group('SOLES', np.char.endswith(pf.astype(str), '_sole')): .6}
    for x, k in ((o, keep), (ov, ~keep)):
        bm = bmesh.new(); bm.from_mesh(x.data); lay = bm.faces.layers.int['fid']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if not k[f[lay]]], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(x.data); bm.free()
    kw['vis_objects'] = [ov]
bpy.context.view_layer.objects.active = o; o.select_set(True)
if quick: kw.update(sparrow_seconds=8, sparrow_runs=1)
rep = uv_atlas.unwrap(o, size=dict(Body=2048, Sickle=512).get(which, 1024), margin_px=dict(Body=4).get(which, 2), cut_closed=True, **kw); (D / f'uv_{which}.json').write_text(json.dumps(rep, default=str)); print('UV', which, json.dumps({k: v for k, v in rep.items() if k not in ('log', 'seam_log')}, default=str)[:1500])
if other: bpy.data.objects.remove(other)
me = o.data; fid = np.array([x.value for x in me.attributes['fid'].data]); u = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2); co = np.array([v.co[:] for v in me.vertices]); UV = np.zeros((len(fid), 3, 2)); assert sorted(fid.tolist()) == np.flatnonzero(keep).tolist()
for i, p in enumerate(me.polygons):                        # corner by corner back to the game mesh
    q = co[list(p.vertices)]; t = V[F[fid[i]]]; d = np.linalg.norm(t[:, None] - q[None], axis=2); k = d.argmin(1); assert d.min(1).max() < 1e-4 and len(set(k.tolist())) == 3, (i, d); UV[i] = u[np.array(p.loop_indices)[k]]
np.savez(D / f'geo_{which}.npz', v=V, f=F[fid], uv=UV, part=part, fid=fid); o.name = which; bpy.ops.wm.save_as_mainfile(filepath=str(D / f'uv_{which}.blend')); print('GEO', which, 'FROZEN' if freeze else 'trial', len(fid), 'uv', UV.min((0, 1)).round(3), UV.max((0, 1)).round(3))
