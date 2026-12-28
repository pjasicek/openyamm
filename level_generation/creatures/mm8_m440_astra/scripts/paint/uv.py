"""Paint, step 2 (Blender): uv.py <Skin|Gear|Head|Club>: base.npz -> work/t/uv_<atlas>.npz with the shared UV tool (PartUV charts, seam pass, sparrow packing). Joined by join_uv.py. Packing differs from run to run: never run again after painting."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; WD = P / 'work/t'; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; b = dict(np.load(WD / 'base.npz')); mine = b['atlas'] == which; V, F, part = b['V'], b['F'], b['part'].astype(str); fam = np.array([p.split('.')[0] for p in part])
bpy.ops.wm.read_factory_settings(use_empty=True)
def make(name, k):
    FF = F[k].copy(); VV = V
    if which == 'Gear':                                    # closed rings pack badly: cut into sectors like sewn pieces, the vest at shoulders and sides (corners stay in place, they are only no longer shared)
        c = V[F[k]].mean(1); sec = np.zeros(len(FF), int); pk = part[k]
        for p in np.unique(pk):
            q = pk == p; fa = p.split('.')[0]; n = dict(Vest=2, Belt=2, Skirt=2, Helmet=1, Crest=1).get(fa, 3 if 'cord' in fa or 'pelt' in fa or fa == 'Wrap' else 1)
            if p == 'Skirt in': n = 2
            if n < 2: continue
            o_ = (V[F[k][q]].reshape(-1, 3).min(0) + V[F[k][q]].reshape(-1, 3).max(0)) / 2; d = c[q] - o_
            if fa == 'Vest': sec[q] = d[:, 1] > 0
            elif n == 2: sec[q] = d[:, 0] > 0
            else: sec[q] = ((np.degrees(np.arctan2(d[:, 1], d[:, 0])) + 390) % 360 // 120).astype(int)
        key = FF * 4 + sec[:, None]; uk, ik = np.unique(key, return_inverse=True); FF = ik.reshape(-1, 3); VV = V[uk // 4]; DM = b['dom'][uk // 4]
    else: DM = b['dom']
    u, i = np.unique(FF, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(VV[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(i)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.nonzero(k)[0].astype('i4')); dom = DM[u]
    for j in np.unique(dom): g = o.vertex_groups.new(name=f'J{j}'); g.add(np.nonzero(dom == j)[0].tolist(), 1., 'REPLACE')
    def group(n, faces):
        own_ = np.unique(i[faces]); own_ = np.setdiff1d(own_, np.unique(i[~faces])) if n in ('HID', 'INN') else own_      # a corner shared with a seen face does not count as hidden: else the outer side of a sheet or a band gets the small scale of its inner side
        if len(own_): g = o.vertex_groups.new(name=n); g.add([int(x) for x in own_], 1., 'REPLACE')
    if name == which:
        hid = b['seen'][k] < .02; f_ = fam[k]; inn = np.char.endswith(part[k], ' in'); c = V[F[k]].mean(1)
        group('HID', hid); group('INN', inn & ~hid); group('LOW', np.isin(f_, ('Leg', 'Skirt', 'Belt')) & ~hid & ~inn); group('FINE', np.isin(f_, ('Hand', 'Helmet', 'Crest', 'Buckle', 'Pad', 'Nails', 'Cuff')) & ~hid)
        group('FACE', (f_ == 'Eye') | (f_ == 'Tusk') | (f_ == 'Face') & (c[:, 1] < -.30) & (c[:, 2] < 1.45)); group('BACK', (f_ == 'Face') & (c[:, 1] > -.20) & (c[:, 1] < 0) & (c[:, 2] < 1.29))
    return o
o = make(which, mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
G = dict(Skin=dict(HID=.28, LOW=.9, FINE=1.2), Gear=dict(HID=.25, INN=.5, LOW=.88, FINE=1.2), Head=dict(HID=.3, FACE=1.5, BACK=.7), Club={})[which]; G = {k: v for k, v in G.items() if k in o.vertex_groups}
rep = uv_atlas.unwrap(o, size=dict(Skin=2048, Gear=2048, Head=1024, Club=1024)[which], margin_px=2 if which in ('Gear', 'Club') else 3, cut_closed=True, group_factors=G, sparrow_runs=5, sparrow_seconds=180 if which == 'Gear' else 120, weld=0 if which == 'Gear' else 1e-5, vis=b['seen'][mine].clip(0, 1) * .95 + .05)
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900])
me = o.data; L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); assert len(fid) == mine.sum()
d = np.linalg.norm(V[F[fid]][:, :, None] - v[f][:, None], axis=3); od = d.argmin(2); assert np.take_along_axis(d, od[:, :, None], 2).max() < 3e-5      # corner order of base.npz
np.savez(WD / f'uv_{which}.npz', fid=fid, uv=np.take_along_axis(uv[lp], od[:, :, None], 1)); print('SAVED', which, len(fid))
