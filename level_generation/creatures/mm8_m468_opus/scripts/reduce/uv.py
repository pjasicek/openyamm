"""uv.py (Blender) -- <level> <shape.npz> <out.npz>: own charts for a far level (claude_shared/uv_atlas.py), body and head apart. Adds uv_Body/uv_Head with the face numbers."""
import bpy, sys, json; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path[:0] = [str(H.parent), str(P.parent / 'claude_shared')]; import uv_atlas
lv, src, out, *only = sys.argv[sys.argv.index('--') + 1:]; c = json.loads((H / 'levels.json').read_text())[lv]; g = dict(np.load(src)); V, F, lab, W, tw = g['v'], g['f'], g['lab'], g['w'], g['twin']; names = [str(x) for x in np.load(P / 'work/rig.npz')['names']]; HEAD = ('Head', 'Ear', 'Eye', 'Mouth', 'Teeth'); head = np.array([str(n).startswith(HEAD) for n in lab]); grp = np.array(['Skin' if str(n).split('.')[0] in ('Head', 'Ear', 'Torso', 'Arm', 'Hand', 'Leg', 'Foot', 'Mouth') else str(n) for n in lab]); fc = V[F].mean(1); st = lambda *x: np.array([str(n).startswith(x) for n in lab])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; res = {}
def make(name, k):
    # pieces stay apart: a corner of two pieces is two vertices, and doubled places too
    key = np.c_[F[k].ravel(), np.unique(np.c_[grp, tw.astype(str)], axis=0, return_inverse=True)[1].ravel()[k].repeat(3)]; u, i = np.unique(key, axis=0, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u[:, 0]].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(i)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4')); w = W[u[:, 0]]
    for j in np.flatnonzero(w.max(0) > .01):
        vg = o.vertex_groups.new(name=names[j]); [vg.add([int(x)], float(w[x, j]), 'REPLACE') for x in np.flatnonzero(w[:, j] > .01)]
    for n, m in (('LINE', st('VestIn', 'TrousersIn', 'Cap', 'Mouth')), ('FACE', st('Eye', 'Teeth') | (st('Head') & (fc[:, 1] < -.12) & (fc[:, 2] < 1.84))), ('LOW', st('Foot') & (fc[:, 2] < .05)), ('TRIM', st('Hand', 'Web', 'Spine'))):
        if m[k].any(): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(i[m[k]])], 1., 'REPLACE')
    return o
for w, k in (('Body', ~head), ('Head', head)):
    if only and w not in only: continue
    o = make(w, k); q = make('Other', ~k); bpy.context.view_layer.objects.active = o; kw = dict(Head=dict(head_groups=('FACE',), head_factor=1.6, group_factors=dict(LINE=.5)), Body=dict(head_groups=(), group_factors=dict(LINE=.4, LOW=.7, TRIM=1.15)))[w]; N = c['uv'][w]
    rep = uv_atlas.unwrap(o, size=N, margin_px=2 if N > 300 else 1, cut_closed=True, vis_objects=[q], sparrow_seconds=20, sparrow_runs=4, **kw); me = o.data; L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); co = np.array([x.co[:] for x in me.vertices])[np.array([p.vertices[:] for p in me.polygons])]
    d = np.linalg.norm(V[F[fid]][:, :, None] - co[:, None], axis=3); od = d.argmin(2); assert np.take_along_axis(d, od[..., None], 2).max() < 3e-5; res['uv_' + w] = np.take_along_axis(uv[lp], od[..., None], 1); res['fid_' + w] = fid
    print('UV', lv, w, len(fid), {k_: rep.get(k_) for k_ in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands')}); bpy.data.objects.remove(o); bpy.data.objects.remove(q)
np.savez_compressed(out, **{**g, **res})
