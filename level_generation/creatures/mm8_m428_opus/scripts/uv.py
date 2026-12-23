"""Step 3a (after mm7_m274_opus): splits head and body sets and unwraps each with the shared UV tool (claude_shared/uv_atlas.py: PartUV charts, seam pass, sparrow
packing). uv.py <Head|Body> [quick]. Built from work/rig.npz, so vertices and weights are the rig's own. Writes work/uv_<set>.blend, uv_<set>.json and
work/geo_<set>.npz (v, f, part per face, ri = rig vertex per corner, corner normals and uvs). FROZEN once painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; g = np.load(P / 'work/rig.npz'); parts = [str(x) for x in g['parts']]; base = np.array([p.split('.')[0] for p in parts]); fp = g['part'][g['f'][:, 0]]
hd = np.array([p.startswith(('Skin', 'Eye', 'Hair')) for p in parts])[fp]; base = np.array([p.split('.')[0].split('_')[0] if not p.endswith(('_in', '_disc', '_shelf')) and '_wall' not in p else 'Lining' for p in parts])
FAC = dict(LINE=(('Lining', 'Leg'), .34), UNDER=(('Underskirt', 'Sole', 'Heel'), .72), TRIM=(('Belt', 'Buckle', 'Slide', 'Lace', 'Welt', 'Strap', 'Hand', 'Scab', 'Bodice', 'Flounce'), 1.35)) if which == 'Body' else {}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    f = g['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for n, v in (('fpart', fp[k]), ('fid', np.flatnonzero(k))): me.attributes.new(n, 'INT', 'FACE').data.foreach_set('value', v.astype('i4'))
    W = g['w'][u]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(g['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
    vb = base[g['part'][u]]
    for n, (ps, _) in FAC.items(): o.vertex_groups.new(name=n).add([int(x) for x in np.flatnonzero(np.isin(vb, ps))], 1., 'REPLACE')
    if which == 'Head' and name == which: v = g['v'][u]; o.vertex_groups.new(name='FACE').add([int(x) for x in np.flatnonzero((np.isin(vb, ('Eye',))) | ((vb == 'Skin') & (v[:, 2] > 1.535) & (v[:, 1] < -.060) & (np.abs(v[:, 0]) < .075)))], 1., 'REPLACE')
    return o
mine = hd if which == 'Head' else ~hd; o = make(which, mine); other = make('Other', ~mine); bpy.context.view_layer.objects.active = o; o.select_set(True)
def face_chart(res, pos, tri):
    """the face is ONE chart from ear to ear and hairline to chin: PartUV cut it through mouth, nose and lids"""
    chart, uv = np.unique(res['chart'], return_inverse=True)[1].ravel(), res['uv'].astype(float).copy(); c = pos[tri].mean(1); nn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]); area = np.linalg.norm(nn, axis=1); nn /= np.maximum(area, 1e-12)[:, None]; pt = np.array([x.value for x in o.data.attributes['fpart'].data]); az = np.degrees(np.arctan2(np.abs(c[:, 0]), -(c[:, 1] + .02)))
    k = (np.array(parts)[pt] == 'Skin') & (az < 74) & (c[:, 2] > 1.560) & ~((nn[:, 2] < -.72) & (c[:, 2] < 1.60) & (c[:, 1] > -.085)); E = {}; nb = [[] for _ in tri]
    for i, t in enumerate(tri):
        for j in range(3): E.setdefault(tuple(sorted((t[j], t[(j + 1) % 3]))), []).append(i)
    for e in E.values():
        if len(e) == 2: nb[e[0]].append(e[1]); nb[e[1]].append(e[0])
    skin = np.array(parts)[pt] == 'Skin'
    for _ in range(4): k = np.array([(k[i] + sum(k[j] for j in nb[i])) * 2 > 1 + len(nb[i]) for i in range(len(tri))]) & skin
    def comps(m):
        l = np.full(len(tri), -1); n = 0
        for i in np.flatnonzero(m):
            if l[i] >= 0: continue
            st = [i]; l[i] = n
            while st:
                for j in nb[st.pop()]:
                    if m[j] and l[j] < 0 and chart_[j] == chart_[i]: l[j] = n; st.append(j)
            n += 1
        return l, n
    chart_ = np.zeros(len(tri), int); l, n = comps(k); k = l == np.bincount(l[k]).argmax(); l, n = comps(~k); big = np.bincount(l[~k]).max(); hole = np.array([x >= 0 and (l == x).sum() < 12 for x in l]) & skin; k |= hole      # loose faces inside the face join it
    chart_ = chart.copy(); chart_[k] = chart.max() + 1; l, n = comps(np.ones(len(tri), bool)); u, i = np.unique(tri[k], return_inverse=True); me = bpy.data.meshes.new('face'); me.from_pydata(pos[u].tolist(), [], i.reshape(-1, 3).tolist()); f_ = bpy.data.objects.new('face', me); sc.collection.objects.link(f_); me.uv_layers.new(); act = bpy.context.view_layer.objects.active
    bpy.ops.object.select_all(action='DESELECT'); f_.select_set(True); bpy.context.view_layer.objects.active = f_; best = None
    for meth, holes in (('MINIMUM_STRETCH', True), ('MINIMUM_STRETCH', False), ('ANGLE_BASED', True), ('ANGLE_BASED', False), ('CONFORMAL', True)):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method=meth, fill_holes=holes, iterations=80, margin=0); bpy.ops.object.mode_set(mode='OBJECT'); x = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', x); x = x.reshape(-1, 3, 2); ax, bx = x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]; sg = ax[:, 0] * bx[:, 1] - ax[:, 1] * bx[:, 0]; sc_ = np.sqrt(area[k].sum() / np.abs(sg).sum()); x = x * sc_; sg = sg * sc_ ** 2; den = np.abs(sg) / area[k]; pc = np.percentile(den, [5, 95]) / np.median(den); ov = uv_atlas._overlap(x); print('FACE try', meth, holes, 'flipped', int((sg < 0).sum()), 'overlap/flip', np.round(ov, 4), 'density', pc.round(2), 'stretch', round(float(uv_atlas._stretch_ratio(x, pos[tri[k]], area[k])), 2)); score = 40 * float(np.sum(ov)) + pc[1] / pc[0]
        if best is None or score < best[0]: best = (score, x, sg, den)
    x, sg, den = best[1:]; print('FACE chart', int(k.sum()), 'faces, flipped', int((sg < 0).sum()), 'density 5/50/95 %', (np.percentile(den, [5, 50, 95]) / np.median(den)).round(2), 'charts now', n)
    FACE[:] = [k]
    bpy.data.objects.remove(f_); act.select_set(True); bpy.context.view_layer.objects.active = act; uv[k] = x; return dict(res, uv=uv, chart=l)
FACE = []; seam_plain = uv_atlas._seam_removal
def seam_pass(ob, me, tri, p3, area3, edge_faces, edge_len, label, *rest):
    """the seam pass works on everything but the face: joining it with a temple cut it open from the eye to the ear"""
    m = label == np.bincount(label[FACE[0]]).argmax(); print('FACE kept whole', int(m.sum())); return seam_plain(ob, me, tri, p3, area3, {e: fs if len({bool(m[i]) for i in fs}) == 1 else fs[:1] for e, fs in edge_faces.items()}, edge_len, label, *rest)
if which == 'Head': uv_atlas._seam_removal = seam_pass; plain = uv_atlas._partuv; uv_atlas._partuv = lambda ob, pos, tri, th: face_chart(plain(ob, pos, tri, th), pos, tri)
kw = dict(head_groups=('FACE',), head_factor=1.7) if which == 'Head' else dict(head_groups=(), group_factors={n: f for n, (_, f) in FAC.items()})
rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=4 if which == 'Body' else 2, cut_closed=True, vis_objects=[other], **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
me = o.data; assert all(len(p.vertices) == 3 for p in me.polygons); L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons])
ri = g['f'][fid]; d = np.linalg.norm(g['v'][ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1)      # the corner of the rig face that sits under each corner here
# normals: smooth within a part, or those of the detailed surface where the rig carries them. Skin above the ear is painted as hair: its own part number
V, F = g['v'], g['f']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V); [np.add.at(vn, F[:, c], fn) for c in range(3)]; k = np.linalg.norm(g['nh'], axis=1) > .5; vn[k] = g['nh'][k]; n = vn[ri]; ln = np.linalg.norm(n, axis=2, keepdims=True); n = np.where(ln > 1e-12, n / np.maximum(ln, 1e-12), [0, 0, 1.]); pt = fp[fid].copy(); pt[(np.array(parts)[pt] == 'Skin') & (np.array([str(x) for x in g['mats']])[g['mat'][fid]] == 'hair')] = len(parts)
np.savez(P / f'work/geo_{which}.npz', v=v, f=f, uv=uv[lp], n=n, part=pt, ri=ri, fid=fid); print('GEO', which, len(f), 'tris, uv', uv.min(0).round(3), uv.max(0).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3))
