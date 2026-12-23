"""Step 3a: splits head and body sets and unwraps each with the shared UV tool (claude_shared/uv_atlas.py: PartUV charts, seam
pass, sparrow packing). uv.py <Head|Body>. Writes work/uv_<set>.blend and the report. Frozen once Meshy has painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/rigged.blend')); o = bpy.data.objects['Pirate']; g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]
HEAD = ('Skin', 'Eye', 'Scarf', 'Scarf_knot', 'Scarf_tail', 'Patch', 'Strap_up', 'Strap_side', 'Moustache', 'Earring'); hd = {i for i, n in enumerate(parts) if n.split('.')[0] in HEAD}
import bmesh
other = o.copy(); other.data = o.data.copy(); other.name = 'Other'; bpy.context.scene.collection.objects.link(other)
for x, keep in ((o, which == 'Head'), (other, which != 'Head')):
    bm = bmesh.new(); bm.from_mesh(x.data); lay = bm.verts.layers.int['part']; bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v[lay] in hd) != keep], context='VERTS'); bm.to_mesh(x.data); bm.free()
bpy.context.view_layer.objects.active = o; o.select_set(True)
kw = dict(head_groups=(), group_factors=None) if which == 'Body' else dict(head_groups=())
kw.pop('group_factors', None)
if which == 'Head':                                        # the face matters most, the cloth of the scarf and the chest less
    g_ = o.vertex_groups.new(name='FACE'); lay = [p.vertices[:] for p in o.data.polygons]; pv = np.array([a.value for a in o.data.attributes['part'].data]); co = np.array([v.co[:] for v in o.data.vertices]); f = np.isin(pv, [parts.index('Skin'), parts.index('Eye.L')]) & (co[:, 2] > 1.53) & (co[:, 1] < -.05); g_.add([int(i) for i in np.nonzero(f)[0]], 1.0, 'REPLACE'); kw = dict(head_groups=('FACE',), head_factor=1.5)
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=2, cut_closed=True, vis_objects=[other], **kw)
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str))
bpy.data.objects.remove(other); o.name = which
if o.vertex_groups.get('FACE'): o.vertex_groups.remove(o.vertex_groups['FACE'])
bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
