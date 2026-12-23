"""Step 5a: uv.py <Head|Body>: splits the head set (skull, eyes, teeth, fins) from the body set and unwraps each with claude_shared/uv_atlas.py (PartUV charts, seam pass,
sparrow packing). Writes work/uv_<set>.blend and the report. FROZEN once painted: never run again after that."""
import bpy, bmesh, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); o = bpy.data.objects['Lizardman']; g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]
HEAD = ('Head', 'Eye', 'Fang', 'Tooth', 'Fin', 'FinRib', 'FinSpine'); hd = {i for i, n in enumerate(parts) if n.split('.')[0].rstrip('0123456789') in HEAD}
other = o.copy(); other.data = o.data.copy(); other.name = 'Other'; bpy.context.scene.collection.objects.link(other)
for x, keep in ((o, which == 'Head'), (other, which != 'Head')):
    bm = bmesh.new(); bm.from_mesh(x.data); lay = bm.verts.layers.int['part']; bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v[lay] in hd) != keep], context='VERTS'); bm.to_mesh(x.data); bm.free()
bpy.context.view_layer.objects.active = o; o.select_set(True); kw = dict(head_groups=())
pv = np.array([a.value for a in o.data.attributes['part'].data]); co = np.array([v.co[:] for v in o.data.vertices])
if which == 'Head': f = np.isin(pv, [i for i, n in enumerate(parts) if n.split('.')[0] in ('Head', 'Eye')]) & (co[:, 2] > 1.44) & (co[:, 1] < .06); kw = dict(head_groups=('FACE',), head_factor=1.45)      # the face matters most
else: f = np.isin(pv, [i for i, n in enumerate(parts) if n.split('.')[0] in ('Gorget', 'Scarf', 'Bind_neck', 'Rings')]) | (np.isin(pv, [parts.index('Skin')]) & (np.abs(co[:, 0]) > .33) & (co[:, 2] < .95)); kw = dict(head_groups=('FACE',), head_factor=1.25)      # chest, bands and hands are seen close
g_ = o.vertex_groups.new(name='FACE'); g_.add([int(i) for i in np.nonzero(f)[0]], 1.0, 'REPLACE')
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=2, cut_closed=True, vis_objects=[other], **kw)
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
bpy.data.objects.remove(other); o.name = which; o.vertex_groups.remove(o.vertex_groups['FACE'])
bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
