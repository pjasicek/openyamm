"""tx_uv.py -- <Body|Head|Club> [quick] (Blender): UVs with claude_shared/uv_atlas.py. Head = skull, teeth, eye, headband (its own 1K sheet, face 1.8 times denser); hidden insides .35. Writes work/f2/uv_<set>.npz (uv per corner, v down; fid; size)."""
from pathlib import Path
import bpy, sys, json, hashlib, numpy as np
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
F2 = P / 'work/f2'; a = sys.argv[sys.argv.index('--') + 1:]; name = a[0]; quick = 'quick' in a; src = F2 / ('club.npz' if name == 'Club' else 'body.npz'); q = np.load(src); v, f, pt = q['v'], q['f'].astype(int), q['part']; HEAD = ('Skull', 'Teeth', 'Eye', 'Band'); fp = pt[f]
head = np.isin(fp, HEAD).all(1); keep = np.ones(len(f), bool) if name == 'Club' else head if name == 'Head' else ~head; bpy.ops.wm.read_factory_settings(use_empty=True)
names = list(np.load(P / 'work/astra/bind.npz')['names'])
def mesh(label, k):
    ids, ix = np.unique(f[k], return_inverse=True); me = bpy.data.meshes.new(label); me.from_pydata(v[ids].tolist(), [], ix.reshape(-1, 3).tolist()); o = bpy.data.objects.new(label, me); bpy.context.collection.objects.link(o); return o, ids, ix.reshape(-1, 3)
o, ids, ix = mesh(name, keep); others = [mesh('Other', ~keep)[0]] if not keep.all() else []; bpy.context.view_layer.objects.active = o; o.select_set(True); me = o.data; me.attributes.new('origin', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(keep).astype('i4'))
if name != 'Club':
    for j, n in enumerate(names):
        w = ((q['j'][ids] == j) * q['w'][ids]).sum(1)
        if w.max() > .004:
            g = o.vertex_groups.new(name=str(n)); [g.add([int(i)], float(w[i]), 'REPLACE') for i in np.flatnonzero(w > .004)]
def group(n, m): g = o.vertex_groups.new(name=n); g.add([int(x) for x in np.unique(ix[m])], 1., 'REPLACE')
c = v[f[keep]].mean(1); p0 = fp[keep][:, 0]; kw = {}
if name == 'Head': group('FACE', np.isin(p0, ('Skull', 'Teeth', 'Eye')) & (c[:, 1] < -.045) & (c[:, 2] < 1.68) & (c[:, 2] > 1.53)); group('NECK', (p0 == 'Skull') & (c[:, 2] < 1.53)); kw = dict(head_groups=('FACE',), head_factor=1.7, group_factors=dict(NECK=.7))
elif name == 'Body':
    lin = np.load(F2 / 'lining.npy')[keep]; group('LINE', lin | np.load(F2 / 'far.npy')[keep]); group('TRIM', np.isin(p0, ('Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4', 'Stump', 'Stump splinters'))); kw = dict(head_groups=(), group_factors=dict(LINE=.30, TRIM=1.25))
size = dict(Body=2048, Head=1024, Club=1024)[name]; rep = uv_atlas.unwrap(o, size=size, margin_px=3, cut_closed=True, vis_objects=others, **kw, **(dict(sparrow_seconds=20, sparrow_runs=1) if quick else dict(sparrow_seconds=60, sparrow_runs=4))); (F2 / f'uv_{name}.json').write_text(json.dumps(rep, default=str)); print('UV', name, json.dumps({k: x for k, x in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts')}, default=str)[:700]); assert not rep['fallbacks'], rep['fallbacks']
fid = np.array([x.value for x in me.attributes['origin'].data]); uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); X = np.array([x.co[:] for x in me.vertices])[np.array([p.vertices[:] for p in me.polygons])]; assert np.array_equal(np.sort(fid), np.flatnonzero(keep)); d = np.linalg.norm(v[f[fid]][:, :, None] - X[:, None], axis=-1); assert d.min(2).max() < 3e-5; uv = np.take_along_axis(uv, d.argmin(2)[:, :, None], 1); uv[:, :, 1] = 1 - uv[:, :, 1]
ar = np.abs(np.linalg.det(uv[:, 1:] - uv[:, :1])) / 2; print(name, len(fid), 'faces, atlas used', ar.sum().round(4), 'smallest', ar.min(), 'range', uv.min(), uv.max()); np.savez(F2 / f'uv_{name}.npz', uv=uv, fid=fid, size=size, source=hashlib.sha256(src.read_bytes()).hexdigest())
