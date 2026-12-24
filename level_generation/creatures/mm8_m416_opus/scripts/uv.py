"""Step 3a: uv.py -- <Head|Body|Quiver>. Texture sets (Head 1K: skin, eyes, hair, bandanna; Body 2K: the rest), each unwrapped with claude_shared/uv_atlas.py (PartUV, seam pass, sparrow). Reads work/bake_in.npz (pack.py), writes work/frozen/uv_<set>.blend and .json. FROZEN since 2026-12-24 (lead, Review 2 and 3): never run again for a set that is painted. The quiver's bolts get their UVs in prep.py."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; g = np.load(P / ('work/rig.npz' if which == 'Quiver' else 'work/bake_in.npz')); PN = [str(x) for x in g['parts']]; names = [str(x) for x in g['names']]
HEAD = ('Head', 'Eye', 'Temple', 'Strand', 'Hair', 'Bandanna', 'ScarfKnot', 'ScarfTail'); hd = np.array([n.split('.')[0] in HEAD for n in PN]); fp = g['part'][g['f'][:, 0]]
def obj(n, sel):
    f = g['f'][sel]; u, inv = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(n); me.from_pydata(g['v'][u].tolist(), [], inv.reshape(-1, 3).tolist()); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
    at = me.attributes.new('part', 'INT', 'POINT'); at.data.foreach_set('value', g['part'][u].astype('i4')); at = me.attributes.new('src', 'INT', 'POINT'); at.data.foreach_set('value', u.astype('i4')); W = g['w'][u]
    for j in np.nonzero(W.max(0) > 1e-4)[0]:
        vg = o.vertex_groups.new(name=names[j])
        for i in np.nonzero(W[:, j] > 1e-4)[0]: vg.add([int(i)], float(W[i, j]), 'REPLACE')
    return o, u
for x in list(bpy.data.objects): bpy.data.objects.remove(x)
sel = np.isin(fp, [i for i, n in enumerate(PN) if n.startswith(('Quiver.Tube', 'Quiver.Band', 'Quiver.Strap', 'Quiver.Loop'))]) if which == 'Quiver' else hd[fp] == (which == 'Head'); o, u = obj(which, sel); other, _ = obj('Other', (g['f'][:, 0] < int(g['body'])) if which == 'Quiver' else ~sel); bpy.context.view_layer.objects.active = o; o.select_set(True); kw = dict(head_groups=())
if which == 'Head':                                            # the face matters most
    v = g['v'][u]; k = np.isin(g['part'][u], [PN.index(n) for n in ('Head', 'Eye.L', 'Eye.R')]) & (v[:, 2] > 1.49) & (v[:, 1] < -.03); vg = o.vertex_groups.new(name='FACE'); vg.add([int(i) for i in np.nonzero(k)[0]], 1., 'REPLACE'); kw = dict(head_groups=('FACE',), head_factor=1.5)
if which == 'Body':                                           # texel plan: what nobody sees gets less, hands, collar and small metal more
    D = {'Vest.lining': .4, 'Placket': .5, 'Midriff': .8, 'Sole': .55, 'Heel': .7, 'Trousers': .85, 'Vest': 1.1, 'Lapel': 1.15, 'Collar': 1.1, 'Buckle': 1.3, 'Button1': 1.2, 'Button2': 1.2, 'Button3': 1.2, 'ShoeBuckle': 1.2, 'Glove': 1.1}; d = np.array([D.get(PN[i], D.get(PN[i].split('.')[0], 1.)) for i in g['part'][u]]); N_ = [str(x) for x in g['names']]; hw = g['w'][u][:, [i for i, n in enumerate(N_) if n.startswith(('B_R_Hand', 'B_R_Finger'))]].sum(1); d[(hw > .5)] = 1.3; fac = {}
    for x in np.unique(d): q = o.vertex_groups.new(name=f'U_{x:.2f}'); q.add([int(i) for i in np.flatnonzero(d == x)], 1., 'REPLACE'); fac[f'U_{x:.2f}'] = float(x)
    kw = dict(head_groups=(), group_factors=fac); print('classes', fac)
rep = uv_atlas.unwrap(o, size=dict(Head=1024, Quiver=512).get(which, 2048), margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=[other], **kw)
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/frozen/uv_{which}.json').write_text(json.dumps(rep, default=str))
bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/frozen/uv_{which}.blend'))
